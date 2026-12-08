"""Figures 1.4.1.1 / 1.4.1.2 Screen Flow for the Administration Site and the Client Site (SSAWP-146).

Format of the G81 sample SRS: one figure per site inside a titled frame; screens are rounded boxes; the
Login screen leads to each role's dashboard (edge named after the portal), and each screen links to the screens it
opens. Black and white (README.md, Diagram rules). Every screen of 1.4.3 appears, and no removed one: email-link recovery
(Forgot Password -> Set New Password, Confirm Email Change; OVR-03, OVR-05) replaces "Verify OTP Gmail"; no parent
link request screens (OVR-02); account requests (OVR-04); class import and Draft review (class-setup proposal).
"""
from pathlib import Path

from srsdraw import Diagram, export_png

FIG = Path(__file__).resolve().parents[1] / "figures"
BW, BH, ROW = 190, 44, 62          # box size, row pitch
CX1, CX2 = 250, 490                # child / grandchild column offsets inside a cluster


def cluster(d, x, y, dash, children):
    """Dashboard at (x, y) top-left; children in a column to its right, grandchildren to their right.
    Returns (dashboard id, dashboard centre x, cluster bottom y)."""
    did = d.box(x + BW / 2, y + BH / 2, dash, w=BW, h=BH, bold=True)
    row = 0
    trunk_x = x + BW + (CX1 - BW) / 2
    for name, grand in children:
        cy = y + BH / 2 + row * ROW
        cid = d.box(x + CX1 + BW / 2, cy, name, w=BW, h=BH)
        d.edge(did, cid, exit=(1, 0.5), entry="left", points=[(trunk_x, y + BH / 2), (trunk_x, cy)])
        gtrunk = x + CX1 + BW + (CX2 - CX1 - BW) / 2
        for k, g in enumerate(grand):
            gy = cy + k * ROW
            gid = d.box(x + CX2 + BW / 2, gy, g, w=BW, h=BH)
            d.edge(cid, gid, exit=(1, 0.5), entry="left", points=[(gtrunk, cy), (gtrunk, gy)])
        row += max(1, len(grand))
    return did, x + BW / 2, y + row * ROW


def public_row(d, y, x0):
    """Landing -> Login -> Forgot Password -> (email link) Set New Password -> Login; Confirm Email Change."""
    landing = d.box(x0 + 95, y, "Public Landing Page", w=BW)
    login = d.box(x0 + 420, y, "Login", w=170, h=50, bold=True)
    forgot = d.box(x0 + 760, y, "Forgot Password", w=BW)
    setpw = d.box(x0 + 1060, y, "Set New Password", w=BW)
    confirm = d.box(x0 + 1400, y, "Confirm Email Change", w=210)
    d.edge(landing, login, exit="right", entry="left")
    d.text(x0 + 258, y - 12, "Sign in", w=50)
    d.edge(login, forgot, exit="right", entry="left")
    d.text(x0 + 590, y - 12, "Forgot password?", w=100)
    d.edge(forgot, setpw, exit="right", entry="left")
    d.text(x0 + 910, y - 12, "Email link", w=64)
    d.edge(setpw, login, exit="bottom", entry=(0.75, 1), points=[(x0 + 1060, y + 50), (x0 + 420 - 85 + 127, y + 50)])
    d.text(x0 + 760, y + 40, "Password set", w=80)
    d.text(x0 + 1400, y - 52, "Email link", w=64)
    d.edge((x0 + 1400, y - 40), confirm, entry="top")
    d.edge(confirm, login, exit="bottom", entry=(0.92, 1), points=[(x0 + 1400, y + 75), (x0 + 420 - 85 + 156, y + 75)])
    d.text(x0 + 1100, y + 65, "Email confirmed", w=96)
    return login, x0 + 420


def link_up(d, login, login_x, login_top, fx, dash, dash_x, dash_bottom, gap_y, name):
    d.edge(login, dash, exit=(fx, 0), entry="bottom", points=[(login_x - 85 + 170 * fx, gap_y), (dash_x, gap_y)])
    d.text(dash_x + 8 + len(name) * 3.2, dash_bottom + 14, name, w=len(name) * 6.4)


def link_down(d, login, login_x, fx, dash, dash_x, dash_top, gap_y, name):
    d.edge(login, dash, exit=(fx, 1), entry="top", points=[(login_x - 85 + 170 * fx, gap_y), (dash_x, gap_y)])
    d.text(dash_x + 8 + len(name) * 3.2, dash_top - 14, name, w=len(name) * 6.4)


def admin_site():
    d = Diagram()
    X = [40, 830, 1620]
    top = 80
    os_id, os_x, os_b = cluster(d, X[0], top, "Office Staff Dashboard", [
        ("Class Management", ["Class Assignment", "Import Class Assignments", "Draft School Year Review",
                              "Classroom Information Detail"]),
        ("Student Profile", ["Guardians Without Account"]),
        ("My Account Requests", []), ("Processed Applications", [])])
    te_id, te_x, te_b = cluster(d, X[1], top, "Teacher Dashboard", [
        ("Classroom Management", ["Weekly Schedule", "Student Profile", "Lunch Meal Registrations",
                                  "Absent Requests"]),
        ("Weekly Timetable", [])])
    sb_id, sb_x, sb_b = cluster(d, X[2], top, "School Board Dashboard", [
        ("Staff List", []), ("Requests / Admin Management", [])])
    pub_y = max(os_b, te_b, sb_b) + 150
    login, lx = public_row(d, pub_y, 120)
    bot = pub_y + 200
    ad_id, ad_x, ad_b = cluster(d, X[0], bot, "Admin Dashboard", [
        ("User Account Management", ["Account Configurations", "View User Data", "Password Reset"]),
        ("Account Requests (review)", []), ("Auth Status Permissions", [])])
    ss_id, ss_x, ss_b = cluster(d, X[1], bot, "Service Staff Dashboard", [
        ("Lunch Meal Management", ["Lunch Report", "Menu Configurations"])])
    ltop, lbot = pub_y - 25, pub_y + 25
    link_up(d, login, lx, ltop, 0.25, os_id, os_x, top + BH, pub_y - 110, "Office Staff Portal")
    link_up(d, login, lx, ltop, 0.5, te_id, te_x, top + BH, pub_y - 90, "Teacher Portal")
    link_up(d, login, lx, ltop, 0.75, sb_id, sb_x, top + BH, pub_y - 70, "School Board Portal")
    link_down(d, login, lx, 0.12, ad_id, ad_x, bot, pub_y + 150, "Admin Portal")
    link_down(d, login, lx, 0.4, ss_id, ss_x, bot, pub_y + 130, "Service Staff Portal")
    bottom = max(ad_b, ss_b) + 40
    d.cells.insert(0, "")  # frame goes first so it is drawn behind
    frame = Diagram()
    fid = frame.vertex(0, 0, X[2] + CX2 + BW + 60, bottom, "Administration Site",
                       "swimlane;startSize=30;fontStyle=1;rounded=0;swimlaneFillColor=none;", centre=False)
    d.cells[0] = frame.cells[0].replace(f'id="{fid}"', 'id="frame"')
    print(export_png(d.save(FIG / "fig_1_4_1_1_screen_flow_admin.drawio")))


def client_site():
    d = Diagram()
    top = 80
    pa_id, pa_x, pa_b = cluster(d, 330, top, "Parent Dashboard", [
        ("Children's Profile", []), ("Weekly Timetable", ["Classroom Information Detail"]),
        ("Requests", []), ("Service Registrations", [])])
    pub_y = pa_b + 150
    login, lx = public_row(d, pub_y, 120)
    link_up(d, login, lx, pub_y - 25, 0.5, pa_id, pa_x, top + BH, pub_y - 90, "Parent Portal")
    frame = Diagram()
    fid = frame.vertex(0, 0, 1700, pub_y + 150, "Client Site",
                       "swimlane;startSize=30;fontStyle=1;rounded=0;swimlaneFillColor=none;", centre=False)
    d.cells.insert(0, frame.cells[0].replace(f'id="{fid}"', 'id="frame"'))
    print(export_png(d.save(FIG / "fig_1_4_1_2_screen_flow_client.drawio")))


if __name__ == "__main__":
    admin_site()
    client_site()
