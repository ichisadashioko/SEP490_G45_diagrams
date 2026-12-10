"""Figure 1.2.5.1 Administrative Requests: Class Transfer & Document Issuance Workflow (redrawn 09/12/2026).

Drawn from UC-36 to UC-44 and the app's request statuses (Submitted, Need More Info, Under Review, Approved,
Rejected, Completed):
- the Parent submits a class transfer (same grade, target class with room) or a document request (UC-36, UC-40);
- Office Staff review it (UC-37, UC-41): send it back for more information (the Parent updates and resubmits,
  UC-36 A1), reject it with a reason, issue a routine document directly (UC-42), or endorse it to the School Board
  when the class transfer or the document needs its approval;
- the School Board approves or rejects (UC-38); an approved class transfer is executed by Office Staff, which
  re-checks the capacity, closes the old class assignment and creates the new one (UC-39); an approved document is
  released with the signed file;
- the Parent is notified of every result and sees the history of the request (UC-43).
The System Administrator takes no part (OVR-19). No requirement ids inside shapes.
"""
from pathlib import Path

from srsdraw import Diagram, export_png

OUT = Path(__file__).resolve().parents[1] / "figures" / "fig_1_2_5_1_admin_requests_workflow.drawio"

L_PA, L_PF, L_OS, L_SB = (0, 340), (340, 700), (700, 1000), (1000, 1280)
PA, PF, OS, SB = (sum(l) / 2 for l in (L_PA, L_PF, L_OS, L_SB))
TOP, BOTTOM = 40, 1340

d = Diagram()
d.heading(0, 4, L_SB[1], "Administrative Requests: Class Transfer & Document Issuance Workflow")
for (x0, x1), name in ((L_PA, "Parent"), (L_PF, "SAWP Platform"), (L_OS, "Office Staff"), (L_SB, "School Board")):
    d.lane(x0, x1, TOP, BOTTOM, name)

start = d.start(PA, 100)
fill = d.act(PA, 180, "Choose Class Transfer or<br>Document Request<br>and Fill In the Form", w=230, h=64)
valid = d.dec(PF, 270, "Request<br>Valid?", w=170, h=80)
fix = d.act(PA, 270, "Correct the Request", w=200, h=48)
save = d.act(PF, 390, "Save as Submitted &<br>Notify Office Staff", w=230, h=52)
review = d.act(OS, 490, "Review the Request", w=200, h=48)
dec_a = d.dec(OS, 590, "Information<br>Complete?", w=180, h=80)
need = d.act(PF, 590, "Set Need More Info &<br>Ask the Parent to Update", w=250, h=52)
update = d.act(PA, 590, "Update the Request<br>& Resubmit", w=200, h=52)
dec_b = d.dec(OS, 700, "Accept the<br>Request?", w=180, h=80)
rej = d.act(PF, 700, "Set Rejected with Reason &<br>Notify the Parent", w=250, h=52)
note_r = d.act(PA, 700, "Receive the<br>Rejection Notice", w=200, h=52)
end_r = d.end(PA, 780)
dec_c = d.dec(OS, 810, "School Board<br>Approval Needed?", w=200, h=80)
decide = d.act(SB, 810, "Decide the Endorsed<br>Request", w=210, h=52)
dec_sb = d.dec(SB, 910, "Approved?", w=150, h=76)
rej2 = d.act(PF, 910, "Set Rejected with Reason &<br>Notify the Parent", w=250, h=52)
note_r2 = d.act(PA, 910, "Receive the<br>Rejection Notice", w=200, h=52)
end_r2 = d.end(PA, 990)
issue = d.act(OS, 970, "Issue the Routine Document<br>with the Stamped File", w=230, h=52)
execute = d.act(OS, 1090, "Execute the Class Transfer or<br>Release the Signed Document", w=250, h=52)
done = d.act(PF, 1180, "Re-Check Capacity, Apply the<br>Result & Mark Completed", w=250, h=52)
note_c = d.act(PA, 1180, "Receive the Result<br>& Download the Document", w=220, h=52)
end_c = d.end(PA, 1270)

d.edge(start, fill, exit="bottom", entry="top")
d.edge(fill, valid, exit="right", entry="top", points=[(PF, 180)])
d.edge(valid, fix, exit="left", entry="right")
d.text(PF - 100, 252, "No", w=24)
d.edge(fix, fill, exit="top", entry="bottom")
d.edge(valid, save, exit="bottom", entry="top")
d.text(PF + 10, 335, "Yes", w=26)
d.edge(save, review, exit="right", entry="top", points=[(OS, 390)])
d.edge(review, dec_a, exit="bottom", entry="top")
d.edge(dec_a, need, exit="left", entry="right")
d.text(OS - 112, 572, "No", w=24)
d.edge(need, update, exit="left", entry="right")
d.edge(update, fill, exit="left", entry="left", points=[(16, 590), (16, 180)])
d.edge(dec_a, dec_b, exit="bottom", entry="top")
d.text(OS + 10, 645, "Yes", w=26)
d.edge(dec_b, rej, exit="left", entry="right")
d.text(OS - 112, 682, "No", w=24)
d.edge(rej, note_r, exit="left", entry="right")
d.edge(note_r, end_r, exit="bottom", entry="top")
d.edge(dec_b, dec_c, exit="bottom", entry="top")
d.text(OS + 10, 755, "Yes", w=26)
d.edge(dec_c, decide, exit="right", entry="left")
d.text(OS + 125, 792, "Yes", w=26)
d.edge(dec_c, issue, exit="bottom", entry="top")
d.text(OS + 14, 880, "No", w=24)
d.edge(decide, dec_sb, exit="bottom", entry="top")
d.edge(dec_sb, rej2, exit="left", entry="right")
d.text(SB - 100, 892, "No", w=24)
d.edge(rej2, note_r2, exit="left", entry="right")
d.edge(note_r2, end_r2, exit="bottom", entry="top")
d.edge(dec_sb, execute, exit="bottom", entry="right", points=[(SB, 1090)])
d.text(SB + 12, 975, "Yes", w=26)
d.edge(issue, done, exit="left", entry="top", points=[(PF, 970)])
d.edge(execute, done, exit="bottom", entry="right", points=[(OS, 1180)])
d.edge(done, note_c, exit="left", entry="right")
d.edge(note_c, end_c, exit="bottom", entry="top")

if __name__ == "__main__":
    print(export_png(d.save(OUT)))
