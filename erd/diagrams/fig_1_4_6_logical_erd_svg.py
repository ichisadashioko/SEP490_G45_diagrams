"""Figure 1.4.6 Logical ERD as an SVG, in the G81 sample's format.

Content comes from the same model as the other ERD scripts (fig_1_4_5_1_4_6_erd.load_model: the app schema plus
erd_overlay); placement (feature-group blocks) and line routing (orthogonal A*, never through a table) are those of
fig_1_4_5_1_4_6_erd.py. Only the drawing follows the G81 sample (SEP490_G81_Report3_SRS.docx, Figure
1.4.6), confirmed by the user on 30/11/2026:
- a table is a rounded box with a white body and a coloured header band holding its name; the header colour marks
  the feature group (draw.io's pastel presets, as in the sample);
- every column is one row "name: TYPE", the key columns prefixed "PK" / "FK" and set in bold;
- relationships are thin orthogonal lines with crow's-foot ends: || exactly one, o| zero or one, o< zero or many;
  where two lines cross, the horizontal one jumps over the vertical one (viewability, user 30/11/2026).

Output: ../figures/fig_1_4_6_logical_erd_g81.svg (build.py renders the PNG with rsvg-convert)
Usage:  python3 fig_1_4_6_logical_erd_svg.py
"""
import html
import math
from pathlib import Path

import erd_overlay as ov
import fig_1_4_5_1_4_6_erd as erd

OUT = Path(__file__).resolve().parents[1] / "figures" / "fig_1_4_6_logical_erd_g81.svg"

# header fill / border per feature group (draw.io presets, as in the G81 sample; the seventh is draw.io's grey)
GROUP_COLOURS = {
    "Accounts and access": ("#e1d5e7", "#9673a6"),
    "Students and guardians": ("#fff2cc", "#d6b656"),
    "School years and classes": ("#dae8fc", "#6c8ebf"),
    "Attendance": ("#d5e8d4", "#82b366"),
    "Lunch and boarding": ("#ffe6cc", "#d79b00"),
    "Requests": ("#fad9d5", "#ae4132"),
    "Communication": ("#f5f5f5", "#666666"),
}
HEAD_H, ROW_H, PAD = 26, 19, 7
GAPS = dict(col_gap=60, row_gap=60, block_gap=140, packed=True)    # blocks stacked per column, room for lines
FS_ROW, FS_HEAD = 12, 13

# Hand placement on top of the automatic one (user, 30/11/2026): (x, y) of a table's top-left corner in px. Check
# the figure after a schema change: a pinned table keeps its place even when its neighbours move.
PIN = {
    # Empty since 09/12/2026: after the removals of OVR-27..OVR-31 and OVR-38 the automatic layout keeps the request
    # tables together on its own, and the pins of 30/11 put them on top of other tables.
}
# Tables placed only by hand, outside the automatic layout: (x, y) of the top-left corner in px. A table added to the
# schema late goes here, so the automatic layout of the others (and the PIN places above) stays as it was.
HAND_PLACED = {
    # Empty since 09/12/2026: AttendanceReattendanceRequest (OVR-32) is placed by the automatic layout with its group.
}
# Where a line meets a table, fixed by hand: (table, FK column) -> {"start": (side, frac)} at the table with the
# foreign key and/or {"goal": (side, frac)} at the referenced table (side N / S / E / W, frac 0..1 along it).
ANCHOR = {
    # Empty since 09/12/2026: the router now has a port at every grid point of a side, and the fixed start of
    # ClassPost.ClassId (S, 0.8, set on 30/11) sent that line round ClassPost with four turns.
}
# Relationships that must be one straight line (table, FK column); the build reports any that is not.
STRAIGHT = [("ClassTransferDetail", "AdministrativeRequestId"),
            ("DocumentRequestDetail", "AdministrativeRequestId")]
FONT = "Helvetica, Arial, sans-serif"


def row_text(key, text):
    """'Email: nvarchar(256)' -> ('PK ' / 'FK ' / '', 'Email: NVARCHAR(256)'); the '→ User' mark is kept."""
    name, _, rest = text.partition(": ")
    typ, arrow, target = rest.partition(" → ")
    body = f"{name}: {typ.upper()}" + (f" → {target}" if arrow else "")
    prefix = {"PK": "PK ", "FK": "FK ", "PK, FK": "PK, FK "}.get(key, "")
    return prefix, body


def sizes_of(tables):
    sizes = {}
    for n, t in tables.items():
        longest = max(erd.text_w("".join(row_text(k, x)), FS_ROW) for k, x in t.rows)
        w = erd.snap(max(erd.text_w(n, FS_HEAD) + 40, longest + 2 * PAD + 10))
        sizes[n] = (w, HEAD_H + ROW_H * len(t.rows) + 8)
    return sizes


def crow(p, d, kind):
    """Crow's-foot end at point p on a table edge, d = unit direction pointing away from the table."""
    px, py = p
    dx, dy = d
    nx, ny = -dy, dx
    at = lambda t, s=0: (px + dx * t + nx * s, py + dy * t + ny * s)  # noqa: E731
    out = []

    def ln(a, b):
        out.append(f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="#000" '
                   'stroke-width="1.1"/>')

    def ring(t):
        cx, cy = at(t)
        out.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="4.2" fill="#fff" stroke="#000" stroke-width="1.1"/>')

    if kind == "many":                     # o<  : zero or many
        for s in (-7, 0, 7):
            ln(at(0, s), at(13))
        ring(17.5)
    elif kind == "one":                    # ||  : exactly one
        ln(at(7, -7), at(7, 7))
        ln(at(11.5, -7), at(11.5, 7))
    else:                                  # o|  : zero or one
        ln(at(7, -7), at(7, 7))
        ring(14)
    return out


def _segments(pts):
    return list(zip(pts, pts[1:]))


def _crossings(pa, pb):
    """Crossings of two orthogonal polylines (a horizontal segment strictly across a vertical one)."""
    n = 0
    for (a, b) in _segments(pa):
        for (c, d) in _segments(pb):
            for (h1, h2), (v1, v2) in (((a, b), (c, d)), ((c, d), (a, b))):
                if h1[1] == h2[1] and v1[0] == v2[0] and h1[0] != h2[0] and v1[1] != v2[1]:
                    if min(h1[0], h2[0]) < v1[0] < max(h1[0], h2[0]) and min(v1[1], v2[1]) < h1[1] < max(v1[1], v2[1]):
                        n += 1
    return n


def _score(i, routes):
    """Cost of route i among the others: bends, and crossings weighted more."""
    pts = routes[i][1]
    return (len(pts) - 2) + 3 * sum(_crossings(pts, o[1]) for j, o in enumerate(routes) if j != i)


JUMP = 5                                                            # radius of a line jump (px)


def jump_path(pts, others):
    """SVG path of an orthogonal polyline; where one of its horizontal segments crosses a vertical segment of another
    line it hops over it with a small arc, so a crossing never looks like a junction."""
    vert = [(a, b) for o in others for a, b in _segments(o) if a[0] == b[0] and a[1] != b[1]]
    d = [f"M{pts[0][0]},{pts[0][1]}"]
    for a, b in _segments(pts):
        if a[1] == b[1] and a[0] != b[0]:
            sgn = 1 if b[0] > a[0] else -1
            xs = sorted({v[0][0] for v in vert
                         if min(a[0], b[0]) + JUMP < v[0][0] < max(a[0], b[0]) - JUMP
                         and min(v[0][1], v[1][1]) < a[1] < max(v[0][1], v[1][1])}, key=lambda x: sgn * x)
            for x in xs:
                d.append(f"L{x - sgn * JUMP},{a[1]} A{JUMP},{JUMP} 0 0 {1 if sgn > 0 else 0} {x + sgn * JUMP},{a[1]}")
        d.append(f"L{b[0]},{b[1]}")
    return " ".join(d)


def _totals(routes):
    bends = sum(len(r[1]) - 2 for r in routes)
    cross = sum(_crossings(routes[i][1], routes[j][1]) for i in range(len(routes)) for j in range(i + 1, len(routes)))
    return bends, cross


def _anchor(r):
    a = ANCHOR.get((r.child, r.column), {})
    return {k + "_at": v for k, v in a.items()}


def one_per_pair(rels):
    """One line per pair of tables: several foreign keys between the same two tables (e.g. FromClassId and ToClassId
    of ClassTransferDetail) are drawn as one relationship. Its parent end is "exactly one" when any key is required,
    its child end "many" unless every key is one-to-one."""
    import dataclasses
    groups = {}
    for r in rels:
        groups.setdefault((r.child, r.parent), []).append(r)
    out = []
    for group in groups.values():
        r = group[0]
        if len(group) > 1:
            r = dataclasses.replace(r, required=any(x.required for x in group),
                                    one_to_one=all(x.one_to_one for x in group))
        out.append(r)
    return out


def route(rels, boxes, router, passes=3):
    """Route every relationship (shortest first), then rip up and reroute each line around all the others, keeping
    the new route only when it has fewer bends and crossings. Repeats until nothing improves."""
    routes = []
    for r in sorted(rels, key=lambda r: erd.manhattan(boxes[r.child], boxes[r.parent])):
        if r.child == r.parent:
            pts, dc, dp = router.self_loop(boxes[r.child])
            routes.append([r, pts, dc, dp, None])
        else:
            pts, dc, dp = router.route(r.child, boxes[r.child], r.parent, boxes[r.parent], **_anchor(r))
            routes.append([r, pts, dc, dp, router.last])
    first = _totals(routes)
    for _ in range(passes):
        improved = False
        for i in sorted(range(len(routes)), key=lambda i: -_score(i, routes)):
            r, pts, dc, dp, rec = routes[i]
            if rec is None:
                continue
            before = _score(i, routes)
            router.release(rec)
            npts, ndc, ndp = router.route(r.child, boxes[r.child], r.parent, boxes[r.parent], **_anchor(r))
            routes[i] = [r, npts, ndc, ndp, router.last]
            if _score(i, routes) < before:
                improved = True
            else:                                       # keep the old route
                router.release(router.last)
                router.take(rec)
                routes[i] = [r, pts, dc, dp, rec]
        if not improved:
            break
    print(f"bends / crossings: {first[0]} / {first[1]} -> {_totals(routes)[0]} / {_totals(routes)[1]}")
    return [(r, pts, dc, dp) for r, pts, dc, dp, _ in routes]


def optimise(arr, sizes, rels):
    """Placement with few crossings and few turns: tries the cheapest block arrangements and, for each, swaps the
    tables inside every row (hill climbing). Score: crossings of the straight lines between table centres, plus one
    for every relationship whose tables are neither side by side nor one above the other (its line must turn).
    Fast (no routing); the routing then runs once on the best placement."""
    import copy
    edges = [(r.child, r.parent) for r in rels if r.child != r.parent]

    def score(a):
        boxes, _, _ = erd.place(a, sizes, reorder=False, **GAPS)
        c = {n: (x + w / 2, y + h / 2) for n, (x, y, w, h) in boxes.items()}
        segs = [(c[u], c[v]) for u, v in edges]
        cross = sum(1 for i in range(len(segs)) for j in range(i + 1, len(segs))
                    if erd._cross(*segs[i], *segs[j]))
        turns = 0
        for u, v in edges:
            (x1, y1, w1, h1), (x2, y2, w2, h2) = boxes[u], boxes[v]
            if min(x1 + w1, x2 + w2) - max(x1, x2) < 20 and min(y1 + h1, y2 + h2) - max(y1, y2) < 40:
                turns += 1
        return cross * 3 + turns

    erd.place(arr, sizes, **GAPS)        # barycentre order as the start
    best_arr, best = None, None
    for cell_of in arr["candidates"]:
        a = copy.deepcopy(arr)
        a["cell_of"] = cell_of
        cur = score(a)
        improved = True
        while improved:
            improved = False
            for rows in a["blocks"]:
                for row in rows:
                    for i in range(len(row)):
                        for j in range(i + 1, len(row)):
                            row[i], row[j] = row[j], row[i]
                            s = score(a)
                            if s < cur:
                                cur, improved = s, True
                            else:
                                row[i], row[j] = row[j], row[i]
        if best is None or cur < best:
            best, best_arr = cur, a
    return best_arr


def main():
    tables, rels, notes = erd.load_model()
    rels = one_per_pair([r for r in rels if r.logical and r.drawn])   # FKs to User without a name stay "→ User"
    # The automatic layout leaves out the tables placed by hand (HAND_PLACED), so adding one moves no other table
    auto_tables = {}
    for name, table in tables.items():
        if name not in HAND_PLACED:
            auto_tables[name] = table
    auto_rels = []
    for r in rels:
        if r.child not in HAND_PLACED and r.parent not in HAND_PLACED:
            auto_rels.append(r)
    sizes = sizes_of(tables)
    auto_sizes = {}
    for name in auto_tables:
        auto_sizes[name] = sizes[name]
    arr = erd.arrange(auto_tables, auto_rels)
    arr = optimise(arr, auto_sizes, auto_rels)
    boxes, W, H = erd.place(arr, auto_sizes, reorder=False, **GAPS)
    for n, (x, y) in PIN.items():                                       # hand placement
        boxes[n] = (x, y, *boxes[n][2:])
    for name, (x, y) in HAND_PLACED.items():
        width, height = sizes[name]
        boxes[name] = (x, y, width, height)
    W = erd.snap(max(x + w for x, _, w, _ in boxes.values()) + 40)
    H = erd.snap(max(y + h for _, y, _, h in boxes.values()) + 40)
    overlap = [(a, b) for a in boxes for b in boxes if a < b and
               min(boxes[a][0] + boxes[a][2], boxes[b][0] + boxes[b][2]) - max(boxes[a][0], boxes[b][0]) > -40 and
               min(boxes[a][1] + boxes[a][3], boxes[b][1] + boxes[b][3]) - max(boxes[a][1], boxes[b][1]) > -40]
    for a, b in overlap:
        print(f"check: {a} and {b} overlap or are closer than 40 px")
    router = erd.Router(boxes, W, H, head=HEAD_H, bend=30, cross=40)    # few turns, few crossings
    routes = route(rels, boxes, router)
    for r, pts, _, _ in routes:
        if (r.child, r.column) in STRAIGHT and len(pts) != 2:
            print(f"check: {r.child}.{r.column} is not a straight line ({len(pts) - 2} bends)")
    group_of = {n: g for g, members in ov.GROUPS for n in members}

    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" '
           'aria-label="Logical ERD of SAWP: tables with typed columns, keys and crow\'s-foot relationships" '
           f'font-family="{FONT}">']
    for k, (r, pts, dc, dp) in enumerate(routes):                   # lines under the tables, with jumps
        out.append(f'<path d="{jump_path(pts, [o[1] for j, o in enumerate(routes) if j != k])}" fill="none" '
                   'stroke="#000" stroke-width="1.1"/>')
        out += crow(pts[0], dc, "zero_one" if r.one_to_one else "many")
        out += crow(pts[-1], dp, "one" if r.required else "zero_one")
    for n, (x, y, w, h) in boxes.items():
        fill, stroke = GROUP_COLOURS[group_of[n]]
        r6 = 7
        # body (white) and header band (group colour) inside one rounded outline
        out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r6}" fill="#fff" stroke="{stroke}" '
                   'stroke-width="1.2"/>')
        out.append(f'<path d="M{x},{y + HEAD_H} V{y + r6} Q{x},{y} {x + r6},{y} H{x + w - r6} Q{x + w},{y} '
                   f'{x + w},{y + r6} V{y + HEAD_H} Z" fill="{fill}" stroke="{stroke}" stroke-width="1.2"/>')
        out.append(f'<text x="{x + w / 2}" y="{y + 17.5}" font-size="{FS_HEAD}" text-anchor="middle" fill="#000">'
                   f'{html.escape(n)}</text>')
        for k, (key, text) in enumerate(tables[n].rows):
            prefix, body = row_text(key, text)
            ty = y + HEAD_H + 14 + k * ROW_H
            weight = ' font-weight="bold"' if prefix else ""
            out.append(f'<text x="{x + PAD}" y="{ty}" font-size="{FS_ROW}"{weight} fill="#000">'
                       f'{html.escape(prefix + body)}</text>')
    out.append("</svg>")
    OUT.write_text("\n".join(out) + "\n", encoding="utf-8")
    print(OUT, f"{len(tables)} tables, {len(routes)} relationships")
    for line in notes:
        print("note:", line)


if __name__ == "__main__":
    main()
