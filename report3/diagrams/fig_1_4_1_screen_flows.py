"""Figure 1.4.1 Screen Flow: one figure for all portals (user, 09/12/2026).

The G81 sample has two roles and so two figures; SAWP has six portals, so one figure shows them all and each portal's
screens have their own fill colour (user-confirmed colour, named in the figure caption). The screens that every role
shares (sign-in and password recovery) have no fill. Screens are rounded boxes; the Login Page leads to each portal's
dashboard (edge named after the portal), and each dashboard leads to the screens of its portal. Strokes, text and
lines stay black (README.md, Diagram rules).

The screens are exactly those of 1.4.2 Screen Descriptions and 1.4.3 Screen Authorization (decided overrides applied,
09/12/2026): no public landing page, no reference data or notification template screens (OVR-29), no timetable
screens (OVR-28), Office Staff create the Parent accounts (OVR-25), Student History and School Notices as built
(OVR-27). The Student History tab opens from the student detail of each portal that shows it.
"""
from pathlib import Path

from srsdraw import Diagram, export_png

FIG = Path(__file__).resolve().parents[1] / "figures"
BW, BH = 210, 56                   # screen box size
DASH_H = 100                       # dashboard height: tall enough for the separate lines that leave it
ROW = 84                           # vertical distance between two rows of boxes
GAP = 120                          # horizontal gap between the columns of a portal
# Where the lines leave the side of a dashboard, as a fraction of its height from the top.
UPPER_EXIT_FROM, UPPER_EXIT_TO = 0.1, 0.4
LOWER_EXIT_FROM, LOWER_EXIT_TO = 0.6, 0.9
PORTAL_WIDTH = 3 * BW + 2 * GAP    # a portal is a grid of three columns: screens, dashboard, screens


def portal(d, x, y, dash_name, left, right, fill):
    """One portal as a grid: the dashboard in the middle column, its screens in the columns left and right of it.

    left / right: lists of (screen name, screen opened from it or None). A screen opened from another one is drawn
    right below it and joined to it. (x, y) is the top-left corner of the grid.
    Every screen gets its own line from the dashboard (lines are never grouped on a shared trunk).
    Returns (dashboard id, dashboard centre x, dashboard top y, dashboard bottom y, grid bottom y).
    """
    left_x = x + BW / 2
    dash_x = x + BW + GAP + BW / 2
    right_x = x + 2 * (BW + GAP) + BW / 2

    def rows_used(screens):
        total = 0
        for name, opened in screens:
            total += 1
            if opened:
                total += 1
        return total

    row_count = max(rows_used(left), rows_used(right))
    dash_y = y + BH / 2 + (row_count - 1) * ROW / 2
    dash_id = d.box(dash_x, dash_y, dash_name, w=BW, h=DASH_H, bold=True, fill=fill)
    dash_top = dash_y - DASH_H / 2

    # side: -1 for the left column, +1 for the right column.
    for side, column_x, screens in [(-1, left_x, left), (1, right_x, right)]:
        screen_ids = []
        screen_ys = []
        row = 0
        for name, opened in screens:
            cy = y + BH / 2 + row * ROW
            screen_id = d.box(column_x, cy, name, w=BW, h=BH, fill=fill)
            screen_ids.append(screen_id)
            screen_ys.append(cy)
            row += 1
            if opened:
                opened_id = d.box(column_x, y + BH / 2 + row * ROW, opened, w=BW, h=BH, fill=fill)
                d.edge(screen_id, opened_id, exit="bottom", entry="top")
                row += 1
        connect_dashboard(d, dash_id, dash_x, dash_y, dash_top, side, column_x, screen_ids, screen_ys)
    return dash_id, dash_x, dash_top, dash_y + DASH_H / 2, y + row_count * ROW - (ROW - BH)


def connect_dashboard(d, dash_id, dash_x, dash_y, dash_top, side, column_x, screen_ids, screen_ys):
    """One separate line from the dashboard to each screen of a column (no shared trunk).

    A screen level with the dashboard gets a straight line. The other screens leave the dashboard's side at their
    own height and turn at their own vertical line, which is what keeps the lines apart and uncrossed:
    - screens above the dashboard leave in its upper half, the highest screen at the highest point and with the
      vertical line nearest to the dashboard;
    - screens below it do the same in its lower half, the lowest screen first.
    """
    above = []   # (screen id, centre y), from the top down
    below = []   # (screen id, centre y), from the top down
    for screen_id, cy in zip(screen_ids, screen_ys):
        if abs(cy - dash_y) < 1:
            d.edge(dash_id, screen_id, exit=(0.5 + 0.5 * side, 0.5), entry="right" if side < 0 else "left")
        elif cy < dash_y:
            above.append((screen_id, cy))
        else:
            below.append((screen_id, cy))
    dash_edge_x = dash_x + side * BW / 2             # x of the dashboard's side facing the column
    box_edge_x = column_x - side * BW / 2            # x of the screens' side facing the dashboard
    entry_side = "right" if side < 0 else "left"
    for position, (screen_id, cy) in enumerate(above):
        count = len(above)
        exit_fraction = UPPER_EXIT_FROM + (UPPER_EXIT_TO - UPPER_EXIT_FROM) * position / max(count - 1, 1)
        lane = (position + 1) / (count + 1)          # 0 = at the dashboard, 1 = at the screens
        turn_x = dash_edge_x + (box_edge_x - dash_edge_x) * lane
        d.edge(dash_id, screen_id, exit=(0.5 + 0.5 * side, exit_fraction), entry=entry_side,
               points=[(turn_x, dash_top + exit_fraction * DASH_H), (turn_x, cy)])
    for position, (screen_id, cy) in enumerate(below):
        count = len(below)
        exit_fraction = LOWER_EXIT_FROM + (LOWER_EXIT_TO - LOWER_EXIT_FROM) * position / max(count - 1, 1)
        lane = (count - position) / (count + 1)
        turn_x = dash_edge_x + (box_edge_x - dash_edge_x) * lane
        d.edge(dash_id, screen_id, exit=(0.5 + 0.5 * side, exit_fraction), entry=entry_side,
               points=[(turn_x, dash_top + exit_fraction * DASH_H), (turn_x, cy)])


def public_row(d, y, x0):
    """Login -> Forgot Password -> Request Reset Link -> (email link) Set New Password -> Login; Confirm Email Change."""
    login = d.box(x0 + 420, y, "Login Page", w=170, h=BH, bold=True)
    forgot = d.box(x0 + 760, y, "Forgot Password", w=BW, h=BH)
    request = d.box(x0 + 1060, y, "Request Reset Link", w=BW, h=BH)
    setpw = d.box(x0 + 1360, y, "Set New Password", w=BW, h=BH)
    confirm = d.box(x0 + 1700, y, "Confirm Email Change", w=BW, h=BH)
    d.edge(login, forgot, exit="right", entry="left")
    d.text(x0 + 590, y - 12, "Forgot password?", w=100)
    d.edge(forgot, request, exit="right", entry="left")
    d.text(x0 + 910, y - 12, "Enter email", w=64)
    d.edge(request, setpw, exit="right", entry="left")
    d.text(x0 + 1210, y - 12, "Email link", w=64)
    d.edge(setpw, login, exit="bottom", entry=(0.75, 1), points=[(x0 + 1360, y + 50), (x0 + 420 - 85 + 127, y + 50)])
    d.text(x0 + 900, y + 40, "Password set", w=80)
    d.text(x0 + 1700, y - 52, "Email link", w=64)
    d.edge((x0 + 1700, y - 40), confirm, entry="top")
    d.edge(confirm, login, exit="bottom", entry=(0.92, 1), points=[(x0 + 1700, y + 75), (x0 + 420 - 85 + 156, y + 75)])
    d.text(x0 + 1100, y + 65, "Email confirmed", w=96)
    return login, x0 + 420


def fraction_below(login_x, dash_x):
    """Where on the Login Page's top or bottom edge (0 = left, 1 = right) a straight vertical line reaches dash_x."""
    login_left = login_x - 85
    return (dash_x - login_left) / 170


def link_up(d, login, login_x, login_top, fx, dash, dash_x, dash_bottom, gap_y, name):
    d.edge(login, dash, exit=(fx, 0), entry="bottom", points=[(login_x - 85 + 170 * fx, gap_y), (dash_x, gap_y)])
    d.text(dash_x + 8 + len(name) * 3.2, dash_bottom + 14, name, w=len(name) * 6.4)


def link_down(d, login, login_x, fx, dash, dash_x, dash_top, gap_y, name):
    d.edge(login, dash, exit=(fx, 1), entry="top", points=[(login_x - 85 + 170 * fx, gap_y), (dash_x, gap_y)])
    d.text(dash_x + 8 + len(name) * 3.2, dash_top - 14, name, w=len(name) * 6.4)


# Fill colour of each portal: draw.io's pastel presets. The caption of Figure 1.4.1 names them.
FILL_OFFICE_STAFF = "#dae8fc"    # blue
FILL_TEACHER = "#d5e8d4"         # green
FILL_SCHOOL_BOARD = "#ffe6cc"    # orange
FILL_ADMIN = "#e1d5e7"           # purple
FILL_SERVICE_STAFF = "#fff2cc"   # yellow
FILL_PARENT = "#f8cecc"          # red / pink


def screen_flow():
    d = Diagram()
    X = [40, 1040, 2040]            # the three portal columns
    top = 80
    # Top row: Office Staff, Teacher, School Board.
    os_id, os_x, os_top, os_bottom, os_end = portal(d, X[0], top, "Office Staff Dashboard", [
        ("Student Records", "Student History"), ("School Notices", None), ("Classes & Placement", None)], [
        ("Parent Accounts", None), ("Administrative Requests", None), ("Attendance Tracking", None),
        ("School Calendar & Rescheduled", None), ("System Logs", None), ("Profile", None)], FILL_OFFICE_STAFF)
    te_id, te_x, te_top, te_bottom, te_end = portal(d, X[1], top, "Teacher Dashboard", [
        ("Homeroom Class", "Student History"), ("Class Boarding", None), ("Attendance Report", None)], [
        ("Leave Request Approval", None), ("Class Contact Book", None), ("Profile", None)], FILL_TEACHER)
    sb_id, sb_x, sb_top, sb_bottom, sb_end = portal(d, X[2], top, "School Board Dashboard", [
        ("Classes & Placement", "Student History"), ("School-level Request Approval", None),
        ("Leave Request Approval", None), ("Attendance Tracking", None)], [
        ("Daily Summary & Lock Meals", None), ("Meal Recipient List", None), ("Change Log", None),
        ("Lunch Report", None), ("School Notices", None), ("System Logs", None), ("Profile", None)], FILL_SCHOOL_BOARD)
    # Middle row: the screens every role shares.
    pub_y = max(os_end, te_end, sb_end) + 150
    login, lx = public_row(d, pub_y, 120)
    # Bottom row: Admin, Service Staff, Parent.
    bot = pub_y + 200
    ad_id, ad_x, ad_top, ad_bottom, ad_end = portal(d, X[0], bot, "Admin Dashboard", [
        ("User Account Management", None), ("Staff List", None), ("Parent Account List", None)], [
        ("System Configuration", None), ("System Logs", None), ("Profile", None)], FILL_ADMIN)
    ss_id, ss_x, ss_top, ss_bottom, ss_end = portal(d, X[1], bot, "Service Staff Dashboard", [
        ("Daily Summary & Lock Meals", None), ("Meal Recipient List", None), ("Change Log", None)], [
        ("Lunch Report", None), ("Profile", None)], FILL_SERVICE_STAFF)
    pa_id, pa_x, pa_top, pa_bottom, pa_end = portal(d, X[2], bot, "Parent Dashboard", [
        ("Children Profiles", "Student History"), ("E-Contact Book", None), ("Lunch Registration", None)], [
        ("Leave Requests", None), ("Child Attendance", None), ("Requests & Documents", None),
        ("Profile", None)], FILL_PARENT)
    # Login Page to each dashboard. The gap heights are chosen so that no two lines cross: upward links turn at
    # different heights above the middle row, downward links turn at different depths below it.
    ltop = pub_y - 25
    link_up(d, login, lx, ltop, fraction_below(lx, os_x), os_id, os_x, os_bottom, pub_y - 110, "Office Staff Portal")
    link_up(d, login, lx, ltop, 0.5, te_id, te_x, te_bottom, pub_y - 90, "Teacher Portal")
    link_up(d, login, lx, ltop, 0.75, sb_id, sb_x, sb_bottom, pub_y - 70, "School Board Portal")
    link_down(d, login, lx, fraction_below(lx, ad_x), ad_id, ad_x, ad_top, pub_y + 150, "Admin Portal")
    link_down(d, login, lx, 0.3, ss_id, ss_x, ss_top, pub_y + 130, "Service Staff Portal")
    link_down(d, login, lx, 0.6, pa_id, pa_x, pa_top, pub_y + 110, "Parent Portal")
    bottom = max(ad_end, ss_end, pa_end) + 40
    d.cells.insert(0, "")  # the frame goes first so it is drawn behind
    frame = Diagram()
    fid = frame.vertex(0, 0, X[2] + PORTAL_WIDTH + 40, bottom, "SAWP Screen Flow",
                       "swimlane;startSize=30;fontStyle=1;rounded=0;swimlaneFillColor=none;", centre=False)
    d.cells[0] = frame.cells[0].replace(f'id="{fid}"', 'id="frame"')
    print(export_png(d.save(FIG / "fig_1_4_1_screen_flow.drawio")))


if __name__ == "__main__":
    screen_flow()
