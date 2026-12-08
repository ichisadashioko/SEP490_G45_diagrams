"""Figure 1.4.5 Entity Relationship Diagram (conceptual, Chen notation) as a hand-laid SVG, in the G81 sample's style.

Content (entities, relationships, names, 1 / N) comes from the same model as the generated ERDs
(fig_1_4_5_1_4_6_erd.load_model: the app schema plus erd_overlay); only the placement is chosen by hand here (POS,
ROUTES), so a new table or relationship stops the build until it is placed.

Style of the G81 sample (SEP490_G81_Report3_SRS.docx, Figure 1.4.5), confirmed by the user on 30/11/2026:
entities are yellow boxes (#ffff33, black border, bold name), relationships are peach diamonds (#ffe6cc, orange
border #d79b00) on straight lines, also diagonal, with 1 / N at the entity ends. Hub entities sit in the middle.

The build checks the drawing: a line through an entity or another relationship's diamond, diamonds that overlap or
touch an entity, and a 1 / N label with no clear spot (labels are placed where they touch no entity, diamond, line
or other label) are reported.

Output: ../figures/fig_1_4_5_conceptual_erd_g81.svg (build.py renders the PNG with rsvg-convert)
Usage:  python3 fig_1_4_5_conceptual_erd_svg.py
"""
import html
import math
import sys
from pathlib import Path

import fig_1_4_5_1_4_6_erd as erd

OUT = Path(__file__).resolve().parents[1] / "figures" / "fig_1_4_5_conceptual_erd_g81.svg"

ENTITY_FILL, DIAMOND_FILL, DIAMOND_STROKE = "#ffff33", "#ffe6cc", "#d79b00"
CX, CY = 300, 132              # grid step (px)
M = 50                         # margin
EH = 40                        # entity box height
DW, DH = 92, 40                # diamond

# Placement by hand: (column, row) on the grid; fractions allowed.
POS = {
    # accounts and access (left); User and AdministrativeRequest share row 2.4, kept clear for "submits"
    # configuration lists without relationships (top left, clear of every line)
    "NotificationTemplate": (1.05, -0.6), "ReferenceItem": (2.25, -0.6),
    "Permission": (0, -0.6), "RolePermission": (0, 0.4), "Role": (1, 0.4), "UserRole": (2, 1.2),
    "VerificationToken": (1, 1.4), "Announcement": (0, 1.6), "AuditLog": (1, 2.4), "User": (2, 2.4),
    "Notification": (1, 3.3), "Guardian": (2, 3.7), "AccountRequest": (1, 4.6), "AccountRequestItem": (1, 5.8),
    # class feed (top)
    "PostComment": (3.6, -0.6), "PostReaction": (4.6, -0.8), "PostAttachment": (5.6, -0.6), "ClassPost": (4.75, 0.5),
    # school year and classes (centre)
    "StaffProfile": (3, 1.7), "ClassSchedule": (4, 1.7), "SchoolYear": (5.4, 1.7), "SchoolCalendarDay": (6.3, 0.8),
    "HomeroomAssignment": (3, 3.1), "Class": (4, 3.1), "ClassTransferDetail": (5.4, 3.1),
    "StudentEvaluation": (3, 4.4), "ClassAssignment": (4, 4.4),
    # students, attendance, lunch (bottom)
    "StudentGuardian": (3, 5.8), "Student": (4, 5.8), "LunchRegistration": (4, 7.0), "LunchServiceDay": (5.3, 7.0),
    "BoardingIncident": (5.3, 5.8), "AttendanceRecord": (5.8, 4.7), "AbsenceContactNote": (7.1, 5.4),
    # requests (right)
    "LeaveRequest": (6.8, 3.6), "AdministrativeRequest": (7.2, 2.4), "RequestAttachment": (7.2, 1.2),
    "IssuedDocument": (8.4, 0.5), "DocumentRequestDetail": (8.4, 1.7), "RequestStatusHistory": (8.4, 3.1),
}

# Relationships drawn as a polyline through these grid points instead of one straight line: (table, FK column).
ROUTES = {
    # "dates": round the left of the class block and over it, clear of the class lines
    ("StudentEvaluation", "SchoolYearId"): [(2.62, 4.4), (2.62, 1.35), (5.4, 1.35)],
}
# Diamond position along the line (0..1, from the child entity), where the middle is taken.
DIAMOND_AT = {
    ("AdministrativeRequest", "RequesterUserId"): 0.17,      # "submits": next to AdministrativeRequest, in a free spot
    ("ClassSchedule", "ClassId"): 0.3,                       # diamonds between row 1.7 and row 3.1 stay above row 2.4
    ("Class", "SchoolYearId"): 0.72,
    ("HomeroomAssignment", "StaffProfileId"): 0.72,
    ("Class", "HomeroomTeacherId"): 0.72,
    ("ClassPost", "ClassId"): 0.2,                           # above ClassSchedule / SchoolYear
    ("AttendanceRecord", "StudentId"): 0.3,                  # clear of the "logs" line
    ("StaffProfile", "UserId"): 0.75,                        # "is" and "acknowledges": out of the channel
    ("StudentEvaluation", "AcknowledgedByGuardianId"): 0.7,  # of the "dates" line left of the class block
}


def grid(p):
    return (M + 90 + p[0] * CX, M + 20 + p[1] * CY)


def box(name):
    x, y = grid(POS[name])
    w = max(150, erd.text_w(name, 12.5) + 34)
    return (x - w / 2, y - EH / 2, w, EH)


def clip_box(b, tx, ty):
    x, y, w, h = b
    cx, cy = x + w / 2, y + h / 2
    dx, dy = tx - cx, ty - cy
    t = min((w / 2) / abs(dx) if dx else 1e9, (h / 2) / abs(dy) if dy else 1e9)
    return cx + dx * t, cy + dy * t


def clip_diamond(cx, cy, tx, ty):
    dx, dy = tx - cx, ty - cy
    t = 1 / (abs(dx) / (DW / 2) + abs(dy) / (DH / 2))
    return cx + dx * t, cy + dy * t


def seg_hits_box(p, q, b, pad=8):
    return erd._seg_box(p, q, b, pad)


def seg_hits_diamond(p, q, c):
    # sample the segment: a point inside the diamond (|dx|/a + |dy|/b <= 1) means the line runs through it
    n = max(2, int(math.dist(p, q) / 4))
    for i in range(n + 1):
        x, y = p[0] + (q[0] - p[0]) * i / n, p[1] + (q[1] - p[1]) * i / n
        if abs(x - c[0]) / (DW / 2 + 4) + abs(y - c[1]) / (DH / 2 + 4) < 1:
            return True
    return False


def layout(tables, rels):
    missing = sorted(set(tables) - set(POS))
    if missing:
        raise SystemExit("entities without a position (add them to POS): " + ", ".join(missing))
    boxes = {n: box(n) for n in tables}
    drawn = [r for r in rels if r.drawn]
    pairs = {}
    for r in drawn:
        if r.child != r.parent:
            pairs.setdefault(frozenset((r.child, r.parent)), []).append(r)
    items = []
    for r in drawn:
        bc, bp = boxes[r.child], boxes[r.parent]
        if r.child == r.parent:                                    # self relationship: diamond at the lower left
            x, y, w, h = bc
            c = (x - 30, y + h + 52)
            a = (x + w * 0.22, y + h)
            b = (x, y + h * 0.5)
            items.append(dict(r=r, c=c, a=[a], b=[b], ea=a, eb=b))
            continue
        group = pairs[frozenset((r.child, r.parent))]
        k = group.index(r)
        side = k - (len(group) - 1) / 2                         # parallel relationships: one above the other
        if (r.child, r.column) in ROUTES:
            mids = [grid(p) for p in ROUTES[(r.child, r.column)]]
        else:
            mids = []
        cc = (bc[0] + bc[2] / 2, bc[1] + bc[3] / 2)
        cp = (bp[0] + bp[2] / 2, bp[1] + bp[3] / 2)
        if side:
            dx, dy = cp[0] - cc[0], cp[1] - cc[1]
            n = math.hypot(dx, dy) or 1
            nx, ny = -dy / n, dx / n                            # unit normal
            ea = clip_box(bc, cp[0] + nx * side * 24, cp[1] + ny * side * 24)
            eb = clip_box(bp, cc[0] + nx * side * 24, cc[1] + ny * side * 24)
            mid = ((cc[0] + cp[0]) / 2 + nx * side * 50, (cc[1] + cp[1]) / 2 + ny * side * 50)
            items.append(dict(r=r, c=mid, a=[ea], b=[eb], ea=ea, eb=eb))
            continue
        first = mids[0] if mids else cp
        last = mids[-1] if mids else cc
        ea = clip_box(bc, *first)
        eb = clip_box(bp, *last)
        pts = [ea] + mids + [eb]
        # the diamond on the longest segment, at DIAMOND_AT or the middle
        segs = list(zip(pts, pts[1:]))
        i = max(range(len(segs)), key=lambda j: math.dist(*segs[j]))
        t = DIAMOND_AT.get((r.child, r.column), 0.5)
        (p, q) = segs[i]
        c = (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)
        items.append(dict(r=r, c=c, a=pts[:i + 1], b=pts[i + 1:], ea=ea, eb=eb))
    return boxes, items


def check(boxes, items):
    problems = []
    for it in items:
        r = it["r"]
        name = f"{r.child}.{r.column} ({r.verb})"
        line = [*it["a"], clip_diamond(*it["c"], *it["a"][-1]), None, clip_diamond(*it["c"], *it["b"][0]), *it["b"]]
        segs = [(p, q) for p, q in zip(line, line[1:]) if p is not None and q is not None]
        for n, b in boxes.items():
            if n in (r.child, r.parent):
                continue
            if any(seg_hits_box(p, q, b) for p, q in segs):
                problems.append(f"line of {name} crosses entity {n}")
            dx, dy = it["c"]
            if seg_hits_box((dx - DW / 2, dy), (dx + DW / 2, dy), b, pad=6) or \
                    seg_hits_box((dx, dy - DH / 2), (dx, dy + DH / 2), b, pad=6):
                problems.append(f"diamond of {name} touches entity {n}")
        for other in items:
            if other is it:
                continue
            if any(seg_hits_diamond(p, q, other["c"]) for p, q in segs):
                o = other["r"]
                problems.append(f"line of {name} runs through the diamond of {o.child}.{o.column} ({o.verb})")
    for i, a in enumerate(items):
        for b in items[i + 1:]:
            if abs(a["c"][0] - b["c"][0]) < DW + 6 and abs(a["c"][1] - b["c"][1]) < DH + 6:
                problems.append(f"diamonds overlap: {a['r'].verb} ({a['r'].child}) / {b['r'].verb} ({b['r'].child})")
    return problems


LW, LH = 9, 12                 # size of a 1 / N label (px)


def all_segments(items):
    segs = []
    for it in items:
        a = it["a"] + [clip_diamond(*it["c"], *it["a"][-1])]
        b = [clip_diamond(*it["c"], *it["b"][0])] + it["b"]
        segs += list(zip(a, a[1:])) + list(zip(b, b[1:]))
    return segs


def place_labels(boxes, items):
    """1 / N labels: for each line end, the first clear spot near the entity. Candidates go further along the line
    and further to the side, on both sides; a spot is clear when the label touches no entity, diamond, line or label.
    Returns ([(x, y, text)], [problems])."""
    segs = all_segments(items)
    diamonds = [it["c"] for it in items]
    placed, out, problems = [], [], []

    def clear(x, y):
        rect = (x - LW / 2, y - LH / 2, LW, LH)
        if any(erd._seg_box((rect[0], rect[1]), (rect[0] + LW, rect[1] + LH), b, pad=3) or
               erd._seg_box((rect[0] + LW, rect[1]), (rect[0], rect[1] + LH), b, pad=3) for b in boxes.values()):
            return False
        if any(abs(x - cx) / (DW / 2 + LW / 2 + 3) + abs(y - cy) / (DH / 2 + LH / 2 + 3) < 1 for cx, cy in diamonds):
            return False
        if any(erd._seg_box(p, q, rect, pad=3) for p, q in segs):
            return False
        return not any(abs(x - px) < LW + 4 and abs(y - py) < LH + 2 for px, py in placed)

    for it in items:
        r = it["r"]
        for (p, nxt), lab in (((it["ea"], (it["a"] + [it["c"]])[1]), "1" if r.one_to_one else "N"),
                              ((it["eb"], ([it["c"]] + it["b"])[-2]), "1")):
            dx, dy = nxt[0] - p[0], nxt[1] - p[1]
            n = math.hypot(dx, dy) or 1
            ux, uy = dx / n, dy / n
            spot = None
            for along in (12, 16, 20, 26, 32, 40):
                for side in (9, -9, 12, -12, 15, -15):
                    x, y = p[0] + ux * along - uy * side, p[1] + uy * along + ux * side
                    if clear(x, y):
                        spot = (x, y)
                        break
                if spot:
                    break
            if spot is None:
                problems.append(f"no clear spot for the {lab} of {r.child}.{r.column} ({r.verb})")
                spot = (p[0] + ux * 14 - uy * 9, p[1] + uy * 14 + ux * 9)
            placed.append(spot)
            out.append((*spot, lab))
    return out, problems


def svg(boxes, items, label_spots):
    xs = [v for x, _, w, _ in boxes.values() for v in (x, x + w)] + [it["c"][0] + d for it in items for d in (-DW, DW)]
    ys = [v for _, y, _, h in boxes.values() for v in (y, y + h)] + [it["c"][1] + d for it in items for d in (-DH, DH)]
    X0, Y0 = min(xs) - M / 2, min(ys) - M / 2                   # the drawing area fits the content
    W, H = max(xs) + M / 2 - X0, max(ys) + M / 2 - Y0
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{X0:.0f} {Y0:.0f} {W:.0f} {H:.0f}" width="{W:.0f}" '
           f'height="{H:.0f}" '
           'role="img" aria-label="Conceptual ERD of SAWP: entities, relationships and their cardinalities" '
           'font-family="Helvetica, Arial, sans-serif">']
    lines, shapes, labels = [], [], []

    def pl(pts):
        lines.append('<polyline points="' + " ".join(f"{x:.1f},{y:.1f}" for x, y in pts) +
                     '" fill="none" stroke="#000" stroke-width="1.1"/>')

    for it in items:
        r, (cx, cy) = it["r"], it["c"]
        pl(it["a"] + [clip_diamond(cx, cy, *it["a"][-1])])
        pl([clip_diamond(cx, cy, *it["b"][0])] + it["b"])
        shapes.append(f'<polygon points="{cx:.1f},{cy - DH / 2:.1f} {cx + DW / 2:.1f},{cy:.1f} {cx:.1f},{cy + DH / 2:.1f} '
                      f'{cx - DW / 2:.1f},{cy:.1f}" fill="{DIAMOND_FILL}" stroke="{DIAMOND_STROKE}" stroke-width="1.2"/>')
        shapes.append(f'<text x="{cx:.1f}" y="{cy + 4:.1f}" font-size="11" text-anchor="middle" fill="#000">'
                      f'{html.escape(r.verb)}</text>')
    for n, (x, y, w, h) in boxes.items():
        shapes.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{ENTITY_FILL}" '
                      f'stroke="#000" stroke-width="1.2"/>')
        shapes.append(f'<text x="{x + w / 2:.1f}" y="{y + h / 2 + 4.5:.1f}" font-size="12.5" font-weight="bold" '
                      f'text-anchor="middle" fill="#000">{html.escape(n)}</text>')
    for lx, ly, lab in label_spots:
        labels.append(f'<text x="{lx:.1f}" y="{ly + 4:.1f}" font-size="11" text-anchor="middle" fill="#000">'
                      f'{lab}</text>')
    out += lines + shapes + labels + ["</svg>"]
    return "\n".join(out) + "\n"


def main():
    tables, rels, _ = erd.load_model()
    boxes, items = layout(tables, rels)
    label_spots, label_problems = place_labels(boxes, items)
    problems = check(boxes, items) + label_problems
    for p in problems:
        print("check:", p)
    OUT.write_text(svg(boxes, items, label_spots), encoding="utf-8")
    print(OUT, f"({len(problems)} layout problems)")
    if "--strict" in sys.argv and problems:
        sys.exit(1)


if __name__ == "__main__":
    main()
