"""Report 4, 1.2.1 Front-End Package Diagram - redrawn from the front-end directory structure, in the format of
the G78 sample (SU26_SEP490_G78_Report4_Software_Design.docx, Figure 1.2.1).

G78 format: a blue system package in the centre; around it one yellow UI package per area, each fed by a
"View" frame holding green feature packages; arrows point from the views to their UI package and from the UI
packages to the centre.

Replaces page "fe package" (id nFfdYR6iat1ABoQXpdM7) of the team's draw.io file. Run after fix_system_archi.py:
it reads and rewrites SAWP_figures_fixed.drawio (falls back to the original download).

Content comes from sawp-frontend/src (code main 99c39aa, 10/12/2026), following its folders:
  - SAWP (src) contains pages, assets, components, constants, contexts, hooks, layouts, services, styles, types,
    utils and the root files App.tsx / main.tsx (entry point and routes); every folder is one package;
  - only pages is expanded: its folders (AdminPortal, Auth, Dashboard, OfficeStaffPortal, ParentPortal,
    SchoolBoardPortal, ServiceStaffPortal, Shared, SystemPortal, TeacherPortal) are packages inside it, and each one's View
    frame lists its page components (file names without "Page.tsx").
"""
import html
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "SAWP_figures_fixed.drawio"
SRC = OUT if OUT.exists() else sorted(HERE.glob("original_*.drawio"))[-1]
PNG = HERE / "fig_1_2_1_frontend_packages.png"
PAGE_ID, PAGE_NAME = "nFfdYR6iat1ABoQXpdM7", "fe package"

PORTALS = [  # (folder, pages) - from sawp-frontend/src/pages
    ("Auth", ["LoginPage", "ForgotPasswordPage", "SetPasswordPage", "ChangeTemporaryPasswordPage",
              "ConfirmEmailChangePage", "ProfilePage"]),
    ("Dashboard", ["DashboardPage"]),
    ("AdminPortal", ["UsersManagementPage", "StaffListPage", "StaffImportPage", "ParentAccountsAdminPage",
                     "SystemConfigPage"]),
    ("OfficeStaffPortal", ["StudentsPage", "ClassesPage", "ClassImportPage", "SchoolCalendarPage",
                           "AccountRequestsPage", "AdminRequestsManagementPage"]),
    ("ParentPortal", ["ChildDashboardPage", "ChildAttendancePage", "LeaveRequestPage", "ParentLunchPage",
                      "AdministrativeRequestsPage", "EContactBookPage"]),
    ("TeacherPortal", ["AttendancePage", "HomeroomRosterPage", "LeaveApprovalPage", "TeacherBoardingPage",
                       "TeacherContactBookPage"]),
    ("SchoolBoardPortal", ["AdministrativeApprovalPage"]),
    ("ServiceStaffPortal", ["MealHeadcountPage"]),
    ("SystemPortal", ["AuditLogsPage"]),
    ("Shared", ["BroadcastNotificationsPage"]),
]

FOLDER = "shape=folder;tabPosition=left;html=1;whiteSpace=wrap;fontStyle=1;"
BLUE = "fillColor=#dae8fc;strokeColor=#6c8ebf;"
YELLOW = "fillColor=#fff2cc;strokeColor=#d6b656;"
GREEN = "fillColor=#d5e8d4;strokeColor=#82b366;"
FRAME = "shape=folder;tabPosition=left;tabWidth=110;tabHeight=30;html=1;whiteSpace=wrap;fontStyle=1;" \
        "fillColor=#ffffff;strokeColor=#000000;verticalAlign=top;align=left;spacingLeft=40;spacingTop=4;"
ARROW_BLACK = "edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;endArrow=block;endFill=1;strokeColor=#000000;"
ARROW_GOLD = "edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;endArrow=block;endFill=1;strokeColor=#d6b656;"

cells, n = [], [0]
IW, IH, IG = 180, 40, 15        # green item size and gap (G78: folder items in a grid)


def cid():
    n[0] += 1
    return f"fe-{n[0]}"


def vertex(x, y, w, h, value, style):
    i = cid()
    cells.append(f'<mxCell id="{i}" value="{html.escape(value, quote=True)}" style="{style}" vertex="1" parent="1">'
                 f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')
    return i


def pkg(x, y, w, h, name, colour, tab=None):
    tab = tab or 40
    return vertex(x, y, w, h, name, f"{FOLDER}tabWidth={tab};tabHeight=15;{colour}verticalAlign=middle;"
                                    "align=center;spacingTop=12;fontSize=12;")


def frame(x, y, names, cols, title="View"):
    """G78 'View' frame: white folder with the title in the tab, green item packages in a grid."""
    rows = (len(names) + cols - 1) // cols
    w = cols * IW + (cols + 1) * IG
    h = 30 + IG + rows * (IH + IG) + 5
    f = vertex(x, y, w, h, title, FRAME)
    for k, name in enumerate(names):
        pkg(x + IG + (k % cols) * (IW + IG), y + 30 + IG + (k // cols) * (IH + IG), IW, IH, name, GREEN, tab=36)
    return f, w, h


def arrow(src, dst, style, ex, ey, nx, ny, pts=()):
    arr = ('<Array as="points">' + "".join(f'<mxPoint x="{x}" y="{y}"/>' for x, y in pts) + "</Array>") if pts else ""
    cells.append(f'<mxCell id="{cid()}" style="{style}exitX={ex};exitY={ey};exitDx=0;exitDy=0;entryX={nx};'
                 f'entryY={ny};entryDx=0;entryDy=0;" edge="1" parent="1" source="{src}" target="{dst}">'
                 f'<mxGeometry relative="1" as="geometry">{arr}</mxGeometry></mxCell>')


def short(page):
    return page[:-4] if page.endswith("Page") else page


def build():
    """Strict grid, every arrow one straight line. Containment follows the folders:
    SAWP (src) <- pages, assets, components, ... (its folders) and App.tsx / main.tsx;
    pages <- its portal folders (AdminPortal, Auth, ...) <- their View frames (page files).
    - upper part: the portal folders in four left / right rows (View frame + yellow package, frames of one row
      the same height, packages of a side in one column) pointing straight at a tall "pages" package;
      Auth (used by every role) above it;
    - lower part: "pages" points down to the blue SAWP package; the other folders of src stand in one column on
      each side of SAWP and point straight at it; App.tsx / main.tsx sits below it."""
    pages = {f: [short(p) for p in ps] for f, ps in PORTALS}
    UW, UH = 170, 50                          # yellow package
    FW = 2 * IW + 3 * IG                      # View frame width (two columns)
    GAP_FU, GAP_UC, ROWGAP = 50, 70, 40       # frame-package, package-centre, row gaps
    CW = 240                                  # centre column width
    fh = lambda n_items: 30 + IG + ((n_items + 1) // 2) * (IH + IG) + 5  # noqa: E731
    rows = [("AdminPortal", "ParentPortal"), ("OfficeStaffPortal", "TeacherPortal"),
            ("SchoolBoardPortal", "ServiceStaffPortal"), ("SystemPortal", "Dashboard"),
            ("Shared", None)]          # None: the row has a package on the left side only
    lf = 40
    lu = lf + FW + GAP_FU
    cx0 = lu + UW + GAP_UC
    ru = cx0 + CW + GAP_UC
    rf = ru + UW + GAP_FU
    mid = cx0 + CW / 2

    def side_arrows(u, target, y_centre, t0, t1, left):
        ey = round((y_centre - t0) / (t1 - t0), 4)
        arrow(u, target, ARROW_GOLD, 1 if left else 0, 0.5, 0 if left else 1, ey)

    # ---- upper part: pages and its portal folders ----------------------------------------------------
    auth_h = fh(len(pages["Auth"]))
    fa, _, _ = frame(mid - FW / 2, 40, pages["Auth"], 2)
    ua = pkg(mid - UW / 2, 40 + auth_h + 40, UW, UH, "Auth", YELLOW)
    arrow(fa, ua, ARROW_BLACK, 0.5, 1, 0.5, 0)
    y0 = 40 + auth_h + 40 + UH + 60
    row_h = []
    for left_name, right_name in rows:
        item_counts = [len(pages[name]) for name in (left_name, right_name) if name is not None]
        row_h.append(fh(max(item_counts)))
    py0, py1 = y0, y0 + sum(row_h) + ROWGAP * (len(rows) - 1)
    pages_pkg = pkg(cx0, py0, CW, py1 - py0, "pages", YELLOW, tab=80)
    arrow(ua, pages_pkg, ARROW_GOLD, 0.5, 1, 0.5, 0)
    y = y0
    for (a, b), h in zip(rows, row_h):
        cy = y + h / 2
        for name, xf, xu, left in ((a, lf, lu, True), (b, rf, ru, False)):
            if name is None:
                continue
            f = vertex(xf, y, FW, h, "View", FRAME)
            for k, item in enumerate(pages[name]):
                pkg(xf + IG + (k % 2) * (IW + IG), y + 30 + IG + (k // 2) * (IH + IG), IW, IH, item, GREEN, tab=36)
            u = pkg(xu, cy - UH / 2, UW, UH, name, YELLOW, tab=50)
            arrow(f, u, ARROW_BLACK, 1 if left else 0, 0.5, 0 if left else 1, 0.5)
            side_arrows(u, pages_pkg, cy, py0, py1, left)
        y += h + ROWGAP

    # ---- lower part: SAWP and its other folders -----------------------------------------------------
    left_dirs = ["components", "layouts", "hooks", "contexts", "assets"]
    right_dirs = ["services", "utils", "types", "constants", "styles"]
    DG = 30
    sy0 = py1 + 90
    sy1 = sy0 + len(left_dirs) * UH + (len(left_dirs) - 1) * DG
    sawp = pkg(cx0, sy0, CW, sy1 - sy0, "SAWP (src)", BLUE, tab=80)
    arrow(pages_pkg, sawp, ARROW_GOLD, 0.5, 1, 0.5, 0)
    for k in range(len(left_dirs)):
        yk = sy0 + k * (UH + DG)
        for name, xu, left in ((left_dirs[k], lu, True), (right_dirs[k], ru, False)):
            u = pkg(xu, yk, UW, UH, name, YELLOW, tab=50)
            side_arrows(u, sawp, yk + UH / 2, sy0, sy1, left)
    app = pkg(mid - UW / 2, sy1 + 60, UW, UH, "App.tsx, main.tsx", YELLOW, tab=50)
    arrow(app, sawp, ARROW_GOLD, 0.5, 0, 0.5, 1)


def main():
    import subprocess
    build()
    model = ('<mxGraphModel grid="1" page="0" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" '
             'fold="1" pageScale="1" math="0" shadow="0"><root><mxCell id="0"/><mxCell id="1" parent="0"/>'
             + "".join(cells) + "</root></mxGraphModel>")
    page = f'<diagram id="{PAGE_ID}" name="{PAGE_NAME}">{model}</diagram>'
    doc = SRC.read_text(encoding="utf-8")
    m = re.search(rf'<diagram id="{PAGE_ID}".*?</diagram>', doc, re.S)
    if not m:
        raise SystemExit("page 'fe package' not found")
    doc = doc[:m.start()] + page + doc[m.end():]
    OUT.write_text(doc, encoding="utf-8")
    single = HERE / "_page.drawio"
    single.write_text(f'<mxfile host="fix">{page}</mxfile>', encoding="utf-8")
    subprocess.run(["drawio", "-x", "-f", "png", "-s", "2", "-b", "10", "-o", str(PNG), str(single), "--no-sandbox"],
                   check=True, capture_output=True)
    single.unlink()
    print(f"replaced page '{PAGE_NAME}' -> {OUT.name}, {PNG.name}")


if __name__ == "__main__":
    main()
