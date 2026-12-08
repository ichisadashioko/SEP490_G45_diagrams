"""Figures 1.3.2.1-1.3.2.7 Use case diagrams, one per actor (SSAWP-145).

Each diagram shows the use cases whose specification names the actor as a primary actor (section 2), plus the
use cases of "All authenticated user roles" for every signed-in role. Covers UC-01..UC-69 including UC-66..UC-68
(OVR-03/OVR-04) and UC-69 (class-setup proposal). No UC ids are drawn, only use case names (README.md, Diagram rules).
Layout and grouping as in the G81 sample: the actor on the left, the system boundary (with a
title band) on the right; inside it one summary use case (ellipse) per feature group of section 2, each linked by
a dashed line to a note that lists the group's use cases (names only, no UC ids) for this actor; external systems are
actors on the far right, linked to the note of the use cases they take part in.
"""
from pathlib import Path

from srsdraw import FILL_BLUE, Diagram, export_png

FIG = Path(__file__).resolve().parents[1] / "figures"

UC = {
    1: "Login", 2: "View Profile", 3: "Update Profile", 4: "Change Password", 5: "Logout",
    6: "View Student Profile", 7: "Create Student Record", 8: "Update Student Record", 9: "Import Student Records",
    10: "Link or Unlink Guardian to Student", 11: "Update Contact Information",
    12: "View Student Administrative History", 13: "Manage School Years", 14: "Manage Classes",
    15: "Assign Teacher", 16: "Assign Students to Class", 17: "View Class Roster", 18: "Manage Class Schedule",
    19: "View Child or Class Schedule", 20: "Manage School Calendar", 21: "Record Daily Attendance",
    22: "Edit Attendance Record", 23: "View Class Attendance", 24: "View Child Attendance",
    25: "Submit Leave or Absence Request", 26: "Review Routine Leave Request",
    27: "Approve or Reject Escalated Leave Request", 28: "Generate Attendance Summary",
    29: "Register Child for Lunch", 30: "Cancel Lunch Registration", 31: "View Child Lunch Calendar",
    32: "Manage Lunch Service Days", 33: "View Daily Meal List and Count", 34: "Adjust Lunch Registration",
    35: "Generate Lunch Service Summary", 36: "Submit Class Transfer Request", 37: "Review Class Transfer Request",
    38: "Approve or Reject Class Transfer Request", 39: "Apply Approved Class Transfer",
    40: "Submit School Document Request", 41: "Review School Document Request",
    42: "Issue Requested School Document", 43: "Track Administrative Request",
    44: "Cancel Pending Administrative Request", 45: "View Notifications", 46: "Mark Notifications as Read",
    47: "Publish School Announcement", 48: "View Role Dashboard", 49: "View Student and Class Reports",
    50: "View Attendance Reports", 51: "View Lunch Service Reports", 52: "View Administrative Request Reports",
    53: "Manage User Accounts", 54: "Manage Roles and Permissions",
    55: "Link User Account to Guardian or Staff Profile", 56: "Manage Reference Data",
    57: "Configure Notification Templates", 58: "View Audit Logs", 59: "Manage System Settings",
    60: "Reset User Password", 61: "Publish Class Feed Post", 62: "Interact with Class Feed",
    63: "Record Student Periodic Evaluation and Conduct Badges",
    64: "View Student Evaluation and Submit Parent Feedback", 65: "Track Official Announcement Acknowledgement",
    66: "Forgot and Reset Password", 67: "Request Parent Accounts", 68: "Review Account Requests",
    69: "Import Class Assignments",
}
COMMON = [2, 3, 4, 5, 45, 46, 48]  # "All authenticated user roles"

# Primary actors per use case, as written in the specifications (section 2); 27/11: actors of the team's
# version taken over in the restore review (group 4).
PRIMARY = {
    'Parent / Guardian': [6, 11, 19, 24, 25, 29, 30, 31, 36, 40, 42, 43, 44, 62, 64],
    'Teacher': [6, 17, 19, 21, 23, 26, 28, 33, 50, 61, 62, 63],
    'Office Staff': [6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 20, 22, 23, 28, 33, 35, 37, 39, 41, 42, 43, 47, 49, 50, 51, 52, 58, 59, 65, 67, 69],
    'Service Staff': [32, 33, 34, 35, 51],
    'School Board': [6, 12, 17, 23, 27, 28, 33, 35, 38, 43, 47, 49, 50, 51, 52, 58, 65],
    'System Administrator': [20, 32, 34, 49, 53, 54, 55, 56, 57, 58, 59, 60, 68],
}
FEATURE_ORDER = [1, 2, 3, 4, 5, 66, 6, 7, 8, 9, 10, 11, 12, 67, 13, 14, 15, 16, 17, 18, 19, 20, 69] + \
    list(range(21, 61)) + [68, 61, 62, 63, 64, 65]

GROUPS = [
    ("Authentication & Profile", [1, 2, 3, 4, 5, 66]),
    ("Student & Guardian Records", [6, 7, 8, 9, 10, 11, 12, 67]),
    ("School Year, Class & Schedule", [13, 14, 15, 16, 17, 18, 19, 20, 69]),
    ("Attendance & Leave", list(range(21, 29))),
    ("School Lunch Service", list(range(29, 36))),
    ("Administrative Requests & Documents", list(range(36, 45))),
    ("Notifications & Announcements", [45, 46, 47]),
    ("Dashboards & Reports", [48, 49, 50, 51, 52]),
    ("System Administration & Audit", [53, 54, 55, 56, 57, 58, 59, 60, 68]),
    ("Home-School Communication", [61, 62, 63, 64, 65]),
]
EXTERNAL = {66: "Email Service", 53: "Email Service", 68: "Email Service"}
EW, EH, NW, LINE, GAP = 230, 60, 330, 16, 26


def label(n):
    return UC[n]


def draw(actor, ucs, out, site):
    ucs = set(ucs)
    groups = [(g, [n for n in members if n in ucs]) for g, members in GROUPS]
    groups = [(g, ns) for g, ns in groups if ns]
    d = Diagram()
    bx0, by0, band = 360, 20, 40
    ex, nx = bx0 + 40, bx0 + 40 + EW + 50          # ellipse left, note left
    bw = nx + NW + 30 - bx0
    rows, y = [], by0 + band + 24
    for g, ns in groups:
        nh = 14 + LINE * len(ns)
        rh = max(EH, nh)
        rows.append((g, ns, y, rh, nh))
        y += rh + GAP
    bh = y - by0 - GAP + 24
    d.vertex(bx0, by0, bw, bh, site, "swimlane;startSize=40;fontStyle=1;rounded=0;swimlaneFillColor=none;",
             centre=False)
    a = d.actor(190, by0 + bh / 2, actor, side="left")
    # The external actor stands level with the notes it is linked to, so its line never crosses its label.
    linked = [y0 + rh / 2 for g, ns, y0, rh, nh in rows if any(n in EXTERNAL for n in ns)]
    ext_y = sum(linked) / len(linked) if linked else None
    ext = None
    for g, ns, y0, rh, nh in rows:
        cy = y0 + rh / 2
        u = d.usecase(ex + EW / 2, cy, g, w=EW, h=EH)
        note = d.vertex(nx, cy - nh / 2, NW, nh, "<br>".join(label(n) for n in sorted(ns, key=FEATURE_ORDER.index)),
                        "shape=note;size=14;align=left;verticalAlign=middle;spacingLeft=8;fontSize=11;"
                        "whiteSpace=nowrap;", centre=False, fill=FILL_BLUE)
        d.edge(a, u, exit=(1, 0.5), entry=(0, 0.5), arrow="none", straight=True)
        d.edge(u, note, exit=(1, 0.5), entry=(0, 0.5), arrow="none", straight=True, dashed=True)
        if any(n in EXTERNAL for n in ns):
            if ext is None:
                ext = d.actor(bx0 + bw + 130, ext_y, "Email Service")
            d.edge(note, ext, exit=(1, 0.5), entry=(0, 0.5), arrow="none", straight=True)
    print(export_png(d.save(FIG / out)))


if __name__ == "__main__":
    draw("Guest", [1, 66], "fig_1_3_2_1_uc_guest.drawio", "SAWP - Public Site")
    for role, out, site in [("Parent / Guardian", "fig_1_3_2_2_uc_parent.drawio", "SAWP - Client Site"),
                            ("Teacher", "fig_1_3_2_3_uc_teacher.drawio", "SAWP - Administration Site"),
                            ("Office Staff", "fig_1_3_2_4_uc_office_staff.drawio", "SAWP - Administration Site"),
                            ("Service Staff", "fig_1_3_2_5_uc_service_staff.drawio", "SAWP - Administration Site"),
                            ("School Board", "fig_1_3_2_6_uc_school_board.drawio", "SAWP - Administration Site"),
                            ("System Administrator", "fig_1_3_2_7_uc_system_admin.drawio",
                             "SAWP - Administration Site")]:
        draw(role, PRIMARY[role] + COMMON, out, site)
