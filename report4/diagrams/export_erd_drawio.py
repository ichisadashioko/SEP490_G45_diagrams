"""Export Figure 2.1 (physical ERD) as an editable draw.io file: <out>/fig_2_1_erd.drawio.

Styled like the sample Report 4 ERD: rounded tables with a coloured header and one line per column
("PK Id: int", "FK UserId: int", "Name: nvarchar(50)"), connectors attached to the table borders (not to a
particular column) with crow's-foot markers. Tables that reference each other sit next to each other so most
connectors are short and straight; longer ones run in the gaps between rows/columns. Keys, types and
cardinalities come from data/schema.json; the colours from LAYOUT in fig_2_1_erd.py. Foreign keys that only
record which user did something (marked FK†) have no connector, as in the Pillow figure.
"""
from xml.sax.saxutils import quoteattr
from common import out, load_schema
from fig_2_1_erd import LAYOUT, ACTOR_FKS, flags

COLORS = {  # fill, stroke (draw.io standard palette)
    'blue': ('#dae8fc', '#6c8ebf'), 'green': ('#d5e8d4', '#82b366'), 'yellow': ('#fff2cc', '#d6b656'),
    'red': ('#f8cecc', '#b85450'), 'orange': ('#ffe6cc', '#d79b00'), 'purple': ('#e1d5e7', '#9673a6'),
    'gray': ('#f5f5f5', '#666666'),
}
W, HEAD, ROW = 280, 28, 18
GAP_X, GAP_Y = 90, 90        # free space between columns / rows for connectors
X0, Y0 = 20, 40

# table -> (column, row) on the grid
GRID = {
    'Notifications': (2, 0), 'AuditLogs': (2, 0), 'SchoolCalendarDays': (5, 0),
    'Roles': (0, 1), 'UserRoles': (1, 1), 'Users': (2, 1), 'StaffProfiles': (3, 1),
    'ClassSchedules': (4, 1), 'SchoolYears': (5, 1),
    'Guardians': (2, 2), 'Classes': (3, 2), 'ClassTransferDetails': (4, 2),
    'ClassAssignments': (3, 3), 'AdministrativeRequests': (4, 3), 'DocumentRequestDetails': (5, 3),
    'StudentGuardians': (2, 4), 'Students': (3, 4), 'LeaveRequests': (4, 4), 'GuardianLinkDetails': (5, 4),
    'LunchServiceDays': (1, 5), 'LunchRegistrations': (2, 5), 'AttendanceRecords': (3, 5),
}
DX = {'Notifications': -210, 'AuditLogs': 210}   # both feed Users' top edge: shifted so each line is straight
LEGEND = (0, 3)


def X(c):
    return X0 + c * (W + GAP_X)


def GX(c):          # centre of the gap right of column c
    return X(c) + W + GAP_X / 2


def cell(id_, value, style, x, y, w, h, parent='1'):
    return (f'<mxCell id="{id_}" value={quoteattr(value)} style="{style}" vertex="1" parent="{parent}">'
            f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')


# Relationship routes: (child table, fk column) -> (exit side, entry side, options).
# ca/pa: where the line leaves/enters, in px from the top (left/right sides) or left (top/bottom sides) of the
# child/parent; without them a facing pair gets one common coordinate, i.e. a straight line.
# via: waypoints, computed from the two attachment points (cx, cy), (px, py).
def routes(chan):
    return {
        ('UserRoles', 'RoleId'): ('l', 'r', {}),
        ('UserRoles', 'UserId'): ('r', 'l', {}),
        ('StaffProfiles', 'UserId'): ('l', 'r', {}),
        ('Notifications', 'UserId'): ('b', 't', {}),
        ('AuditLogs', 'UserId'): ('b', 't', {}),
        ('Guardians', 'UserId'): ('t', 'b', {}),
        ('ClassSchedules', 'TeacherStaffId'): ('l', 'r', {}),
        ('Classes', 'HomeroomTeacherId'): ('t', 'b', dict(ca=60, pa=60)),
        ('ClassSchedules', 'ClassId'): ('b', 't', dict(ca=60, pa=150, via=lambda cx, cy, px, py: [(cx, chan(1) - 10), (px, chan(1) - 10)])),
        ('ClassSchedules', 'SchoolYearId'): ('r', 'l', {}),
        ('Classes', 'SchoolYearId'): ('t', 'b', dict(ca=235, pa=140, via=lambda cx, cy, px, py: [(cx, chan(1) + 10), (px, chan(1) + 10)])),
        ('SchoolCalendarDays', 'SchoolYearId'): ('b', 't', {}),
        ('ClassTransferDetails', 'FromClassId'): ('l', 'r', dict(ca=40, pa=40)),
        ('ClassTransferDetails', 'ToClassId'): ('l', 'r', dict(ca=75, pa=75)),
        ('ClassTransferDetails', 'AdministrativeRequestId'): ('b', 't', {}),
        ('ClassAssignments', 'ClassId'): ('t', 'b', {}),
        ('ClassAssignments', 'StudentId'): ('b', 't', {}),
        ('AdministrativeRequests', 'StudentId'): ('l', 'r', dict(ca=100, pa=40, via=lambda cx, cy, px, py: [(GX(3), cy), (GX(3), py)])),
        ('DocumentRequestDetails', 'AdministrativeRequestId'): ('l', 'r', {}),
        ('LeaveRequests', 'AdministrativeRequestId'): ('t', 'b', dict(ca=70, pa=70)),
        ('GuardianLinkDetails', 'AdministrativeRequestId'): ('t', 'b', dict(ca=140, pa=230, via=lambda cx, cy, px, py: [(cx, chan(3)), (px, chan(3))])),
        ('StudentGuardians', 'GuardianId'): ('t', 'b', {}),
        ('StudentGuardians', 'StudentId'): ('r', 'l', {}),
        ('AttendanceRecords', 'StudentId'): ('t', 'b', dict(ca=200, pa=200)),
        ('LunchRegistrations', 'StudentId'): ('t', 'b', dict(ca=140, pa=60, via=lambda cx, cy, px, py: [(cx, chan(4)), (px, chan(4))])),
        ('AttendanceRecords', 'ClassId'): ('l', 'l', dict(ca=60, pa=30, via=lambda cx, cy, px, py: [(X(3) - 30, cy), (X(3) - 30, py)])),
        ('AttendanceRecords', 'LeaveRequestId'): ('r', 'b', dict(ca=130, pa=70, via=lambda cx, cy, px, py: [(px, cy)])),
    }


def resolve(cs, ps, C, P, ca, pa):
    """Attachment points (child, parent) in absolute coordinates."""
    def span(T, side):      # (start, length) along the side
        return (T['y'], T['h']) if side in 'lr' else (T['x'], T['w'])
    cst, cl = span(C, cs)
    pst, pl = span(P, ps)
    same_axis = (cs in 'lr') == (ps in 'lr')
    c = cst + ca if ca is not None else None
    p = pst + pa if pa is not None else None
    if c is None and p is None and same_axis:
        lo, hi = max(cst, pst), min(cst + cl, pst + pl)
        if lo + 12 < hi:
            c = p = (lo + hi) / 2
    if c is None:
        c = p if (p is not None and same_axis and cst + 8 < p < cst + cl - 8) else cst + min(cl / 2, 40 if cs in 'lr' else cl / 2)
    if p is None:
        p = c if (same_axis and pst + 8 < c < pst + pl - 8) else pst + min(pl / 2, 40 if ps in 'lr' else pl / 2)

    def pt(T, side, v):
        return {'l': (T['x'], v), 'r': (T['x'] + T['w'], v), 't': (v, T['y']), 'b': (v, T['y'] + T['h'])}[side]
    return pt(C, cs, c), pt(P, ps, p)


def main():
    schema = load_schema()
    tables = {t['table']: t for t in schema['tables']}
    assert set(tables) == set(GRID) == set(LAYOUT)

    cols_of, height = {}, {}
    for name, t in tables.items():
        cols_of[name] = [c['name'] for c in t['columns']]
        height[name] = HEAD + ROW * len(cols_of[name]) + 6
    nrows = max(r for _, r in GRID.values()) + 1
    row_h = [max([height[n] for n, (_, r) in GRID.items() if r == k] + ([130] if LEGEND[1] == k else []))
             for k in range(nrows)]
    row_y = [Y0]
    for k in range(nrows - 1):
        row_y.append(row_y[-1] + row_h[k] + GAP_Y)
    geom = {n: dict(x=X(c) + DX.get(n, 0), y=row_y[r], w=W, h=height[n]) for n, (c, r) in GRID.items()}

    def chan(k):    # y of the free channel below row k
        return row_y[k] + row_h[k] + GAP_Y / 2

    out_cells = []
    for name, g in geom.items():
        t = tables[name]
        fill, stroke = COLORS[LAYOUT[name][2]]
        tid = f'T_{name}'
        out_cells.append(cell(tid, name,
                              f'swimlane;fontStyle=0;fontSize=12;startSize={HEAD};fillColor={fill};strokeColor={stroke};'
                              'rounded=1;arcSize=6;collapsible=0;swimlaneFillColor=#ffffff;', g['x'], g['y'], W, g['h']))
        types = {c['name']: c['type'] for c in t['columns']}
        for i, n in enumerate(cols_of[name]):
            fl = 'FK†' if (name, n) in ACTOR_FKS else flags(t, n).replace(',', ', ')
            label = f'{fl} {n}: {types[n]}' if fl else f'{n}: {types[n]}'
            out_cells.append(cell(f'R_{name}_{n}', label,
                                  'text;html=0;whiteSpace=nowrap;align=left;verticalAlign=middle;fontSize=11;'
                                  f'spacingLeft=8;spacingRight=6;strokeColor=none;fillColor=none;fontStyle={1 if fl else 0};',
                                  0, HEAD + 3 + ROW * i, W, ROW, tid))

    R = routes(chan)
    eid, used = 0, set()
    for t in schema['tables']:
        for fk in t['fks']:
            key = (t['table'], fk['column'])
            if key in ACTOR_FKS:
                continue
            cs, ps, o = R[key]
            used.add(key)
            eid += 1
            C, P = geom[t['table']], geom[fk['ref_table']]
            (cx, cy), (px, py) = resolve(cs, ps, C, P, o.get('ca'), o.get('pa'))
            fr = lambda T, side, x, y: ((0 if side == 'l' else 1 if side == 'r' else (x - T['x']) / T['w']),
                                        (0 if side == 't' else 1 if side == 'b' else (y - T['y']) / T['h']))
            (ex, ey), (nx, ny) = fr(C, cs, cx, cy), fr(P, ps, px, py)
            pts = o['via'](cx, cy, px, py) if 'via' in o else []
            wp = ''.join(f'<mxPoint x="{a:.1f}" y="{b:.1f}"/>' for a, b in pts)
            wp = f'<Array as="points">{wp}</Array>' if wp else ''
            start = 'ERzeroToOne' if fk['cardinality'] == 'one-to-one' else 'ERzeroToMany'
            end = 'ERmandOne' if fk['required'] else 'ERzeroToOne'
            out_cells.append(
                f'<mxCell id="E{eid}" value="" style="edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;'
                f'exitX={ex:.4f};exitY={ey:.4f};entryX={nx:.4f};entryY={ny:.4f};'
                f'startArrow={start};endArrow={end};startFill=0;endFill=0;startSize=10;endSize=10;'
                f'strokeColor=#333333;" edge="1" parent="1" source="T_{t["table"]}" target="T_{fk["ref_table"]}">'
                f'<mxGeometry relative="1" as="geometry">{wp}</mxGeometry></mxCell>')
    assert used == set(R), set(R) - used

    legend = ('<b>Legend</b><br>PK primary key · FK foreign key<br>UQ unique index<br>'
              'FK† = FK to Users(Id), line omitted')
    out_cells.append(cell('legend', legend, 'shape=note;whiteSpace=wrap;html=1;align=left;spacingLeft=8;'
                          'fillColor=#fff2cc;strokeColor=#d6b656;fontSize=11;', X(LEGEND[0]), row_y[LEGEND[1]], W, 130))
    xml = ('<mxfile host="app.diagrams.net"><diagram name="ERD" id="erd"><mxGraphModel dx="1400" dy="900" grid="1" '
           'gridSize="10" page="1" pageWidth="2300" pageHeight="1900"><root><mxCell id="0"/><mxCell id="1" parent="0"/>'
           + ''.join(out_cells) + '</root></mxGraphModel></diagram></mxfile>')
    path = out('fig_2_1_erd.drawio')
    open(path, 'w', encoding='utf-8').write(xml)
    print(path)


if __name__ == '__main__':
    main()
