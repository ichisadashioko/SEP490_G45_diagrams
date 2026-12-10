"""Figure 1.2.2.1 Class Setup for a New School Year by File Import.

Office Staff create the school year (Draft), import the students' class assignments from a school-provided
file (UC-69), review the Draft class by class (UC-14 A2) and activate it (UC-13). The school decides placement
outside SAWP (BR-70); nothing is shown to Teachers or Parents until activation (BR-72). The import is all or
nothing (OVR-13, BR-77): one refused row sends the whole file back to Office Staff, so the confirmation is of the
import, not of the valid rows.
"""
from pathlib import Path

from srsdraw import Diagram, export_png

OUT = Path(__file__).resolve().parents[1] / "figures" / "fig_1_2_2_1_class_setup_workflow.drawio"

L_OS, L_PF, L_TE = (0, 330), (330, 700), (700, 940)
OS, PF, TE = (sum(l) / 2 for l in (L_OS, L_PF, L_TE))
TOP, BOTTOM = 40, 1110

d = Diagram()
d.heading(0, 4, L_TE[1], "Class Setup for a New School Year by File Import")
for (x0, x1), name in ((L_OS, "Office Staff"), (L_PF, "SAWP Platform"), (L_TE, "Teacher")):
    d.lane(x0, x1, TOP, BOTTOM, name)

start = d.start(OS, 100)
year = d.act(OS, 170, "Create the School Year<br>(saved as Draft)", w=230, h=52)
imp = d.act(OS, 260, "Import the Class<br>Assignment File", w=230, h=52)
validate = d.act(PF, 260, "Validate Rows &<br>Show Preview", w=230, h=52)
valid = d.dec(PF, 360, "Rows<br>Valid?", w=140, h=76)
fix = d.act(OS, 360, "Fix the File", w=230, h=48)
confirm = d.act(OS, 480, "Confirm the Import", w=230, h=48)
draft = d.act(PF, 480, "Create Draft Classes &<br>Class Assignments", w=230, h=52)
review = d.act(OS, 580, "Review a Class &<br>Mark It Reviewed", w=230, h=52)
allrev = d.dec(OS, 690, "All Classes<br>Reviewed?", w=160, h=80)
activate = d.act(OS, 800, "Activate the School Year", w=230, h=48)
apply = d.act(PF, 800, "Make the Draft Classes Current<br>& Notify the Homeroom Teachers", w=250, h=52)
trev = d.act(TE, 910, "View the Assigned<br>Class Roster", w=190, h=52)
end = d.end(PF, 1010)

d.edge(start, year, exit="bottom", entry="top")
d.edge(year, imp, exit="bottom", entry="top")
d.edge(imp, validate, exit="right", entry="left")
d.edge(validate, valid, exit="bottom", entry="top")
d.edge(valid, fix, exit="left", entry="right")
d.text(PF - 110, 350, "No", w=24)
d.edge(fix, imp, exit="top", entry="bottom")
d.edge(valid, confirm, exit="bottom", entry="top", points=[(PF, 425), (OS, 425)])
d.text(PF + 18, 410, "Yes")
d.edge(confirm, draft, exit="right", entry="left")
d.edge(draft, review, exit="bottom", entry="top", points=[(PF, 535), (OS, 535)])
d.edge(review, allrev, exit="bottom", entry="top")
d.edge(allrev, review, exit="right", entry="right", points=[(OS + 150, 690), (OS + 150, 580)])
d.text(OS + 110, 678, "No", w=24)
d.edge(allrev, activate, exit="bottom", entry="top")
d.text(OS + 20, 752, "Yes")
d.edge(activate, apply, exit="right", entry="left")
d.edge(apply, trev, exit="right", entry="top", points=[(TE, 800)])
d.edge(trev, end, exit="bottom", entry="right", points=[(TE, 1010)])

if __name__ == "__main__":
    print(export_png(d.save(OUT)))
