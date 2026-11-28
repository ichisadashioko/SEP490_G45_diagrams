"""Figure 1.2.1.1 Student Profile & Parent Account Workflow.

Title changed by the 27/11 quick fix (../../report3_srs_quickfix): section 1.2.1 is split
into 1.2.1 (this workflow) and 1.2.2 (class setup, Figure 1.2.2.1), so "Class Management" left this title.

Original notes (SSAWP-143):

Redrawn for OVR-02 and OVR-04: Parents no longer send child link requests; the school links every guardian.
Office Staff link guardian records to students (UC-10) and request Parent accounts (UC-67); the System
Administrator reviews the request (UC-68); approved accounts are created already linked to the guardian record
and activated by the Parent through the emailed link (UC-66 A3).

Class placement follows the class-setup proposal: the classes of the new school year are set up by file import
into a Draft year, reviewed and activated (detailed in Figure 1.2.2.1). Students must exist first, so the
student-profile steps come before class setup. The account branch ends either at the Parent's dashboard or with
a closed row, so a merge node joins those two ends before the join bar (a join waits for every incoming flow).
"""
from pathlib import Path

from srsdraw import Diagram, export_png

OUT = Path(__file__).resolve().parents[1] / "figures" / "fig_1_2_1_1_student_profile_workflow.drawio"

# Lanes (x ranges) and their centres
L_OS, L_PF, L_AD, L_PA, L_TE = (0, 300), (300, 630), (630, 860), (860, 1100), (1100, 1310)
OS, PF, AD, PA, TE = (sum(l) / 2 for l in (L_OS, L_PF, L_AD, L_PA, L_TE))
TOP, BOTTOM = 40, 1400
FORK_Y, JOIN_Y = 660, 1300

d = Diagram()
d.heading(0, 4, L_TE[1], "Student Profile & Parent Account Workflow")
for (x0, x1), name in ((L_OS, "Office Staff"), (L_PF, "SAWP Platform"), (L_AD, "System Administrator"),
                       (L_PA, "Parent"), (L_TE, "Teacher")):
    d.lane(x0, x1, TOP, BOTTOM, name)

start = d.start(OS, 100)
imp = d.act(OS, 170, "Import or Create Student Profiles<br>with Guardian Records", w=230, h=52)
dup = d.dec(PF, 170, "Duplicate Student<br>Identifier?", w=190, h=80)
resolve = d.act(OS, 270, "Resolve Duplicate &<br>Merge Profile Data", w=230, h=52)
m1 = d.merge(PF, 270)
save = d.act(PF, 345, "Save Profiles as Active<br>(guardian records, no accounts)", w=230, h=52)
setup = d.act(OS, 470, "Set Up and Review the Classes<br>of the Draft School Year", w=230, h=52)
publish = d.act(PF, 570, "Activate the School Year &<br>Publish Class Rosters", w=230, h=52)
d.bar(OS - 120, TE + 80, FORK_Y)

review = d.act(TE, 740, "Review Assigned Class<br>Roster & Student Profiles", w=180, h=52)
link = d.act(OS, 740, "Link Guardian Records<br>to Students", w=230, h=52)
request = d.act(OS, 830, "Request Parent Accounts for<br>Guardians Without Account", w=230, h=52)
check = d.act(PF, 830, "Check Request Rows &<br>Notify the Administrator", w=230, h=52)
decide = d.act(AD, 920, "Review the<br>Account Request", w=180, h=52)
approved = d.dec(AD, 1030, "Row<br>Approved?", w=140, h=76)
reject = d.act(PF, 1030, "Record Rejection Reason<br>& Notify Office Staff", w=230, h=52)
correct = d.act(OS, 930, "Correct Guardian Data<br>& Resubmit", w=230, h=52)
follow = d.dec(OS, 1030, "Resubmit<br>or Close?", w=150, h=76)
create = d.act(PF, 1130, "Create Parent Account Linked<br>to Guardian Record &<br>Send Activation Link",
               w=230, h=64)
activate = d.act(PA, 1130, "Activate Account via<br>Email Link & Set Password", w=210, h=52)
dash = d.act(PA, 1215, "Access Linked Child<br>Dashboard & Class Info", w=210, h=52)
m2 = d.merge(OS, 1255)
d.bar(OS - 120, TE + 80, JOIN_Y)
end = d.end(PF, 1355)

d.edge(start, imp, exit="bottom", entry="top")
d.edge(imp, dup, exit="right", entry="left")
d.edge(dup, resolve, exit="bottom", entry="top", points=[(PF, 222), (OS, 222)])
d.text(PF - 40, 212, "Yes")
d.edge(dup, m1, exit="right", entry="right", points=[(PF + 140, 170), (PF + 140, 270)])
d.text(PF + 124, 220, "No", w=24)
d.edge(resolve, m1, exit="right", entry="left")
d.edge(m1, save, exit="bottom", entry="top")
d.edge(save, setup, exit="bottom", entry="top", points=[(PF, 405), (OS, 405)])
d.edge(setup, publish, exit="bottom", entry="left", points=[(OS, 570)])
d.edge(publish, (PF, FORK_Y - 3), exit="bottom")
d.edge((OS, FORK_Y + 3), link, entry="top")
d.edge((TE, FORK_Y + 3), review, entry="top")
d.edge(link, request, exit="bottom", entry="top")
d.edge(request, check, exit="right", entry="left")
d.edge(check, decide, exit="right", entry="top", points=[(AD, 830)])
d.edge(decide, approved, exit="bottom", entry="top")
d.edge(approved, reject, exit="left", entry="right")
d.text(AD - 92, 1018, "No", w=24)
d.edge(reject, follow, exit="left", entry="right")
d.edge(follow, correct, exit="top", entry="bottom")
d.text(OS + 34, 980, "Resubmit", w=56)
d.edge(correct, request, exit="left", entry="left", points=[(16, 930), (16, 830)])
d.edge(follow, m2, exit="bottom", entry="top")
d.text(OS + 24, 1084, "Close", w=34)
d.edge(approved, create, exit="bottom", entry="top", points=[(AD, 1085), (PF, 1085)])
d.text(AD + 16, 1077, "Yes")
d.edge(create, activate, exit="right", entry="left")
d.edge(activate, dash, exit="bottom", entry="top")
d.edge(dash, m2, exit="bottom", entry="right", points=[(PA, 1255)])
d.edge(m2, (OS, JOIN_Y - 3), exit="bottom")
d.edge(review, (TE, JOIN_Y - 3), exit="bottom")
d.edge((PF, JOIN_Y + 3), end, entry="top")

if __name__ == "__main__":
    print(export_png(d.save(OUT)))
