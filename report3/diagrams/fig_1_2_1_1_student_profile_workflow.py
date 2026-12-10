"""Figure 1.2.1.1 Student Profile & Parent Account Workflow.

Title changed on 27/11/2026: section 1.2.1 is split
into 1.2.1 (this workflow) and 1.2.2 (class setup, Figure 1.2.2.1), so "Class Management" left this title.

Original notes (SSAWP-143):

Redrawn for OVR-02 and OVR-04: Parents no longer send child link requests; the school links every guardian.
Redrawn for OVR-25 (08/12/2026): Office Staff create Parent accounts directly (UC-67) after the automatic row
checks; there is no System Administrator lane and no approval. A row that fails a check goes back to Office
Staff, who correct the guardian data and create it again. Created accounts are linked to the guardian record
and activated by the Parent through the emailed link (UC-66 A3).

Redrawn for the decisions of 06/12 to 09/12/2026 (09/12/2026): a student is created or imported with the primary
guardian (OVR-15, OVR-11); an import has one explicit mode and is all or nothing, so a refused row sends the whole
file back to Office Staff (OVR-13, UC-09, BR-77), and there is no merge step; the student has no class until class
setup (OVR-18).

Redrawn again on 09/12/2026: the class-setup steps and the Teacher lane left this figure; class setup is drawn only
in Figure 1.2.2.1. Creating Parent accounts needs a guardian with a managed child, not a class, so it follows the
student save directly. The further contacts of a student (UC-10) are a separate task and are not drawn here.
"""
from pathlib import Path

from srsdraw import Diagram, export_png

OUT = Path(__file__).resolve().parents[1] / "figures" / "fig_1_2_1_1_student_profile_workflow.drawio"

# Lanes (x ranges) and their centres
L_OS, L_PF, L_PA = (0, 300), (300, 630), (630, 870)
OS, PF, PA = (sum(l) / 2 for l in (L_OS, L_PF, L_PA))
TOP, BOTTOM = 40, 950

d = Diagram()
d.heading(0, 4, L_PA[1], "Student Profile & Parent Account Workflow")
for (x0, x1), name in ((L_OS, "Office Staff"), (L_PF, "SAWP Platform"), (L_PA, "Parent")):
    d.lane(x0, x1, TOP, BOTTOM, name)

start = d.start(OS, 100)
imp = d.act(OS, 170, "Import a Student File", w=230, h=52)
check_in = d.act(PF, 170, "Check the Entries<br>(all rows or nothing)", w=230, h=52)
valid_in = d.dec(PF, 270, "All Rows<br>Valid?", w=150, h=76)
fix = d.act(OS, 270, "Fix the File", w=230, h=52)
save = d.act(PF, 380, "Save Students with<br>Primary Guardian", w=230, h=52)

create_req = d.act(OS, 480, "Create Parent Accounts for<br>Guardians Without Account", w=230, h=52)
check = d.act(PF, 480, "Check Each Row<br>(email, account, managed child)", w=230, h=52)
valid = d.dec(PF, 590, "Row<br>Valid?", w=140, h=76)
correct = d.act(OS, 590, "Correct Guardian Data", w=230, h=52)
create = d.act(PF, 710, "Create Parent Account Linked<br>to Guardian Record &<br>Send Activation Link",
               w=230, h=64)
activate = d.act(PA, 710, "Activate Account via<br>Email Link & Set Password", w=210, h=52)
dash = d.act(PA, 800, "Access Linked Child<br>Dashboard", w=210, h=52)
end = d.end(PA, 890)

d.edge(start, imp, exit="bottom", entry="top")
d.edge(imp, check_in, exit="right", entry="left")
d.edge(check_in, valid_in, exit="bottom", entry="top")
d.edge(valid_in, fix, exit="left", entry="right")
d.text(PF - 100, 252, "No", w=24)
d.edge(fix, imp, exit="top", entry="bottom")
d.edge(valid_in, save, exit="bottom", entry="top")
d.text(PF + 10, 330, "Yes")
d.edge(save, create_req, exit="left", entry="top", points=[(OS, 380)])
d.edge(create_req, check, exit="right", entry="left")
d.edge(check, valid, exit="bottom", entry="top")
d.edge(valid, correct, exit="left", entry="right")
d.text(PF - 104, 570, "No", w=24)
d.edge(correct, create_req, exit="top", entry="bottom")
d.edge(valid, create, exit="bottom", entry="top")
d.text(PF + 10, 640, "Yes")
d.edge(create, activate, exit="right", entry="left")
d.edge(activate, dash, exit="bottom", entry="top")
d.edge(dash, end, exit="bottom", entry="top")

if __name__ == "__main__":
    print(export_png(d.save(OUT)))
