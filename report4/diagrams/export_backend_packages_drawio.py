"""Export Figure 1.2.2 (back-end package diagram) as a native draw.io file: <out>/fig_1_2_2_backend_packages.drawio.

Drawn in the style of the team's front-end package diagram (Figure 1.2.1 in the live Report 4, 26/11/2026):
UML packages (folders with a tab), one framed group per project whose sub-packages are the project's folders,
the four projects as packages around the solution package in the middle. Colours as in that figure (draw.io
standard palette): green sub-packages, yellow project packages, blue solution package, black frames.

Content: the folders of each project of SAWP.Backend (code main 99c39aa, 10/12/2026); folders whose files say
something are expanded and list their files, the others stay plain packages. Arrows as in the front-end
figure: each group points to its project package, each project package to the solution package. The test project
is left out, as the front-end figure leaves out its tests.
"""
from xml.sax.saxutils import quoteattr
from common import out

GREEN = 'fillColor=#d5e8d4;strokeColor=#82b366;'
YELLOW = 'fillColor=#fff2cc;strokeColor=#d6b656;'
BLUE = 'fillColor=#dae8fc;strokeColor=#6c8ebf;'
FONT = 'fontFamily=Helvetica;fontSize=12;fontStyle=1;fontColor=#000000;'

# A sub-package is (folder, files): files None = a plain package (half the frame width); a list = the package is
# expanded and lists its files (.cs left off). Only folders whose files say something are expanded. Class
# placement was removed from the code by the class import change (PR #47, 07c5ad6); the class schedules,
# notification templates and allergen catalog by PRs #82 to #85.
# Keep these lists in step with the code: ls the folders of SAWP.Backend on main.
CONTROLLERS = ['AccountRequestsController', 'AdminController', 'AttendanceController', 'AuthController',
               'BaseApiController', 'ClassesController', 'ContactBookController', 'DevClockController',
               'GuardiansController',
               'LeaveRequestsController', 'LunchController', 'LunchMenuController', 'NotificationsController',
               'ReportsController', 'RequestsController', 'StudentsController', 'SystemController']
SERVICES = ['AccountLinkService', 'AccountRequestService', 'AdminService', 'AttendanceService', 'AuditService',
            'AuthService', 'BackgroundWorkQueue', 'ClassImporter', 'ClassService', 'EContactBookService',
            'EmailAddressRules', 'EmailTemplateRenderer', 'GuardianMatcher', 'GuardianService',
            'ImportResultWorkbook', 'ImportTemplateHeader', 'LeaveRequestService', 'LunchMenuService', 'LunchService',
            'NotificationService', 'RequestWorkflowEngine', 'SchoolCalendarService', 'SessionValidator',
            'StaffImporter', 'StudentImporter', 'StudentService']
GROUPS = [
    ('Presentation', 'API', 'left', [
        ('Controllers', CONTROLLERS),
        ('Middlewares', ['ExceptionHandlingMiddleware', 'PasswordChangeGate', 'JwtMiddleware', 'DataScopeFilter']),
        ('Program.cs, appsettings.json', None), ('Extensions', None), ('Common', None)]),
    ('Business logic', 'Services', 'left', [
        ('Implementations', SERVICES),
        ('Interfaces', None),
        ('EmailTemplates', ['_Layout.html', 'Activation.html', 'PasswordRecovery.html', 'EmailChange.html',
                            'EmailChangedNotice.html'])]),
    ('Domain', 'Core', 'right', [
        ('DTOs', ['Accounts/', 'Attendance/', 'Auth/', 'Classes/', 'Common/', 'ContactBook/', 'Guardians/',
                  'Import/', 'Lunch/', 'Notifications/', 'Requests/', 'Students/', 'System/']),
        ('Constants', ['SystemMessages', 'SystemMessage', 'AuditActions', 'RequestTypes', 'SchoolYearStatuses',
                       'PasswordPolicy']),
        ('Configuration', ['SchoolOptions', 'SmtpOptions', 'AccountLinkOptions', 'FirstAdminOptions']),
        ('Entities', None), ('Enums', None), ('Interfaces', None), ('Common', None)]),
    ('Data access', 'Infrastructure', 'right', [
        ('Data', ['ApplicationDbContext', 'DbInitializer', 'SeedData', 'DemoSeedData']),
        ('ExternalServices', ['EmailService', 'IEmailService', 'FileStorageService', 'IFileStorageService']),
        ('Repositories', ['Repository', 'UnitOfWork', 'UserRepository', 'StudentRepository', 'ClassRepository',
                          'AttendanceRepository', 'LunchRepository', 'NotificationRepository']),
        ('Configurations (Data)', None), ('Migrations (Data)', None), ('Common', None)]),
]
FRAME_W, TAB_W, TAB_H = 462, 126, 34
SUB_W, SUB_H, SUB_TAB_W, SUB_TAB_H = 205, 45, 41, 16
FULL_W = 2 * SUB_W + 17
LINE, HEAD = 14, 26             # file list line height; space for the folder name in an expanded package
PKG_W, PKG_H, PKG_TAB_W, PKG_TAB_H = 194, 57, 57, 17
X_LEFT, X_PKG_L, X_MID, X_PKG_R, X_RIGHT = 10, 530, 805, 1159, 1410
MID_W = 274
GAP = 40                        # between the two frames of a side
FILES = 'text;html=1;align=left;verticalAlign=top;whiteSpace=nowrap;fontFamily=Helvetica;fontSize=11;fontColor=#000000;'


def layout(subs):
    """Place sub-packages in the frame body: an expanded one with more than 4 files takes the full width (two file
    columns); the others take half the width, two per row. Returns [(folder, files, x, y, w, h)] and the height."""
    items, y = [], 50
    row, row_h = [], 0

    def height(files, cols):
        return SUB_H if not files else SUB_TAB_H + HEAD + LINE * -(-len(files) // cols) + 8

    def flush():
        nonlocal y, row, row_h
        if row:
            y += row_h + 18
        row, row_h = [], 0

    for name, files in subs:
        full = bool(files) and len(files) > 4
        if full:
            flush()
            h = height(files, 2)
            items.append((name, files, 17, y, FULL_W, h, 2))
            y += h + 18
            continue
        h = height(files, 1)
        if len(row) == 2:
            flush()
        items.append((name, files, 17 + len(row) * (SUB_W + 17), y, SUB_W, h, 1))
        row.append(name)
        row_h = max(row_h, h)
    flush()
    return items, y + 4


class Doc:
    def __init__(self):
        self.cells, self.n = [], 2

    def add(self, value, style, x, y, w, h):
        cid = f'n{self.n}'
        self.n += 1
        self.cells.append(f'<mxCell id="{cid}" value={quoteattr(value)} style={quoteattr(style)} vertex="1" '
                          f'parent="1"><mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')
        return cid

    def edge(self, src, dst, exit_, entry, stroke):
        """Straight connector; exit_/entry are (x, y) relative to the source/target box (0..1)."""
        cid = f'n{self.n}'
        self.n += 1
        style = (f'edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;endArrow=block;endFill=1;endSize=6;'
                 f'strokeColor={stroke};strokeWidth=1;exitX={exit_[0]};exitY={exit_[1]:.4f};exitDx=0;exitDy=0;'
                 f'entryX={entry[0]};entryY={entry[1]:.4f};entryDx=0;entryDy=0;')
        self.cells.append(f'<mxCell id="{cid}" style={quoteattr(style)} edge="1" parent="1" source="{src}" '
                          f'target="{dst}"><mxGeometry relative="1" as="geometry"/></mxCell>')

    def package(self, label, x, y, w, h, colors, tab_w, tab_h, align='center'):
        style = (f'shape=folder;tabWidth={tab_w};tabHeight={tab_h};tabPosition=left;html=1;whiteSpace=nowrap;'
                 f'spacingTop={tab_h};verticalAlign=middle;align={align};{colors}{FONT}')
        return self.add(label, style, x, y, w, h)

    def save(self, path):
        body = ''.join(self.cells)
        xml = ('<mxfile host="drawio"><diagram name="Figure 1.2.2" id="fig122"><mxGraphModel dx="1900" dy="1000" '
               'grid="1" gridSize="10" guides="1" page="0" math="0" shadow="0"><root><mxCell id="0"/>'
               f'<mxCell id="1" parent="0"/>{body}</root></mxGraphModel></diagram></mxfile>')
        with open(path, 'w', encoding='utf-8') as f:
            f.write(xml)


def main():
    d = Doc()
    placed, sides = [], {'left': [], 'right': []}
    for title, project, side, subs in GROUPS:
        items, fh = layout(subs)
        sides[side].append((title, project, items, fh))
    top = 20
    bottom = max(top + sum(g[3] for g in v) + GAP * (len(v) - 1) for v in sides.values())
    mid_top = top + 20
    mid = d.package('SAWP.Backend<br>(SAWP.sln, .NET 8)', X_MID, mid_top, MID_W, bottom - mid_top, BLUE, 92, 17)
    mid_h = bottom - mid_top
    for side, groups in sides.items():
        fy = top
        for title, project, items, fh in groups:
            fx = X_LEFT if side == 'left' else X_RIGHT
            frame = d.package('', fx, fy, FRAME_W, fh, 'fillColor=#ffffff;strokeColor=#000000;', TAB_W, TAB_H)
            d.add(title, f'text;html=1;align=center;verticalAlign=middle;whiteSpace=nowrap;{FONT}', fx, fy + 8,
                  TAB_W, TAB_H - 8)
            for name, files, ix, iy, w, h, cols in items:
                x, y = fx + ix, fy + iy
                if not files:
                    d.package(name, x, y, w, h, GREEN, SUB_TAB_W, SUB_TAB_H)
                    continue
                style = (f'shape=folder;tabWidth={SUB_TAB_W};tabHeight={SUB_TAB_H};tabPosition=left;html=1;'
                         f'whiteSpace=nowrap;verticalAlign=top;align=center;spacingTop={SUB_TAB_H + 2};'
                         f'{GREEN}{FONT}')
                d.add(name, style, x, y, w, h)
                per = -(-len(files) // cols)
                col_w = (w - 24) / cols
                for k in range(cols):
                    part = files[k * per:(k + 1) * per]
                    if part:
                        d.add('<br>'.join(part), FILES + f'spacing=0;', x + 12 + k * col_w,
                              y + SUB_TAB_H + HEAD, col_w, LINE * len(part))
            # the project package sits at the middle of the frame body; arrows run through the middle of its body
            ay = fy + TAB_H + (fh - TAB_H) // 2
            py = ay - PKG_TAB_H - (PKG_H - PKG_TAB_H) // 2
            px = X_PKG_L if side == 'left' else X_PKG_R
            pkg = d.package(project, px, py, PKG_W, PKG_H, YELLOW, PKG_TAB_W, PKG_TAB_H)
            on_pkg, on_frame, on_mid = (ay - py) / PKG_H, (ay - fy) / fh, (ay - mid_top) / mid_h
            out_x, in_x = (1, 0) if side == 'left' else (0, 1)
            d.edge(frame, pkg, (out_x, on_frame), (in_x, on_pkg), '#000000')
            d.edge(pkg, mid, (out_x, on_pkg), (in_x, on_mid), '#d6b656')
            fy += fh + GAP
    d.save(out('fig_1_2_2_backend_packages.drawio'))


if __name__ == '__main__':
    main()
