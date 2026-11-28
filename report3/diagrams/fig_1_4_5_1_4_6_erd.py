"""Figures 1.4.5 Entity Relationship Diagram (conceptual, Chen notation) and 1.4.6 Logical ERD (SSAWP-147).

Format of the G81 sample (docs/sample): the conceptual ERD shows entities, relationship diamonds and 1 / N; the
logical ERD shows every table with its typed columns (PK / FK) and crow's-foot relationships. Black and white.

The figures are drawn as SVG (the source of truth for the image) and rendered to PNG with headless Chromium;
the same geometry is also written as an editable .drawio file. Entities and relationships: erd_model.py.

Layout: tables sit on a hand-chosen grid (GRID / CGRID). Every relationship line is routed automatically on a
10 px grid with A*: orthogonal segments, never through a table (tables are obstacles with a margin), as few bends
as possible, and a penalty for running along or across another line. A line between two tables that face each
other is therefore a single straight segment.

Usage:  python3 fig_1_4_5_1_4_6_erd.py            # both figures
"""
import heapq
import os
import shutil
import html
import subprocess
import tempfile
from pathlib import Path

from erd_model import ENTITIES, RELS

FIG = Path(__file__).resolve().parents[1] / "figures"
# Headless Chrome renders the SVG to PNG: $CHROME, else the local build named in tests/system/lib/chromium.ts, else
# chromium / google-chrome on PATH (GitHub Actions).
CHROME = os.environ.get("CHROME") or next(
    (c for c in ["/home/aika/programs/chromiums/chrome_linux_1422160/chrome"] if Path(c).exists()), None) or \
    shutil.which("chromium") or shutil.which("google-chrome") or "chromium"
G = 10                      # routing grid
FONT = "Helvetica, Arial, sans-serif"

# column / row of each table (logical ERD)
GRID = {
    "Permission": (0, 0), "RolePermission": (1, 0), "Role": (2, 0), "UserRole": (3, 0), "User": (4, 0),
    "VerificationToken": (5, 0), "Notification": (6, 0), "AuditLog": (7, 0),
    "StaffProfile": (2, 1), "Announcement": (3, 1), "Guardian": (4, 1), "AccountRequestItem": (5, 1),
    "AccountRequest": (6, 1),
    "HomeroomAssignment": (2, 2), "StudentGuardian": (4, 2), "RequestStatusHistory": (6, 2),
    "RequestAttachment": (7, 2),
    "SchoolCalendarDay": (0, 3), "SchoolYear": (1, 3), "Class": (2, 3), "ClassAssignment": (3, 3),
    "Student": (4, 3), "AdministrativeRequest": (6, 3), "LeaveRequest": (7, 3),
    "ClassSchedule": (1, 4), "ClassPost": (2, 4), "AttendanceRecord": (3, 4), "LunchRegistration": (4, 4),
    "StudentEvaluation": (5, 4), "DocumentRequestDetail": (6, 4), "ClassTransferDetail": (7, 4),
    "PostAttachment": (1, 5), "PostComment": (2, 5), "PostReaction": (3, 5), "LunchServiceDay": (4, 5),
    "BoardingIncident": (5, 5), "IssuedDocument": (6, 5),
}
assert set(GRID) == set(ENTITIES), set(GRID) ^ set(ENTITIES)


def snap(v):
    return int(round(v / G)) * G


def text_w(s, px):
    return len(s) * px * 0.56


# ------------------------------------------------------------------------------------------------ layout
def layout(sizes, col_gap, row_gap, x0=40, y0=60):
    cols = max(c for c, _ in GRID.values()) + 1
    rows = max(r for _, r in GRID.values()) + 1
    cw = [max([sizes[n][0] for n, (c, _) in GRID.items() if c == i] or [0]) for i in range(cols)]
    rh = [max([sizes[n][1] for n, (_, r) in GRID.items() if r == i] or [0]) for i in range(rows)]
    cx = [x0]
    for i in range(1, cols):
        cx.append(snap(cx[-1] + cw[i - 1] + col_gap))
    ry = [y0]
    for i in range(1, rows):
        ry.append(snap(ry[-1] + rh[i - 1] + row_gap))
    boxes = {}
    for n, (c, r) in GRID.items():
        w, h = sizes[n]
        boxes[n] = (snap(cx[c] + (cw[c] - w) / 2), ry[r], w, h)  # centred in its column, top-aligned
    W = cx[-1] + cw[-1] + x0
    H = ry[-1] + rh[-1] + y0 + 20
    return boxes, snap(W), snap(H)


# ------------------------------------------------------------------------------------------------ routing
DIRS = {(1, 0): "E", (-1, 0): "W", (0, 1): "S", (0, -1): "N"}


class Router:
    def __init__(self, boxes, W, H, margin=20, stub=20, head=26):
        self.W, self.H, self.m, self.stub, self.head = W // G, H // G, margin // G, stub, head
        self.blocked = set()
        self.hard = set()        # cells covered by a table or a diamond (no margin)
        for x, y, w, h in boxes.values():
            for gx in range(x // G, (x + w) // G + 1):
                for gy in range(y // G, (y + h) // G + 1):
                    self.hard.add((gx, gy))
            for gx in range((x // G) - self.m, (x + w) // G + self.m + 1):
                for gy in range((y // G) - self.m, (y + h) // G + self.m + 1):
                    self.blocked.add((gx, gy))
        self.used = {}           # (gx, gy) -> set of "H"/"V"
        self.port_used = {}      # (box, side) -> count
        self.corners = set()     # cells where an earlier line turns

    def block(self, x, y, w, h, margin=10):
        """Mark an extra obstacle (e.g. a relationship diamond already placed)."""
        for gx in range(int(x - margin) // G, int(x + w + margin) // G + 1):
            for gy in range(int(y - margin) // G, int(y + h + margin) // G + 1):
                self.blocked.add((gx, gy))
                self.hard.add((gx, gy))

    def ports(self, name, box, other, sides=("N", "S", "E", "W")):
        """Port candidates: (edge point, stub point in grid units, outward direction, cost). Besides fixed
        points on each side, a port in the middle of the range the two boxes share (horizontally or
        vertically) is offered first, so facing tables get one straight line."""
        x, y, w, h = box
        ox, oy, ow, oh = other
        out = []
        lo, hi = max(y + self.head, oy + self.head), min(y + h, oy + oh)
        if hi - lo >= 2 * G:
            yy = snap((lo + hi) / 2)
            for side, xx, d in (("E", x + w, (1, 0)), ("W", x, (-1, 0))):
                out.append(((xx, yy), ((xx + d[0] * self.stub) // G, yy // G), d, -4))
        lo, hi = max(x, ox), min(x + w, ox + ow)
        if hi - lo >= 2 * G:
            xx = snap((lo + hi) / 2)
            for side, yy, d in (("S", y + h, (0, 1)), ("N", y, (0, -1))):
                out.append(((xx, yy), (xx // G, (yy + d[1] * self.stub) // G), d, -4))
        for side in sides:
            if side in "NS":
                fracs = [0.5, 0.3, 0.7, 0.15, 0.85]
                yy = y if side == "N" else y + h
                d = (0, -1) if side == "N" else (0, 1)
                pts = [(snap(x + f * w), yy) for f in fracs]
            else:
                fracs = [0.5, 0.3, 0.7]
                xx = x if side == "W" else x + w
                d = (-1, 0) if side == "W" else (1, 0)
                pts = [(xx, snap(y + self.head + f * (h - self.head))) for f in fracs]
            for i, (px, py) in enumerate(pts):
                sx, sy = px + d[0] * self.stub, py + d[1] * self.stub
                # stubs are taken off the obstacle map; prefer the centre, then the other points
                out.append(((px, py), (sx // G, sy // G), d, i * 6))
        return out

    def free(self, c, endpoints):
        return c in endpoints or (c not in self.blocked and 2 <= c[0] < self.W - 2 and 2 <= c[1] < self.H - 2)

    def stub_cells(self, port):
        (px, py), (sx, sy), d, _ = port
        cells = []
        gx, gy = px // G, py // G
        while (gx, gy) != (sx, sy):
            gx, gy = gx + d[0], gy + d[1]
            cells.append((gx, gy))
        return cells

    def route(self, a, abox, b, bbox):
        starts = self.ports(a, abox, bbox)
        goals = {}
        for p in reversed(self.ports(b, bbox, abox)):
            goals[p[1]] = p
        endpoints = set()
        for p in starts + list(goals.values()):
            endpoints.update(self.stub_cells(p))
        pq, best, prev = [], {}, {}
        for p in starts:
            st = (p[1], p[2])
            cost = max(0, p[3] + 4) + 3 * self.port_used.get((a, p[2]), 0)
            best[st] = cost
            prev[st] = (None, p)
            heapq.heappush(pq, (cost, st))
        BEND, OVER, CROSS = 14, 40, 6
        found = None
        while pq:
            cost, st = heapq.heappop(pq)
            if cost > best.get(st, 1e18):
                continue
            (c, d) = st
            if c in goals:
                g = goals[c]
                inward = (-g[2][0], -g[2][1])
                extra = 0 if d == inward else BEND
                total = cost + extra + max(0, g[3] + 4) + 3 * self.port_used.get((b, g[2]), 0)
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
                step = 1 + (BEND if nd != d else 0) + (OVER if orient in u else 0) + \
                    (CROSS if u and orient not in u else 0)
                # never turn on another line, never pass through another line's corner: either would make
                # two relationships look joined
                if nd != d and c in self.used:
                    step += 150
                if nc in self.corners:
                    step += 150
                ns = (nc, nd)
                if cost + step < best.get(ns, 1e18):
                    best[ns] = cost + step
                    prev[ns] = (st, None)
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
        for i in range(1, len(cells) - 1):
            a0, a1, a2 = cells[i - 1], cells[i], cells[i + 1]
            if (a0[0] == a1[0]) != (a1[0] == a2[0]):
                self.corners.add(a1)
        for i, cell in enumerate(cells):
            o = set()
            if i > 0 and cells[i - 1][1] == cell[1]:
                o.add("H")
            if i > 0 and cells[i - 1][0] == cell[0]:
                o.add("V")
            self.used.setdefault(cell, set()).update(o or {"H", "V"})
        self.port_used[(a, start_port[2])] = self.port_used.get((a, start_port[2]), 0) + 1
        self.port_used[(b, goal[2])] = self.port_used.get((b, goal[2]), 0) + 1
        pts = [start_port[0]] + [(cx * G, cy * G) for cx, cy in cells] + [goal[0]]
        return simplify(pts), start_port[2], goal[2]


def simplify(pts):
    out = [pts[0]]
    for p in pts[1:]:
        if len(out) >= 2 and (out[-2][0] == out[-1][0] == p[0] or out[-2][1] == out[-1][1] == p[1]):
            out[-1] = p
        elif p != out[-1]:
            out.append(p)
    return out


# ------------------------------------------------------------------------------------------------ SVG
class Svg:
    def __init__(self, W, H):
        self.W, self.H, self.parts = W, H, []

    def add(self, s):
        self.parts.append(s)

    def line(self, pts, w=1.2):
        d = " ".join(f"{x},{y}" for x, y in pts)
        self.add(f'<polyline points="{d}" fill="none" stroke="currentColor" stroke-width="{w}"/>')

    def text(self, x, y, s, size=11, anchor="start", bold=False):
        b = ' font-weight="bold"' if bold else ""
        self.add(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" text-anchor="{anchor}"{b} '
                 f'fill="currentColor">{html.escape(s)}</text>')

    def rect(self, x, y, w, h):
        self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="none" stroke="currentColor" '
                 f'stroke-width="1.2"/>')

    def svg(self, label):
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.W} {self.H}" width="{self.W}" '
                f'height="{self.H}" role="img" aria-label="{html.escape(label)}" font-family="{FONT}" '
                f'style="color:#000">' + "".join(self.parts) + "</svg>")


def render_png(svg_path, png_path, W, H, scale=2):
    page = (f'<html><body style="margin:0;background:#fff">'
            f'{svg_path.read_text(encoding="utf-8")}</body></html>')
    with tempfile.TemporaryDirectory() as tmp:
        h = Path(tmp) / "page.html"
        h.write_text(page, encoding="utf-8")
        subprocess.run([CHROME, "--headless=new", "--no-sandbox", "--disable-gpu", "--hide-scrollbars",
                        f"--force-device-scale-factor={scale}", f"--window-size={W},{H + 200}",
                        f"--screenshot={png_path}", h.as_uri()], check=True, capture_output=True)
    # the browser window is taller than the drawing (its chrome eats part of the height); crop to the SVG
    subprocess.run(["python3", "-c", "import sys; from PIL import Image; im = Image.open(sys.argv[1]); "
                    "im.crop((0, 0, int(sys.argv[2]), int(sys.argv[3]))).save(sys.argv[1])",
                    str(png_path), str(W * scale), str(H * scale)], check=True)


def marker(svg, p, d, kind):
    """Crow's-foot end marks at point p (box edge), d = outward direction from the box."""
    px, py = p
    dx, dy = d
    nx, ny = -dy, dx
    at = lambda t, s=0: (px + dx * t + nx * s, py + dy * t + ny * s)  # noqa: E731
    if kind == "many":
        for s in (-7, 0, 7):
            svg.line([at(0, s), at(12)])
        svg.line([at(16, -6), at(16, 6)])
    elif kind == "one":
        svg.line([at(9, -6), at(9, 6)])
        svg.line([at(14, -6), at(14, 6)])
    else:  # zero or one
        svg.line([at(9, -6), at(9, 6)])
        cx, cy = at(18)
        svg.add(f'<circle cx="{cx}" cy="{cy}" r="4" fill="#fff" stroke="currentColor" stroke-width="1.2"/>')


# ------------------------------------------------------------------------------------------------ drawio
def drawio_xml(cells):
    body = "".join(cells)
    return ('<mxfile host="srs-erd"><diagram name="Page-1" id="p1"><mxGraphModel grid="0" page="0" '
            'background="none"><root><mxCell id="0"/><mxCell id="1" parent="0"/>'
            f"{body}</root></mxGraphModel></diagram></mxfile>\n")


def dv(cid, x, y, w, h, value, style):
    v = html.escape(value, quote=True)
    return (f'<mxCell id="{cid}" value="{v}" style="strokeColor=default;fontColor=default;fillColor=none;'
            f'html=1;whiteSpace=wrap;{style}" vertex="1" parent="1"><mxGeometry x="{x}" y="{y}" width="{w}" '
            f'height="{h}" as="geometry"/></mxCell>')


def de(cid, pts, style, src=None, dst=None, box_s=None, box_d=None):
    inner = "".join(f'<mxPoint x="{x}" y="{y}"/>' for x, y in pts[1:-1])
    arr = f'<Array as="points">{inner}</Array>' if inner else ""
    attach = ""
    if src:
        (x, y, w, h) = box_s
        attach += f' source="{src}"'
        style += f"exitX={(pts[0][0] - x) / w:.4f};exitY={(pts[0][1] - y) / h:.4f};exitPerimeter=0;"
    if dst:
        (x, y, w, h) = box_d
        attach += f' target="{dst}"'
        style += f"entryX={(pts[-1][0] - x) / w:.4f};entryY={(pts[-1][1] - y) / h:.4f};entryPerimeter=0;"
    return (f'<mxCell id="{cid}" style="edgeStyle=none;rounded=0;html=1;strokeColor=default;{style}" edge="1" '
            f'parent="1"{attach}><mxGeometry relative="1" as="geometry">{arr}'
            f'<mxPoint x="{pts[0][0]}" y="{pts[0][1]}" as="sourcePoint"/>'
            f'<mxPoint x="{pts[-1][0]}" y="{pts[-1][1]}" as="targetPoint"/></mxGeometry></mxCell>')


# ------------------------------------------------------------------------------------------------ logical
ROW_H, HEAD_H = 17, 26


def logical():
    sizes = {}
    for n, cols in ENTITIES.items():
        longest = max(text_w(f"{c}: {t}", 11) for _, c, t in cols)
        w = snap(max(text_w(n, 12.5) + 30, 44 + longest + 12) + 5)
        h = snap(HEAD_H + ROW_H * len(cols) + 8 + 5)
        sizes[n] = (w, h)
    boxes, W, H = layout(sizes, col_gap=90, row_gap=80)
    svg = Svg(W, H)
    cells, ids = [], {}
    for i, (n, (x, y, w, h)) in enumerate(boxes.items()):
        svg.rect(x, y, w, h)
        svg.line([(x, y + HEAD_H), (x + w, y + HEAD_H)], w=1)
        svg.text(x + w / 2, y + 18, n, size=12.5, anchor="middle", bold=True)
        rows = []
        for k, (key, col, typ) in enumerate(ENTITIES[n]):
            ty = y + HEAD_H + 14 + k * ROW_H
            svg.text(x + 8, ty, key, size=10, bold=True)
            svg.text(x + 44, ty, f"{col}: {typ}", size=11)
            rows.append(f'<tr><td style="width:34px;font-weight:bold;font-size:10px">{key}</td>'
                        f'<td>{html.escape(col)}: {html.escape(typ)}</td></tr>')
        ids[n] = f"t{i}"
        value = (f'<div style="font-weight:bold;text-align:center;padding:4px;border-bottom:1px solid">{n}</div>'
                 f'<table style="font-size:11px;margin:2px 6px">{"".join(rows)}</table>')
        cells.append(dv(ids[n], x, y, w, h, value, "rounded=0;verticalAlign=top;align=left;spacing=0;"
                                                   "overflow=fill;"))
    router = Router(boxes, W, H)
    order = sorted(RELS, key=lambda r: manhattan(boxes[r[0]], boxes[r[1]]))
    for k, (child, parent, _, opt) in enumerate(order):
        pts, dc, dp = router.route(child, boxes[child], parent, boxes[parent])
        svg.line(pts)
        marker(svg, pts[0], dc, "many")
        marker(svg, pts[-1], dp, "zero" if opt else "one")
        cells.append(de(f"r{k}", pts, f"startArrow=ERmany;startFill=0;endArrow={'ERzeroToOne' if opt else 'ERmandOne'};"
                                      "endFill=0;", ids[child], ids[parent], boxes[child], boxes[parent]))
    save(svg, cells, "fig_1_4_6_logical_erd", W, H, "Logical ERD of SAWP: tables, typed columns and relationships")


def manhattan(a, b):
    return abs(a[0] + a[2] / 2 - b[0] - b[2] / 2) + abs(a[1] + a[3] / 2 - b[1] - b[3] / 2)


# ------------------------------------------------------------------------------------------------ conceptual
DW, DH = 96, 44


def conceptual():
    sizes = {n: (snap(max(150, text_w(n, 12.5) + 30)), 40) for n in ENTITIES}
    boxes, W, H = layout(sizes, col_gap=180, row_gap=240)
    svg = Svg(W, H)
    cells, ids = [], {}
    for i, (n, (x, y, w, h)) in enumerate(boxes.items()):
        svg.rect(x, y, w, h)
        svg.text(x + w / 2, y + 25, n, size=12.5, anchor="middle", bold=True)
        ids[n] = f"t{i}"
        cells.append(dv(ids[n], x, y, w, h, n, "rounded=0;fontStyle=1;"))
    router = Router(boxes, W, H, margin=30, stub=30, head=0)
    order = sorted(RELS, key=lambda r: manhattan(boxes[r[0]], boxes[r[1]]))
    for k, (child, parent, verb, _) in enumerate(order):
        pts, dc, dp = router.route(child, boxes[child], parent, boxes[parent])
        # diamond on a segment, as central as possible, clear of tables, other lines and diamonds;
        # the line stops at its corners
        own = {(x // G, y // G) for x, y in cells_of(pts)}
        place = None        # (conflicts, centre offset, segment, x, y): fewest conflicts, then most central
        for i in range(len(pts) - 1):
            (ax, ay), (bx, by) = pts[i], pts[i + 1]
            n = seglen(pts[i], pts[i + 1]) // G
            for k in range(n + 1):
                mx, my = snap(ax + (bx - ax) * k / n), snap(ay + (by - ay) * k / n)
                if seglen((mx, my), (ax, ay)) < DW / 2 + 18 or seglen((mx, my), (bx, by)) < DW / 2 + 18:
                    continue
                cand = (conflicts(router, mx, my, own), -n, abs(k - n / 2), i, mx, my)
                if place is None or cand < place:
                    place = cand
        if not place:
            raise SystemExit(f"no room for the diamond of {child} -> {parent}")
        if place[0]:
            print(f"warning: diamond of {child} -> {parent} touches {place[0]} cells of other lines")
        place = place[3:]
        i, mx, my = place
        (ax, ay), (bx, by) = pts[i], pts[i + 1]
        horiz = ay == by
        dw, dh = DW, DH
        if horiz:
            s1 = (mx - dw / 2 if bx > ax else mx + dw / 2, my)
            s2 = (mx + dw / 2 if bx > ax else mx - dw / 2, my)
        else:
            s1 = (mx, my - dh / 2 if by > ay else my + dh / 2)
            s2 = (mx, my + dh / 2 if by > ay else my - dh / 2)
        first, second = pts[:i + 1] + [s1], [s2] + pts[i + 1:]
        router.block(mx - dw / 2, my - dh / 2, dw, dh)
        svg.line(first)
        svg.line(second)
        svg.add(f'<polygon points="{mx},{my - dh / 2} {mx + dw / 2},{my} {mx},{my + dh / 2} {mx - dw / 2},{my}" '
                f'fill="none" stroke="currentColor" stroke-width="1.2"/>')
        svg.text(mx, my + 4, verb, size=10.5, anchor="middle")
        for p, d, lab in ((pts[0], dc, "N"), (pts[-1], dp, "1")):
            nx, ny = -d[1], d[0]
            svg.text(p[0] + d[0] * 13 + nx * 9, p[1] + d[1] * 13 + ny * 9 + 4, lab, size=10.5, anchor="middle")
        did = f"d{k}"
        cells.append(dv(did, mx - dw / 2, my - dh / 2, dw, dh, verb, "rhombus;fontSize=10;"))
        cells.append(de(f"r{k}a", first, "endArrow=none;startArrow=none;", ids[child], None, boxes[child]))
        cells.append(de(f"r{k}b", second, "endArrow=none;startArrow=none;", None, ids[parent], None, boxes[parent]))
        for p, d, lab in ((pts[0], dc, "N"), (pts[-1], dp, "1")):
            nx, ny = -d[1], d[0]
            cx, cy = p[0] + d[0] * 13 + nx * 9, p[1] + d[1] * 13 + ny * 9
            cells.append(dv(f"l{k}{lab}", cx - 8, cy - 8, 16, 16, lab, "text;strokeColor=none;fontSize=10;"))
    save(svg, cells, "fig_1_4_5_conceptual_erd", W, H, "Conceptual ERD of SAWP: entities and relationships")


def seglen(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def cells_of(pts):
    out = []
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        n = max(seglen((ax, ay), (bx, by)) // G, 1)
        out += [(ax + (bx - ax) * k / n, ay + (by - ay) * k / n) for k in range(n + 1)]
    return out


def conflicts(router, mx, my, own):
    """Number of grid cells of tables, diamonds or other lines a diamond centred at (mx, my) would touch."""
    bad = 0
    for gx in range(int(mx - DW / 2 - 6) // G, int(mx + DW / 2 + 6) // G + 1):
        for gy in range(int(my - DH / 2 - 6) // G, int(my + DH / 2 + 6) // G + 1):
            if (gx, gy) in own:
                continue
            if (gx, gy) in router.hard:
                bad += 100
            elif (gx, gy) in router.used:
                bad += 1
    return bad


def save(svg, cells, stem, W, H, label):
    FIG.mkdir(exist_ok=True)
    sp = FIG / f"{stem}.svg"
    sp.write_text(svg.svg(label), encoding="utf-8")
    (FIG / f"{stem}.drawio").write_text(drawio_xml(cells), encoding="utf-8")
    png = FIG / f"{stem}.png"
    if png.exists():
        png.chmod(0o644)
    render_png(sp, png, W, H)
    print(png)


if __name__ == "__main__":
    logical()
    conceptual()
