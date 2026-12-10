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

Lines (organised 09/12/2026, user: "organize screen flow diagram lines"): every line is straight or has the fewest turns.
- Each dashboard is a tall box beside its screens, as high as its portal's screen columns, so every dashboard-to-screen
  line is one straight horizontal arrow (no turns, no shared segment, nothing crossed).
- The Login Page stands in the middle column, under the Teacher portal and above the Service Staff portal: those two
  links are straight vertical lines. The links to the left portals (Office Staff, Admin) leave the Login Page on its
  left part and the links to the right portals (School Board, Parent) on its right part, each with two turns, so the
  left and the right links never meet.
- The password recovery screens are on the right of the Login Page and return to it below the row; Confirm Email Change
  is on its left and returns to it with one straight arrow.
"""
from pathlib import Path

from srsdraw import Diagram, export_png

FIG = Path(__file__).resolve().parents[1] / "figures"
BW, BH = 210, 56                   # screen box size
ROW = 84                           # vertical distance between two rows of boxes
GAP = 120                          # horizontal gap between the columns of a portal
PORTAL_WIDTH = 3 * BW + 2 * GAP    # a portal is a grid of three columns: screens, dashboard, screens


def portal(d, x, y, dash_name, left, right, fill):
    """One portal as a grid: the dashboard in the middle column, its screens in the columns left and right of it.

    left / right: lists of (screen name, screen opened from it or None). A screen opened from another one is drawn
    right below it and joined to it. (x, y) is the top-left corner of the grid.
    The dashboard is as tall as the screen columns, so each screen gets one straight horizontal line from it.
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
    grid_height = (row_count - 1) * ROW + BH
    dash_top = y
    dash_bottom = y + grid_height
    dash_id = d.box(dash_x, y + grid_height / 2, dash_name, w=BW, h=grid_height, bold=True, fill=fill)

    # side: -1 for the left column, +1 for the right column.
    for side, column_x, screens in [(-1, left_x, left), (1, right_x, right)]:
        if side < 0:
            exit_x = 0      # the dashboard's left side
            entry = "right"
        else:
            exit_x = 1      # the dashboard's right side
            entry = "left"
        row = 0
        for name, opened in screens:
            screen_y = y + BH / 2 + row * ROW
            screen_id = d.box(column_x, screen_y, name, w=BW, h=BH, fill=fill)
            # The line leaves the dashboard at the height of the screen's centre: one straight segment
            exit_y = (screen_y - dash_top) / grid_height
            d.edge(dash_id, screen_id, exit=(exit_x, exit_y), entry=entry, straight=True)
            row += 1
            if opened:
                opened_id = d.box(column_x, y + BH / 2 + row * ROW, opened, w=BW, h=BH, fill=fill)
                d.edge(screen_id, opened_id, exit="bottom", entry="top")
                row += 1
    return dash_id, dash_x, dash_top, dash_bottom, dash_bottom


LOGIN_W = 170                      # width of the Login Page box
LOGIN_LEFT_EXIT = 0.3              # where the links to the left portals leave the Login Page (0 = its left edge)
LOGIN_TEMP_EXIT = 0.12             # where the line to Change Temporary Password leaves the Login Page's bottom edge
LOGIN_RIGHT_EXIT = 0.8             # where the links to the right portals leave it
PASSWORD_SET_ENTRY = 0.95          # where the "Password set" line comes back into the Login Page's bottom edge


def public_row(d, y, login_x):
    """The screens every role shares, in one row centred on the Login Page at login_x.

    Right of it: Forgot Password -> Request Reset Link -> (email link) Set New Password, which returns to the Login
    Page below the row. Left of it: Confirm Email Change (opened from an email link), which returns to it straight.
    """
    login = d.box(login_x, y, "Login Page", w=LOGIN_W, h=BH, bold=True)
    forgot_x = login_x + 330
    request_x = login_x + 630
    setpw_x = login_x + 930
    confirm_x = login_x - 330
    forgot = d.box(forgot_x, y, "Forgot Password", w=BW, h=BH)
    request = d.box(request_x, y, "Request Reset Link", w=BW, h=BH)
    setpw = d.box(setpw_x, y, "Set New Password", w=BW, h=BH)
    confirm = d.box(confirm_x, y, "Confirm Email Change", w=BW, h=BH)
    d.edge(login, forgot, exit="right", entry="left")
    d.text((login_x + LOGIN_W / 2 + forgot_x - BW / 2) / 2, y - 12, "Forgot password?", w=100)
    d.edge(forgot, request, exit="right", entry="left")
    d.text((forgot_x + request_x) / 2, y - 12, "Enter email", w=64)
    d.edge(request, setpw, exit="right", entry="left")
    d.text((request_x + setpw_x) / 2, y - 12, "Email link", w=64)
    # Set New Password back to the Login Page, below the row
    return_y = y + 50
    entry_x = login_x - LOGIN_W / 2 + LOGIN_W * PASSWORD_SET_ENTRY
    d.edge(setpw, login, exit="bottom", entry=(PASSWORD_SET_ENTRY, 1), points=[(setpw_x, return_y), (entry_x, return_y)])
    d.text((forgot_x + request_x) / 2, return_y + 12, "Password set", w=80)
    # Confirm Email Change: opened from an email link (from the left), returns straight to the Login Page
    link_start_x = confirm_x - BW / 2 - 70
    d.edge((link_start_x, y), confirm, entry="left")
    d.text(link_start_x + 35, y - 12, "Email link", w=64)
    d.edge(confirm, login, exit="right", entry="left")
    d.text((confirm_x + BW / 2 + login_x - LOGIN_W / 2) / 2, y - 12, "Email confirmed", w=96)
    return login


def portal_label(d, dash_x, y, name):
    """The name of the link from the Login Page, just right of the line where it meets the dashboard."""
    width = len(name) * 6.4
    d.text(dash_x + 8 + width / 2, y, name, w=width)


def link_straight(d, login, dash, dash_x, upward, label_y, name):
    """A portal straight above (upward) or below the Login Page: one vertical line."""
    if upward:
        d.edge(login, dash, exit="top", entry="bottom", straight=True)
    else:
        d.edge(login, dash, exit="bottom", entry="top", straight=True)
    portal_label(d, dash_x, label_y, name)


def link_turning(d, login, login_x, exit_fraction, dash, dash_x, upward, turn_y, label_y, name):
    """A portal to the left or right: up (or down) from the Login Page to turn_y, across to the dashboard, into it."""
    start_x = login_x - LOGIN_W / 2 + LOGIN_W * exit_fraction
    if upward:
        d.edge(login, dash, exit=(exit_fraction, 0), entry="bottom", points=[(start_x, turn_y), (dash_x, turn_y)])
    else:
        d.edge(login, dash, exit=(exit_fraction, 1), entry="top", points=[(start_x, turn_y), (dash_x, turn_y)])
    portal_label(d, dash_x, label_y, name)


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
        ("Student Records", "Student History"), ("School Notices", None), ("Classes & Placement", None),
        # The four lunch screens, read only (as built; the lunch summary and reports name Office Staff).
        ("Daily Summary & Lock Meals", None), ("Meal Recipient List", None), ("Change Log", None),
        ("Lunch Report", None)], [
        ("Parent Accounts", None), ("Administrative Requests", None), ("Attendance Tracking", None),
        ("School Calendar & Rescheduled", None), ("System Logs", None),
        ("Class Contact Book", None),  # OVR-44: read only
        ("Profile", None)], FILL_OFFICE_STAFF)
    te_id, te_x, te_top, te_bottom, te_end = portal(d, X[1], top, "Teacher Dashboard", [
        ("Homeroom Class", "Student History"), ("Class Boarding", None), ("Attendance Report", None)], [
        ("Leave Request Approval", None), ("Class Contact Book", None), ("Profile", None)], FILL_TEACHER)
    sb_id, sb_x, sb_top, sb_bottom, sb_end = portal(d, X[2], top, "School Board Dashboard", [
        ("Student Records", "Student History"),  # read only (as built)
        ("Classes & Placement", None), ("School-level Request Approval", None),
        ("Leave Request Approval", None), ("Attendance Tracking", None)], [
        ("Daily Summary & Lock Meals", None), ("Meal Recipient List", None), ("Change Log", None),
        ("Lunch Report", None), ("School Notices", None), ("System Logs", None), ("Staff List", None),  # OVR-35
        ("Class Contact Book", None),  # OVR-44: read only
        ("Profile", None)], FILL_SCHOOL_BOARD)
    # Middle row: the screens every role shares, the Login Page under the Teacher dashboard.
    pub_y = max(os_end, te_end, sb_end) + 150
    login = public_row(d, pub_y, te_x)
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
    # Login Page to each dashboard: the middle portals straight up and down, the others with two turns; the left links
    # leave the Login Page on its left part, the right links on its right part, so no two links meet.
    up_turn_y = pub_y - 80
    down_turn_y = pub_y + 110
    admin_turn_y = pub_y + 160          # below Change Temporary Password
    link_straight(d, login, te_id, te_x, True, te_bottom + 14, "Teacher Portal")
    link_turning(d, login, te_x, LOGIN_LEFT_EXIT, os_id, os_x, True, up_turn_y, os_bottom + 14, "Office Staff Portal")
    link_turning(d, login, te_x, LOGIN_RIGHT_EXIT, sb_id, sb_x, True, up_turn_y, sb_bottom + 14, "School Board Portal")
    link_straight(d, login, ss_id, ss_x, False, ss_top - 14, "Service Staff Portal")
    link_turning(d, login, te_x, LOGIN_LEFT_EXIT, ad_id, ad_x, False, admin_turn_y, ad_top - 14, "Admin Portal")
    # OVR-40: a System Administrator who still has the operator's temporary password (BR-80) changes it first. The box
    # stands under Confirm Email Change; its line leaves the Login Page left of the Admin link and enters the Admin
    # Dashboard left of it, so the two lines never meet.
    temp_x = te_x - 330
    temp_y = pub_y + 100
    temp = d.box(temp_x, temp_y, "Change Temporary Password", w=BW, h=BH, fill=FILL_ADMIN)
    temp_start_x = te_x - LOGIN_W / 2 + LOGIN_W * LOGIN_TEMP_EXIT
    d.edge(login, temp, exit=(LOGIN_TEMP_EXIT, 1), entry="right", points=[(temp_start_x, temp_y)])
    d.text((temp_x + BW / 2 + temp_start_x) / 2, temp_y - 12, "Temporary password", w=110)
    dashboard_entry_x = ad_x - BW / 2 + 45
    d.edge(temp, ad_id, exit="left", entry=((dashboard_entry_x - (ad_x - BW / 2)) / BW, 0),
           points=[(dashboard_entry_x, temp_y)])
    link_turning(d, login, te_x, LOGIN_RIGHT_EXIT, pa_id, pa_x, False, down_turn_y, pa_top - 14, "Parent Portal")
    bottom = max(ad_end, ss_end, pa_end) + 40
    d.cells.insert(0, "")  # the frame goes first so it is drawn behind
    frame = Diagram()
    fid = frame.vertex(0, 0, X[2] + PORTAL_WIDTH + 40, bottom, "SAWP Screen Flow",
                       "swimlane;startSize=30;fontStyle=1;rounded=0;swimlaneFillColor=none;", centre=False)
    d.cells[0] = frame.cells[0].replace(f'id="{fid}"', 'id="frame"')
    print(export_png(d.save(FIG / "fig_1_4_1_screen_flow.drawio")))


if __name__ == "__main__":
    screen_flow()
