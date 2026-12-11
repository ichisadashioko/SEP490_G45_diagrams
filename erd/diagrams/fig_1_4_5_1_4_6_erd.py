"""Figures 1.4.5 Entity Relationship Diagram (conceptual) and 1.4.6 Logical ERD, generated from the app's schema.

The one ERD of SAWP, shared by Report 3 (Figures 1.4.5 and 1.4.6) and Report 4 (Figure 2.1 Database Design, the
logical ERD). No report keeps its own schema copy or ERD script.

Input (nothing is placed by hand):
  ../data/schema.json   tables, columns, keys and foreign keys of the app, extracted from the EF Core model snapshot:
                        python3 tools/extract_schema.py --backend <SAWP.Backend> --out erd/data/schema.json
  erd_overlay.py        what the SRS changes on top of it: tables left out, planned entities, feature groups and the
                        relationship names (see its docstring)
Output: ../figures/fig_1_4_5_conceptual_erd.drawio / .png and ../figures/fig_1_4_6_logical_erd.drawio / .png

Format of the G81 sample, black and white:
- Logical ERD: every table with its typed columns, PK / FK marked, crow's-foot relationships. A foreign key that is
  not drawn as a line (who created or updated a row, see erd_overlay.VERBS) shows the table it points to.
- Conceptual ERD: Chen notation, entities, relationship diamonds with the verb, cardinalities 1 / N.

Layout (automatic):
- Logical ERD: each feature group (erd_overlay.GROUPS) is a block in which a parent table sits above its child
  tables; the blocks are placed on a grid so that groups with many relationships between them are neighbours, and
  the tables of every row are ordered by where their links go.
- Conceptual ERD, as in the G81 sample: each entity gets a cell of a grid chosen by simulated annealing (see
  grid_layout); hub entities end up in the middle, and every relationship is one straight line (also diagonal) with
  the diamond in the middle, crossing as few other lines as possible and never through an entity. Lines are routed on a 10 px grid with A*: orthogonal, never through a table, few bends, and
a penalty for running along or across another line.

With --srs, a run also prints how the drawn entities differ from the entity table (section 1.4.6) of the SRS,
given as a Markdown file.

Usage:  python3 fig_1_4_5_1_4_6_erd.py                     # both figures
        python3 fig_1_4_5_1_4_6_erd.py --check             # model only, no figures
        python3 fig_1_4_5_1_4_6_erd.py --check --srs SRS.md  # also compare with the SRS entity table
"""
import heapq
import html
import json
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

import erd_overlay as ov

# The draw.io helpers (export_png) live with the other draw.io figures, in report3/diagrams.
REPORT3_DIAGRAMS = Path(__file__).resolve().parents[2] / "report3" / "diagrams"
sys.path.insert(0, str(REPORT3_DIAGRAMS))
from srsdraw import export_png  # noqa: E402

HERE = Path(__file__).resolve().parent
ERD_DIR = HERE.parent
SCHEMA = ERD_DIR / "data" / "schema.json"
FIG = ERD_DIR / "figures"
G = 10                      # routing grid


def snap(v):
    return int(round(v / G)) * G


def text_w(s, px):
    return len(s) * px * 0.56


# ================================================================================================================ model
@dataclass
class Rel:
    child: str
    column: str
    parent: str
    required: bool
    one_to_one: bool
    drawn: bool
    verb: str
    logical: bool = True       # False: a conceptual link without a foreign key (erd_overlay.CONCEPTUAL_LINKS)


@dataclass
class Table:
    name: str
    rows: list = field(default_factory=list)       # (key, text)
    planned: bool = False


def load_model():
    data = json.loads(SCHEMA.read_text(encoding="utf-8"))
    raw = {}
    for t in data["tables"]:
        if t["entity"] in ov.EXCLUDE:
            continue
        drop = ov.DROP_COLUMNS.get(t["entity"], {})
        unique = {tuple(i["columns"]) for i in t["indexes"] if i["unique"] and not i.get("filter")}
        raw[t["entity"]] = dict(
            columns=[(c["name"], c["type"], c["nullable"]) for c in t["columns"] if c["name"] not in drop],
            pk=t["pk"], unique=unique, planned=False,
            fks=[(f["column"], f["ref_entity"], f["required"]) for f in t["fks"]
                 if f["ref_entity"] not in ov.EXCLUDE and f["column"] not in drop])
    notes = []
    for name, spec in ov.ADD.items():
        if name in raw:
            notes.append(f"{name} is in the app now: remove it from erd_overlay.ADD")
            continue
        raw[name] = dict(columns=spec["columns"], pk=spec["pk"], fks=spec["fks"], unique=set(), planned=True)
    for name in ov.EXCLUDE:
        if name not in {t["entity"] for t in data["tables"]}:
            notes.append(f"{name} is no longer in the app: remove it from erd_overlay.EXCLUDE")

    grouped = [n for _, members in ov.GROUPS for n in members]
    missing = sorted(set(raw) - set(grouped))
    if missing:
        raise SystemExit("tables in no feature group (add them to erd_overlay.GROUPS): " + ", ".join(missing))
    stale = sorted(set(grouped) - set(raw))
    if stale:
        notes.append("in erd_overlay.GROUPS but not drawn: " + ", ".join(stale))

    rels, used_verbs = [], set()
    for name, t in raw.items():
        for col, parent, required in t["fks"]:
            key = (name, col)
            drawn = parent != "User" or key in ov.VERBS
            used_verbs.add(key)
            rels.append(Rel(name, col, parent, required, (col,) in t["unique"], drawn,
                            ov.VERBS.get(key, ov.DEFAULT_VERB)))
    for child, col, parent, verb, required in ov.CONCEPTUAL_LINKS:
        if child not in raw or parent not in raw:
            notes.append(f"erd_overlay.CONCEPTUAL_LINKS: {child} or {parent} is not drawn")
            continue
        rels.append(Rel(child, col, parent, required, False, True, verb, logical=False))
    for key in sorted(set(ov.VERBS) - used_verbs):
        notes.append(f"erd_overlay.VERBS{key} matches no foreign key")

    hidden = {(r.child, r.column): r.parent for r in rels if not r.drawn}
    tables = {}
    for name in grouped:
        if name not in raw:
            continue
        t = raw[name]
        fkcols = {c for c, _, _ in t["fks"]}
        rows = []
        for col, typ, _ in t["columns"]:
            key = ", ".join(k for k, on in (("PK", col in t["pk"]), ("FK", col in fkcols)) if on)
            text = f"{col}: {typ}"
            if (name, col) in hidden:
                text += f" → {hidden[(name, col)]}"
            rows.append((key, text))
        tables[name] = Table(name, rows, t["planned"])
    return tables, rels, notes


def srs_markdown_path():
    """The Markdown file given after --srs, or None when the option is not used."""
    if "--srs" not in sys.argv:
        return None
    position = sys.argv.index("--srs")
    if position + 1 >= len(sys.argv):
        sys.exit("--srs needs the path of the SRS Markdown file")
    return Path(sys.argv[position + 1])


def srs_differences(tables):
    srs_md = srs_markdown_path()
    if srs_md is None:
        return []
    if not srs_md.exists():
        return [f"{srs_md} not found; entity table not compared"]
    md = srs_md.read_text(encoding="utf-8")
    sec = md[md.index("#### 1.4.6"):]
    sec = sec[:sec.index("\n#", 5)]
    srs = set(re.findall(r"^\| \d+ \| ([A-Za-z]+) \|", sec, re.M))
    out = []
    if set(tables) - srs:
        out.append("drawn, not in the SRS entity table: " + ", ".join(sorted(set(tables) - srs)))
    if srs - set(tables):
        out.append("in the SRS entity table, not drawn: " + ", ".join(sorted(srs - set(tables))))
    return out


# ================================================================================================================ layout
def arrange(tables, rels, block_cols=3, per_row=4):
    """Placement shared by both figures: each feature group is a block, and the blocks sit on a grid.

    Inside a block a parent table is above its children (layers by foreign key, at most `per_row` tables a row).
    The blocks are assigned to grid cells so that groups with many relationships between them are close (exhaustive
    search over the cells, cost = relationships x grid distance). Finally the tables of every row are ordered by the
    position of the tables they are linked to (barycentre), so lines between blocks leave on the right side."""
    edges = [(r.child, r.parent) for r in rels if r.drawn and r.child != r.parent]
    neigh = {n: set() for n in tables}
    for c, p in edges:
        neigh[c].add(p)
        neigh[p].add(c)
    groups = [(g, [n for n in members if n in tables]) for g, members in ov.GROUPS]
    groups = [(g, m) for g, m in groups if m]
    gidx = {n: i for i, (_, m) in enumerate(groups) for n in m}
    # rows inside each block
    blocks = []
    for g, members in groups:
        inner = [(c, p) for c, p in edges if c in members and p in members]
        level = {n: 0 for n in members}
        for _ in members:
            for c, p in inner:
                level[c] = max(level[c], level[p] + 1)
        for n in sorted(members, key=lambda n: -level[n]):
            kids = [c for c, p in inner if p == n]
            if kids:
                level[n] = max(level[n], min(level[c] for c in kids) - 1)
        rows = []
        for L in range(max(level.values()) + 1):
            layer = [n for n in members if level[n] == L]
            size = -(-len(layer) // -(-len(layer) // per_row)) if layer else 1   # balanced: 7 -> 4 + 3
            rows += [layer[i:i + size] for i in range(0, len(layer), size)]
        blocks.append([r for r in rows if r])
    # blocks on the grid
    weight = {}
    for c, p in edges:
        a, b = gidx[c], gidx[p]
        if a != b:
            weight[(min(a, b), max(a, b))] = weight.get((min(a, b), max(a, b)), 0) + 1
    k = len(blocks)
    rows_n = -(-k // block_cols)
    cells = [(c, r) for r in range(rows_n) for c in range(block_cols)]
    import itertools
    import heapq as _hq
    ranked = []                                         # the 40 cheapest grid assignments
    for perm in itertools.permutations(range(len(cells)), k):
        cost = 0
        for (a, b), w in weight.items():
            (ca, ra), (cb, rb) = cells[perm[a]], cells[perm[b]]
            cost += w * (abs(ca - cb) + 1.3 * abs(ra - rb) + (0.6 if ca != cb and ra != rb else 0))
        if len(ranked) < 40:
            _hq.heappush(ranked, (-cost, perm))
        elif -cost > ranked[0][0]:
            _hq.heapreplace(ranked, (-cost, perm))
    ranked = [perm for _, perm in sorted(ranked, key=lambda x: -x[0])]
    cell_of = [cells[i] for i in ranked[0]]
    return dict(blocks=blocks, cell_of=cell_of, neigh=neigh, cols=block_cols, rows=rows_n,
                candidates=[[cells[i] for i in perm] for perm in ranked])


def place(arr, sizes, col_gap, row_gap, block_gap, x0=40, y0=40, reorder=True, packed=False):
    """Coordinates for one figure (its own table sizes) from the shared arrangement. packed: the blocks of a grid
    column are stacked right under each other instead of sitting on grid rows shared by all columns (less empty
    space)."""
    blocks, cell_of, neigh = arr["blocks"], arr["cell_of"], arr["neigh"]

    def block_size(rows):
        w = max(sum(sizes[n][0] for n in row) + col_gap * (len(row) - 1) for row in rows)
        h = sum(max(sizes[n][1] for n in row) for row in rows) + row_gap * (len(rows) - 1)
        return w, h

    def coords():
        bw = [0] * arr["cols"]
        bh = [0] * arr["rows"]
        for rows, (c, r) in zip(blocks, cell_of):
            w, h = block_size(rows)
            bw[c], bh[r] = max(bw[c], w), max(bh[r], h)
        cx = [x0]
        for i in range(1, arr["cols"]):
            cx.append(cx[-1] + bw[i - 1] + block_gap)
        cy = [y0]
        for i in range(1, arr["rows"]):
            cy.append(cy[-1] + bh[i - 1] + block_gap)
        boxes = {}
        col_y = {}
        for rows, (c, r) in sorted(zip(blocks, cell_of), key=lambda b: (b[1][0], b[1][1])):
            w, h = block_size(rows)
            if packed:
                y = col_y.get(c, y0)
                col_y[c] = y + h + block_gap
            else:
                y = cy[r]
            for row in rows:
                rw = sum(sizes[n][0] for n in row) + col_gap * (len(row) - 1)
                x = cx[c] + (bw[c] - rw) / 2
                for n in row:
                    boxes[n] = (snap(x), snap(y), sizes[n][0], sizes[n][1])
                    x += sizes[n][0] + col_gap
                y += max(sizes[n][1] for n in row) + row_gap
        return boxes

    for _ in range(4 if reorder else 0):               # order each row by where its links go
        boxes = coords()
        centre = {n: b[0] + b[2] / 2 for n, b in boxes.items()}
        for rows in blocks:
            for row in rows:
                row.sort(key=lambda n: sum(centre[m] for m in neigh[n]) / len(neigh[n]) if neigh[n] else centre[n])
    boxes = coords()
    W = snap(max(x + w for x, _, w, _ in boxes.values()) + x0)
    H = snap(max(y + h for _, y, _, h in boxes.values()) + y0)
    return boxes, W, H


# ================================================================================================================ routing
DIRS = {(1, 0): "E", (-1, 0): "W", (0, 1): "S", (0, -1): "N"}
# routing costs: a bend, running on / across / right beside another line, reusing a side of a table
BEND, OVER, CROSS, NEAR, PORT = 14, 40, 6, 5, 12
ANY_PORT_COST = 36       # a port that is not one of the preferred spots of a side (those cost 0..32)
CORNER_CLEARANCE = 20    # no port closer than this to a corner of a table (px)
MARKER_COST = 300        # crossing a line where its end marker (crow's foot, bar, circle) is drawn
MARKER_CELLS = 2         # grid steps past the stub at each end of a line that hold its end marker


class Router:
    def __init__(self, boxes, W, H, margin=20, stub=20, head=26, port_cost=PORT, corner_cost=150, soft_cost=500,
                 bend=BEND, cross=CROSS, near=NEAR):
        self.W, self.H, self.m, self.stub, self.head = W // G, H // G, margin // G, stub, head
        self.port_cost, self.corner_cost, self.soft_cost = port_cost, corner_cost, soft_cost
        self.bend, self.cross, self.near = bend, cross, near
        # how many routes use each mark, so a route can be taken out again (release) and routed anew
        self._uses, self._corner_uses, self._point_uses = {}, {}, {}
        self.last = None         # what the last route added (see release)
        self.blocked, self.hard = set(), set()
        for x, y, w, h in boxes.values():
            self.block(x, y, w, h, margin)
        self.used, self.port_used, self.corners, self.points = {}, {}, set(), set()
        # the cells next to each end of a line, where its end marker is drawn; another line should not cross them
        self.markers, self._marker_uses = set(), {}
        self.soft = set()        # diamonds: passable only at a high cost, so a line is never walled in

    def block(self, x, y, w, h, margin=10):
        for gx in range(int(x - margin) // G, int(x + w + margin) // G + 1):
            for gy in range(int(y - margin) // G, int(y + h + margin) // G + 1):
                self.blocked.add((gx, gy))
        for gx in range(int(x) // G, int(x + w) // G + 1):
            for gy in range(int(y) // G, int(y + h) // G + 1):
                self.hard.add((gx, gy))

    def ports(self, box, other):
        x, y, w, h = box
        ox, oy, ow, oh = other
        out = []
        lo, hi = max(y + self.head, oy + self.head), min(y + h, oy + oh)
        if hi - lo >= 2 * G:                           # facing tables: one straight line
            yy = snap((lo + hi) / 2)
            for xx, d in ((x + w, (1, 0)), (x, (-1, 0))):
                out.append(((xx, yy), ((xx + d[0] * self.stub) // G, yy // G), d, -4))
        lo, hi = max(x, ox), min(x + w, ox + ow)
        if hi - lo >= 2 * G:
            xx = snap((lo + hi) / 2)
            for yy, d in ((y + h, (0, 1)), (y, (0, -1))):
                out.append(((xx, yy), (xx // G, (yy + d[1] * self.stub) // G), d, -4))
        for side in "NSEW":
            if side in "NS":
                yy, d = (y, (0, -1)) if side == "N" else (y + h, (0, 1))
                pts = [(snap(x + f * w), yy) for f in (0.5, 0.3, 0.7, 0.15, 0.85, 0.4, 0.6, 0.22, 0.78)]
            else:
                xx, d = (x, (-1, 0)) if side == "W" else (x + w, (1, 0))
                pts = [(xx, snap(y + self.head + f * (h - self.head))) for f in (0.5, 0.3, 0.7, 0.15, 0.85)]
            for i, (px, py) in enumerate(pts):
                out.append(((px, py), ((px + d[0] * self.stub) // G, (py + d[1] * self.stub) // G), d, i * 4))
            # Every other grid point of the side is a port too, at a cost above the preferred ones but below the two
            # turns of a jog: a line that arrives in line with the side then goes straight in instead of turning twice
            # to reach a preferred port (user, 09/12/2026: "lines taking more turns than necessary because of their
            # anchor location").
            listed = set(pts)
            if side in "NS":
                side_points = [(px, yy) for px in range(snap(x) + CORNER_CLEARANCE, snap(x + w) - CORNER_CLEARANCE + 1, G)]
            else:
                side_points = [(xx, py) for py in range(snap(y + self.head) + G, snap(y + h) - CORNER_CLEARANCE + 1, G)]
            for px, py in side_points:
                if (px, py) not in listed:
                    out.append(((px, py), ((px + d[0] * self.stub) // G, (py + d[1] * self.stub) // G), d,
                                ANY_PORT_COST))
        return out

    def free(self, c, endpoints):
        return c in endpoints or (c not in self.blocked and 1 <= c[0] < self.W - 1 and 1 <= c[1] < self.H - 1)

    @staticmethod
    def stub_cells(port):
        (px, py), (sx, sy), d, _ = port
        cells, gx, gy = [], px // G, py // G
        while (gx, gy) != (sx, sy):
            gx, gy = gx + d[0], gy + d[1]
            cells.append((gx, gy))
        return cells

    def port_at(self, box, side, frac):
        """One fixed port: side N / S / E / W of the box, at frac (0..1) along that side."""
        x, y, w, h = box
        if side in "NS":
            px, py, d = snap(x + frac * w), (y if side == "N" else y + h), ((0, -1) if side == "N" else (0, 1))
        else:
            px, py = (x if side == "W" else x + w), snap(y + self.head + frac * (h - self.head))
            d = (-1, 0) if side == "W" else (1, 0)
        return ((px, py), ((px + d[0] * self.stub) // G, (py + d[1] * self.stub) // G), d, -4)

    def route(self, a, abox, b, bbox, start_at=None, goal_at=None):
        """start_at / goal_at: (side, frac) to fix where the line leaves a / enters b (see port_at)."""
        starts = [self.port_at(abox, *start_at)] if start_at else self.ports(abox, bbox)
        goals = {p[1]: p for p in reversed([self.port_at(bbox, *goal_at)] if goal_at else self.ports(bbox, abox))}
        endpoints = set()
        for p in starts + list(goals.values()):
            endpoints.update(self.stub_cells(p))
        pq, best, prev = [], {}, {}
        for p in starts:
            st = (p[1], p[2])
            cost = max(0, p[3] + 4) + self.port_cost * self.port_used.get((a, p[2]), 0) + (80 if p[0] in self.points else 0)
            best[st], prev[st] = cost, (None, p)
            heapq.heappush(pq, (cost, st))
        found = None
        while pq:
            cost, st = heapq.heappop(pq)
            if cost > best.get(st, 1e18):
                continue
            c, d = st
            if c in goals:
                g = goals[c]
                extra = 0 if d == (-g[2][0], -g[2][1]) else self.bend
                total = cost + extra + max(0, g[3] + 4) + self.port_cost * self.port_used.get((b, g[2]), 0) + \
                    (80 if g[0] in self.points else 0)
                if found is None or total < found[0]:
                    found = (total, st, g)
                continue
            if found and cost > found[0]:
                break
            for nd in DIRS:
                if nd == (-d[0], -d[1]):
                    continue
                nc = (c[0] + nd[0], c[1] + nd[1])
                if not self.free(nc, endpoints):
                    continue
                orient = "H" if nd[1] == 0 else "V"
                u = self.used.get(nc, ())
                step = 1 + (self.bend if nd != d else 0) + (OVER if orient in u else 0) + \
                    (self.cross if u and orient not in u else 0)
                side = [(nc[0], nc[1] - 1), (nc[0], nc[1] + 1)] if orient == "H" else \
                    [(nc[0] - 1, nc[1]), (nc[0] + 1, nc[1])]
                if any(orient in self.used.get(q, ()) for q in side):   # keep a gap to a parallel line
                    step += self.near
                if nd != d and c in self.used:         # never turn on, or pass through a corner of, another line
                    step += self.corner_cost
                if nc in self.corners:
                    step += self.corner_cost
                if nc in self.soft:
                    step += self.soft_cost
                if nc in self.markers:                 # a crossing here would sit on another line's end marker
                    step += MARKER_COST
                ns = (nc, nd)
                if cost + step < best.get(ns, 1e18):
                    best[ns], prev[ns] = cost + step, (st, None)
                    heapq.heappush(pq, (cost + step, ns))
        if not found:
            raise SystemExit(f"no route {a} -> {b}")
        _, st, goal = found
        cells = []
        while True:
            p, port = prev[st]
            cells.append(st[0])
            if p is None:
                start_port = port
                break
            st = p
        cells.reverse()
        rec = dict(marks=[], corners=[], points=[start_port[0], goal[0]], ports=[(a, start_port[2]), (b, goal[2])])
        rec["markers"] = []
        for cell in cells[:MARKER_CELLS] + cells[-MARKER_CELLS:]:
            if cell not in rec["markers"]:
                rec["markers"].append(cell)
        for i in range(1, len(cells) - 1):
            a0, a1, a2 = cells[i - 1], cells[i], cells[i + 1]
            if (a0[0] == a1[0]) != (a1[0] == a2[0]):
                rec["corners"].append(a1)
        for i, cell in enumerate(cells):
            o = set()
            if i and cells[i - 1][1] == cell[1]:
                o.add("H")
            if i and cells[i - 1][0] == cell[0]:
                o.add("V")
            rec["marks"] += [(cell, x) for x in (o or {"H", "V"})]
        self.take(rec)
        pts = [start_port[0]] + [(cx * G, cy * G) for cx, cy in cells] + [goal[0]]
        return simplify(pts), start_port[2], goal[2]

    def take(self, rec):
        """Mark the cells, corners, end points and ports of a route as used."""
        for cell, o in rec["marks"]:
            self._uses[(cell, o)] = self._uses.get((cell, o), 0) + 1
            self.used.setdefault(cell, set()).add(o)
        for c in rec["corners"]:
            self._corner_uses[c] = self._corner_uses.get(c, 0) + 1
            self.corners.add(c)
        for p in rec["points"]:
            self._point_uses[p] = self._point_uses.get(p, 0) + 1
            self.points.add(p)
        for k in rec["ports"]:
            self.port_used[k] = self.port_used.get(k, 0) + 1
        for cell in rec.get("markers", []):
            self._marker_uses[cell] = self._marker_uses.get(cell, 0) + 1
            self.markers.add(cell)
        self.last = rec

    def release(self, rec):
        """Take a route out again (rip-up), so it can be routed anew around all the others."""
        for cell, o in rec["marks"]:
            self._uses[(cell, o)] -= 1
            if not self._uses[(cell, o)]:
                self.used[cell].discard(o)
                if not self.used[cell]:
                    del self.used[cell]
        for c in rec["corners"]:
            self._corner_uses[c] -= 1
            if not self._corner_uses[c]:
                self.corners.discard(c)
        for p in rec["points"]:
            self._point_uses[p] -= 1
            if not self._point_uses[p]:
                self.points.discard(p)
        for k in rec["ports"]:
            self.port_used[k] -= 1
        for cell in rec.get("markers", []):
            self._marker_uses[cell] -= 1
            if not self._marker_uses[cell]:
                self.markers.discard(cell)

    def self_loop(self, box):
        """A relationship of a table with itself: out of the right side and back in, lower down (a table with
        columns), or out of the left side and back in from below (an entity box of the conceptual ERD, with room
        for the diamond on the first segment)."""
        x, y, w, h = box
        if self.head:
            y1, y2 = snap(y + self.head + (h - self.head) * 0.3), snap(y + self.head + (h - self.head) * 0.7)
            xo = x + w + 4 * G
            pts = [(x + w, y1), (xo, y1), (xo, y2), (x + w, y2)]
            out = (1, 0), (1, 0)
        else:   # left side, where an entity of the conceptual ERD has the fewest lines
            ym, xo, yb = snap(y + h / 2), x - 14 * G, y + h + 6 * G
            xb = snap(x + w * 0.25)
            pts = [(x, ym), (xo, ym), (xo, yb), (xb, yb), (xb, y + h)]
            out = (-1, 0), (0, 1)
        marks = [((gx, gy), o) for (ax, ay), (bx, by) in zip(pts, pts[1:])
                 for gx in range(min(ax, bx) // G, max(ax, bx) // G + 1)
                 for gy in range(min(ay, by) // G, max(ay, by) // G + 1) for o in ("H", "V")]
        self.take(dict(marks=marks, corners=[], points=[], ports=[]))
        return pts, *out


def simplify(pts):
    out = [pts[0]]
    for p in pts[1:]:
        if len(out) >= 2 and (out[-2][0] == out[-1][0] == p[0] or out[-2][1] == out[-1][1] == p[1]):
            out[-1] = p
        elif p != out[-1]:
            out.append(p)
    return out


def manhattan(a, b):
    return abs(a[0] + a[2] / 2 - b[0] - b[2] / 2) + abs(a[1] + a[3] / 2 - b[1] - b[3] / 2)


def seglen(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


# ================================================================================================================ drawio
BASE = "strokeColor=default;fontColor=default;fillColor=none;html=1;whiteSpace=wrap;"


def mxfile(cells, name):
    return (f'<mxfile host="srs-erd"><diagram name="{html.escape(name)}" id="p1"><mxGraphModel grid="0" page="0" '
            'background="none"><root><mxCell id="0"/><mxCell id="1" parent="0"/>'
            + "".join(cells) + "</root></mxGraphModel></diagram></mxfile>\n")


def vertex(cid, x, y, w, h, value, style, parent="1", extra=""):
    return (f'<mxCell id="{cid}" value="{html.escape(value, quote=True)}" style="{BASE}{style}" vertex="1" '
            f'parent="{parent}"><mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry">{extra}'
            f'</mxGeometry></mxCell>')


def edge(cid, pts, style, src=None, dst=None, box_s=None, box_d=None):
    inner = "".join(f'<mxPoint x="{x}" y="{y}"/>' for x, y in pts[1:-1])
    arr = f'<Array as="points">{inner}</Array>' if inner else ""
    attach = ""
    if src:
        x, y, w, h = box_s
        attach += f' source="{src}"'
        style += f"exitX={(pts[0][0] - x) / w:.4f};exitY={(pts[0][1] - y) / h:.4f};exitPerimeter=0;"
    if dst:
        x, y, w, h = box_d
        attach += f' target="{dst}"'
        style += f"entryX={(pts[-1][0] - x) / w:.4f};entryY={(pts[-1][1] - y) / h:.4f};entryPerimeter=0;"
    return (f'<mxCell id="{cid}" style="edgeStyle=none;rounded=0;html=1;strokeColor=default;{style}" edge="1" '
            f'parent="1"{attach}><mxGeometry relative="1" as="geometry">{arr}'
            f'<mxPoint x="{pts[0][0]}" y="{pts[0][1]}" as="sourcePoint"/>'
            f'<mxPoint x="{pts[-1][0]}" y="{pts[-1][1]}" as="targetPoint"/></mxGeometry></mxCell>')


def save(cells, stem, name):
    FIG.mkdir(exist_ok=True)
    src = FIG / f"{stem}.drawio"
    src.write_text(mxfile(cells, name), encoding="utf-8")
    print(export_png(src))


# ================================================================================================================ figures
HEAD_H, ROW_H, KEY_W = 26, 18, 40


def route_all(rels, boxes, router):
    """Route the relationships shortest first; yields (rel, points, child side, parent side) one at a time, so the
    caller can block what it adds (a diamond) before the next line is routed."""
    for r in sorted((r for r in rels if r.drawn), key=lambda r: manhattan(boxes[r.child], boxes[r.parent])):
        if r.child == r.parent:
            yield (r, *router.self_loop(boxes[r.child]))
        else:
            yield (r, *router.route(r.child, boxes[r.child], r.parent, boxes[r.parent]))


def logical(tables, rels, arr):
    sizes = {}
    for n, t in tables.items():
        longest = max(text_w(text, 11) for _, text in t.rows)
        sizes[n] = (snap(max(text_w(n, 12) + 40, KEY_W + longest + 24)), HEAD_H + ROW_H * len(t.rows) + 6)
    boxes, W, H = place(arr, sizes, col_gap=60, row_gap=60, block_gap=140)
    cells, ids = [], {}
    for i, (n, (x, y, w, h)) in enumerate(boxes.items()):
        tid = ids[n] = f"t{i}"
        cells.append(vertex(tid, x, y, w, h, n, f"shape=table;startSize={HEAD_H};container=1;collapsible=0;"
                            "childLayout=tableLayout;fixedRows=1;rowLines=0;fontStyle=1;align=center;resizeLast=1;"
                            "fontSize=12;"))
        for k, (key, text) in enumerate(tables[n].rows):
            rid = f"{tid}r{k}"
            cells.append(vertex(rid, 0, HEAD_H + k * ROW_H, w, ROW_H, "", "shape=tableRow;horizontal=0;"
                                "startSize=0;swimlaneHead=0;swimlaneBody=0;collapsible=0;dropTarget=0;"
                                "points=[[0,0.5],[1,0.5]];portConstraint=eastwest;top=0;left=0;right=0;bottom=0;",
                                parent=tid))
            cells.append(vertex(f"{rid}k", 0, 0, KEY_W, ROW_H, key, "shape=partialRectangle;connectable=0;top=0;"
                                "left=0;bottom=0;right=0;fontStyle=1;fontSize=10;overflow=hidden;", parent=rid,
                                extra=f'<mxRectangle width="{KEY_W}" height="{ROW_H}" as="alternateBounds"/>'))
            cells.append(vertex(f"{rid}c", KEY_W, 0, w - KEY_W, ROW_H, text, "shape=partialRectangle;connectable=0;"
                                "top=0;left=0;bottom=0;right=0;align=left;spacingLeft=4;fontSize=11;"
                                "overflow=hidden;", parent=rid,
                                extra=f'<mxRectangle width="{w - KEY_W}" height="{ROW_H}" as="alternateBounds"/>'))
    router = Router(boxes, W, H)
    for k, (r, pts, _, _) in enumerate(route_all([r for r in rels if r.logical], boxes, router)):
        child_end = "ERzeroToOne" if r.one_to_one else "ERmany"
        parent_end = "ERmandOne" if r.required else "ERzeroToOne"
        cells.append(edge(f"e{k}", pts, f"startArrow={child_end};startFill=0;endArrow={parent_end};endFill=0;"
                          "startSize=10;endSize=10;", ids[r.child], ids[r.parent], boxes[r.child], boxes[r.parent]))
    save(cells, "fig_1_4_6_logical_erd", "Logical ERD")


DW, DH = 96, 44


CW, CH = 330, 190          # conceptual ERD: grid cell (an entity box sits in the middle of its cell)


def _clip_box(cx, cy, w, h, tx, ty):
    """Point where the line from the centre (cx, cy) of a w x h box towards (tx, ty) leaves the box."""
    dx, dy = tx - cx, ty - cy
    if dx == 0 and dy == 0:
        return cx, cy
    t = min((w / 2) / abs(dx) if dx else 1e9, (h / 2) / abs(dy) if dy else 1e9)
    return cx + dx * t, cy + dy * t


def _clip_diamond(cx, cy, tx, ty):
    """Point where the line from the centre of a diamond towards (tx, ty) meets its border."""
    dx, dy = tx - cx, ty - cy
    t = 1 / (abs(dx) / (DW / 2) + abs(dy) / (DH / 2))
    return cx + dx * t, cy + dy * t


def _seg_box(p, q, box, pad=12):
    """True when the segment p-q passes through the box (x, y, w, h) grown by pad (Liang-Barsky)."""
    x0, y0, x1, y1 = box[0] - pad, box[1] - pad, box[0] + box[2] + pad, box[1] + box[3] + pad
    if max(p[0], q[0]) < x0 or min(p[0], q[0]) > x1 or max(p[1], q[1]) < y0 or min(p[1], q[1]) > y1:
        return False                                   # quick reject: bounding boxes apart
    dx, dy = q[0] - p[0], q[1] - p[1]
    t0, t1 = 0.0, 1.0
    for pk, qk in ((-dx, p[0] - x0), (dx, x1 - p[0]), (-dy, p[1] - y0), (dy, y1 - p[1])):
        if pk == 0:
            if qk < 0:
                return False
        else:
            t = qk / pk
            if pk < 0:
                t0 = max(t0, t)
            else:
                t1 = min(t1, t)
    return t0 < t1


def _cross(p1, p2, p3, p4):
    if len({p1, p2, p3, p4}) < 4:
        return False

    def o(a, b, c):
        v = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        return (v > 0) - (v < 0)
    return o(p1, p2, p3) != o(p1, p2, p4) and o(p3, p4, p1) != o(p3, p4, p2)


def grid_layout(tables, rels, arr, sizes, cols=9, rows=7, iters=30000, seeds=(7, 11, 23, 42)):
    """Conceptual ERD, as in the G81 sample: hub entities in the middle and straight (also diagonal) lines to the
    entities they are related to, with the diamond in the middle of the line. Every entity gets a cell of a
    cols x rows grid, chosen by simulated annealing. Cost of a placement: the length of every relationship (squared,
    so long lines are rare; the 8 cells around an entity are all near), every crossing of two relationships, and a
    relationship line passing through another entity. Runs from several fixed seeds and keeps the cheapest, so the
    result is the same on every run."""
    import math
    import random
    names = list(tables)
    edges = [(r.child, r.parent) for r in rels if r.drawn and r.child != r.parent]
    inc = {n: [i for i, (a, b) in enumerate(edges) if n in (a, b)] for n in names}
    start, W0, H0 = place(arr, {n: (100, 60) for n in names}, col_gap=20, row_gap=20, block_gap=60)
    pos, taken = {}, {}

    def centre(n):
        c, r = pos[n]
        return (c * CW + CW / 2, r * CH + CH / 2)

    def box(n):
        x, y = centre(n)
        w, h = sizes[n]
        return (x - w / 2, y - h / 2, w, h)

    def edge_cost(i):
        a, b = edges[i]
        pa, pb = centre(a), centre(b)
        d = math.hypot((pa[0] - pb[0]) / CW, (pa[1] - pb[1]) / CH)
        cost = 1.5 * d * d
        for n in names:                                # a line through another entity
            if n not in (a, b) and _seg_box(pa, pb, box(n)):
                cost += 25
        return cost

    def through(n):
        """Lines of other relationships that pass through entity n."""
        bx = box(n)
        return sum(25 for i, (a, b) in enumerate(edges) if n not in (a, b) and _seg_box(centre(a), centre(b), bx))

    def crossings(i, skip):
        a, b = edges[i]
        pa, pb = pos[a], pos[b]
        return sum(1 for j, (c, d) in enumerate(edges) if j != i and j not in skip and _cross(pa, pb, pos[c], pos[d]))

    def node_cost(ns):
        ids = sorted({i for n in ns for i in inc[n]})
        return (sum(edge_cost(i) for i in ids) + 8.0 * sum(crossings(i, set(ids[:k])) for k, i in enumerate(ids))
                + sum(through(n) for n in ns))

    def anneal(seed):
        rnd = random.Random(seed)
        pos.clear()
        taken.clear()
        for n in sorted(names, key=lambda n: (start[n][1], start[n][0])):
            c = min(cols - 1, int(start[n][0] / W0 * cols))
            r = min(rows - 1, int(start[n][1] / H0 * rows))
            _, cc, rr = min((abs(cc - c) + abs(rr - r), cc, rr) for cc in range(cols) for rr in range(rows)
                            if (cc, rr) not in taken)
            pos[n], taken[(cc, rr)] = (cc, rr), n
        T0, T1 = 8.0, 0.05
        for it in range(iters):
            T = T0 * (T1 / T0) ** (it / iters)
            n = rnd.choice(names)
            c0, r0 = pos[n]
            if rnd.random() < 0.7:
                cc, rr = max(0, min(cols - 1, c0 + rnd.randint(-2, 2))), max(0, min(rows - 1, r0 + rnd.randint(-2, 2)))
            else:
                cc, rr = rnd.randrange(cols), rnd.randrange(rows)
            if (cc, rr) == (c0, r0):
                continue
            other = taken.get((cc, rr))
            moved = [n] + ([other] if other else [])
            before = node_cost(moved)
            del taken[(c0, r0)]
            if other:
                pos[other], taken[(c0, r0)] = (c0, r0), other
            pos[n], taken[(cc, rr)] = (cc, rr), n
            after = node_cost(moved)
            if after <= before or rnd.random() < math.exp((before - after) / T):
                continue
            del taken[(cc, rr)]
            if other:
                pos[other], taken[(cc, rr)] = (cc, rr), other
                del taken[(c0, r0)]
            pos[n], taken[(c0, r0)] = (c0, r0), n
        return node_cost(names)

    best = None
    for seed in seeds:
        cost = anneal(seed)
        if best is None or cost < best[0]:
            best = (cost, dict(pos))
    pos = best[1]
    used_c = sorted({c for c, _ in pos.values()})
    used_r = sorted({r for _, r in pos.values()})
    return {n: (used_c.index(c), used_r.index(r)) for n, (c, r) in pos.items()}, len(used_c), len(used_r)


def conceptual(tables, rels, arr):
    sizes = {n: (snap(max(170, text_w(n, 12.5) + 40)), 50) for n in tables}
    grid, ncols, nrows = grid_layout(tables, rels, arr, sizes)
    boxes = {n: (snap(40 + c * CW + (CW - sizes[n][0]) / 2), snap(40 + r * CH + (CH - sizes[n][1]) / 2),
                 *sizes[n]) for n, (c, r) in grid.items()}
    cells, ids = [], {}
    for i, (n, (x, y, w, h)) in enumerate(boxes.items()):
        ids[n] = f"t{i}"
        cells.append(vertex(ids[n], x, y, w, h, n, "rounded=0;fontStyle=1;fontSize=12;"))
    drawn = [x for x in rels if x.drawn]
    # straight lines first (box centre to box centre); relationships between the same two entities side by side
    pair = {}
    for r in drawn:
        if r.child != r.parent:
            pair.setdefault(frozenset((r.child, r.parent)), []).append(r)
    segs = {}
    for group in pair.values():
        for k, r in enumerate(group):
            bc, bp = boxes[r.child], boxes[r.parent]
            cc = (bc[0] + bc[2] / 2, bc[1] + bc[3] / 2)
            cp = (bp[0] + bp[2] / 2, bp[1] + bp[3] / 2)
            dx, dy = cp[0] - cc[0], cp[1] - cc[1]
            n = max(1e-9, (dx * dx + dy * dy) ** 0.5)
            off = (k - (len(group) - 1) / 2) * 56      # sideways offset of a parallel relationship
            ox, oy = -dy / n * off, dx / n * off
            cc, cp = (cc[0] + ox, cc[1] + oy), (cp[0] + ox, cp[1] + oy)
            segs[id(r)] = (_clip_box(*cc, bc[2] - 2 * abs(ox) if abs(dy) > abs(dx) else bc[2],
                                     bc[3] - 2 * abs(oy) if abs(dx) > abs(dy) else bc[3], *cp),
                           _clip_box(*cp, bp[2] - 2 * abs(ox) if abs(dy) > abs(dx) else bp[2],
                                     bp[3] - 2 * abs(oy) if abs(dx) > abs(dy) else bp[3], *cc))
    placed = []                                         # diamonds already placed: (x, y)

    def free_spot(x, y):
        if any(abs(x - px) < DW + 8 and abs(y - py) < DH + 8 for px, py in placed):
            return False
        return not any(_seg_box((x - DW / 2, y), (x + DW / 2, y), b, pad=6) or
                       _seg_box((x, y - DH / 2), (x, y + DH / 2), b, pad=6) for b in boxes.values())

    def length(r):
        if r.child == r.parent:
            return 0
        (ax, ay), (bx, by) = segs[id(r)]
        return abs(ax - bx) + abs(ay - by)

    # short lines first: their diamond has no room to move; a long line moves its diamond along the line instead
    for k, r in enumerate(sorted(drawn, key=length)):
        bc, bp = boxes[r.child], boxes[r.parent]
        if r.child == r.parent:                         # self relationship: a diamond at the freest corner
            x, y, w, h = bc
            best = None
            for sx, sy in ((1, -1), (1, 1), (-1, -1), (-1, 1)):
                mx = x + w / 2 + sx * (w / 2 + DW / 2 + 30)
                my = y + h / 2 + sy * (h / 2 + DH / 2 + 30)
                pa = (x + w / 2 + sx * w * 0.3, y + h / 2 + sy * h / 2)       # leaves the top / bottom side
                pb = (x + w / 2 + sx * w / 2, y + h / 2 + sy * h * 0.1)       # comes back on the left / right side
                clash = sum(1 for (u, v) in segs.values() if _seg_box(u, v, (mx - DW / 2, my - DH / 2, DW, DH)))
                clash += 0 if free_spot(mx, my) else 10
                if best is None or clash < best[0]:
                    best = (clash, mx, my, pa, pb)
            _, mx, my, pa, pb = best
            s1, s2 = _clip_diamond(mx, my, *pa), _clip_diamond(mx, my, *pb)
            line_a, line_b = [pa, s1], [s2, pb]
            ends = ((pa, (s1[0] - pa[0], s1[1] - pa[1])), (pb, (s2[0] - pb[0], s2[1] - pb[1])))
        else:                                           # diamond in the middle, or moved along the line if taken
            ea, eb = segs[id(r)]
            for t in [0.5] + [0.5 + sgn * i / 40 for i in range(1, 13) for sgn in (-1, 1)]:
                mx, my = ea[0] + (eb[0] - ea[0]) * t, ea[1] + (eb[1] - ea[1]) * t
                if free_spot(mx, my):
                    break
            else:
                mx, my = (ea[0] + eb[0]) / 2, (ea[1] + eb[1]) / 2
            s1, s2 = _clip_diamond(mx, my, *ea), _clip_diamond(mx, my, *eb)
            line_a, line_b = [ea, s1], [s2, eb]
            ends = ((ea, (s1[0] - ea[0], s1[1] - ea[1])), (eb, (s2[0] - eb[0], s2[1] - eb[1])))
        mx, my = round(mx), round(my)
        placed.append((mx, my))
        r1 = lambda q: (round(q[0], 1), round(q[1], 1))  # noqa: E731
        cells.append(vertex(f"d{k}", mx - DW / 2, my - DH / 2, DW, DH, r.verb, "rhombus;fontSize=10;"))
        cells.append(edge(f"e{k}a", [r1(q) for q in line_a], "endArrow=none;startArrow=none;", ids[r.child], None, bc))
        cells.append(edge(f"e{k}b", [r1(q) for q in line_b], "endArrow=none;startArrow=none;", None, ids[r.parent],
                          None, bp))
        for (q, d), lab, tag in zip(ends, ("1" if r.one_to_one else "N", "1"), ("c", "p")):
            n = max(1e-9, (d[0] ** 2 + d[1] ** 2) ** 0.5)
            ux, uy = d[0] / n, d[1] / n                 # along the line, away from the entity
            lx, ly = q[0] + ux * 16 - uy * 10, q[1] + uy * 16 + ux * 10
            cells.append(vertex(f"l{k}{tag}", round(lx - 8), round(ly - 8), 16, 16, lab,
                                "text;strokeColor=none;fontSize=10;align=center;verticalAlign=middle;"))
    save(cells, "fig_1_4_5_conceptual_erd", "Conceptual ERD")


def main():
    tables, rels, notes = load_model()
    drawn = sum(r.drawn for r in rels)
    links = sum(not r.logical for r in rels)
    print(f"{len(tables)} entities ({sum(t.planned for t in tables.values())} planned), {len(rels) - links} foreign keys, "
          f"{drawn} drawn as relationships ({links} without a foreign key, conceptual ERD only)")
    for line in notes + srs_differences(tables):
        print("note:", line)
    if "--check" in sys.argv:
        return
    arr = arrange(tables, rels)
    logical(tables, rels, arr)
    conceptual(tables, rels, arr)


if __name__ == "__main__":
    main()
