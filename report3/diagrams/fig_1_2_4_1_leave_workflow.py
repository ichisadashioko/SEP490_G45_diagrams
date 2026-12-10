"""Figure 1.2.4.1 Student Leave Request and Attendance Sync Workflow (redrawn 09/12/2026 in the house style).

The team's figure (27/11/2026) is replaced by one drawn from the use cases UC-25, UC-26 and UC-27 and from the
app's request statuses (Submitted, Under Review, Need More Info, Approved, Rejected):
- the Parent submits the leave with dates, session, the keep-lunch option, reason and attachments; SAWP checks
  school days, overlaps and files (UC-25 step 3) and notifies the homeroom Teacher;
- a leave of up to 3 school days is decided by the Teacher; a longer one is endorsed by the Teacher and decided by
  the School Board (UC-26 A1, UC-27); a reviewer who lacks information sends the request back (Need More Info) and the
  Parent updates and resubmits (UC-25 A1); the School Board can return a request to the Teacher for clarification
  (UC-27 A1);
- an approved leave marks the days as Excused absence on the roster and cancels the lunch registrations before the
  cutoff unless the Parent kept the lunch (BR-74); the Parent can withdraw an approved leave before the cutoff,
  which restores the roster and the lunch (UC-25 A3).
The System Administrator takes no part (OVR-19). No requirement ids inside shapes.
"""
from pathlib import Path

from srsdraw import Diagram, export_png

OUT = Path(__file__).resolve().parents[1] / "figures" / "fig_1_2_4_1_leave_workflow.drawio"

# The Parent lane is 340 px wide, as in Figure 1.2.5.1, so the resubmit loop has room left of the form (user, 09/12/2026)
L_PA, L_PF, L_TE, L_SB = (0, 340), (340, 760), (760, 1040), (1040, 1320)
PA, PF, TE, SB = (sum(l) / 2 for l in (L_PA, L_PF, L_TE, L_SB))
TOP, BOTTOM = 40, 1560

d = Diagram()
d.heading(0, 4, L_SB[1], "Student Leave Request and Attendance Sync Workflow")
for (x0, x1), name in ((L_PA, "Parent"), (L_PF, "SAWP Platform"), (L_TE, "Teacher"), (L_SB, "School Board")):
    d.lane(x0, x1, TOP, BOTTOM, name)

# ---- Parent submits; SAWP checks and notifies the homeroom Teacher
start = d.start(PA, 100)
fill = d.act(PA, 180, "Fill In Dates, Session,<br>Keep-Lunch Option, Reason<br>and Attachments", w=240, h=64)
valid = d.dec(PF, 270, "Request<br>Valid?", w=170, h=80)
fix = d.act(PA, 270, "Correct the Request", w=200, h=48)
save = d.act(PF, 390, "Save as Submitted &<br>Notify the Homeroom Teacher", w=250, h=52)
days = d.dec(PF, 490, "More than 3<br>School Days?", w=190, h=80)

d.edge(start, fill, exit="bottom", entry="top")
d.edge(fill, valid, exit="right", entry="top", points=[(PF, 180)])
d.edge(valid, fix, exit="left", entry="right")
d.text(PF - 100, 252, "No", w=24)
# The corrected request goes straight up into the form; only the resubmit loop runs round the left (user, 09/12/2026)
d.edge(fix, fill, exit="top", entry="bottom")
d.edge(valid, save, exit="bottom", entry="top")
d.text(PF + 10, 335, "Yes", w=26)
d.edge(save, days, exit="bottom", entry="top")

# ---- Review by the Teacher (up to 3 days) or by the School Board (longer)
endorse = d.act(TE, 490, "Endorse & Forward<br>with Notes", w=190, h=52)
review = d.act(TE, 650, "Review the Request", w=190, h=48)
info_t = d.dec(TE, 760, "Information<br>Complete?", w=170, h=76)
dec_t = d.dec(TE, 880, "Teacher<br>Decision?", w=170, h=76)
review_b = d.act(SB, 490, "Review the Escalated<br>Request", w=210, h=52)
info_b = d.dec(SB, 570, "Information<br>Complete?", w=170, h=76)
dec_b = d.dec(SB, 980, "School Board<br>Decision?", w=180, h=80)

d.edge(days, endorse, exit="right", entry="left")
d.text(PF + 112, 474, "Yes", w=26)
d.edge(days, review, exit="bottom", entry="left", points=[(PF, 650)])
d.text(PF + 10, 580, "No", w=24)
d.edge(endorse, review_b, exit="right", entry="left")
d.edge(review, info_t, exit="bottom", entry="top")
d.edge(info_t, dec_t, exit="bottom", entry="top")
d.text(TE + 10, 825, "Yes", w=26)
d.edge(review_b, info_b, exit="bottom", entry="top")
d.edge(info_b, dec_b, exit="bottom", entry="top", points=[(SB, 940)])
d.text(SB + 10, 700, "Yes", w=26)
# The School Board returns an incomplete request to the Teacher (UC-27 A1)
d.edge(info_b, endorse, exit="left", entry="bottom", points=[(TE, 570)])
d.text(SB - 100, 552, "No", w=24)

# ---- Outcomes on the platform
need = d.act(PF, 760, "Set Need More Info &<br>Ask the Parent to Update", w=250, h=52)
update = d.act(PA, 760, "Update the Request<br>& Resubmit", w=200, h=52)
reject = d.act(PF, 880, "Set Rejected with Reason &<br>Notify the Parent", w=250, h=52)
note_r = d.act(PA, 880, "Receive the<br>Rejection Notice", w=200, h=52)
end_r = d.end(PA, 960)
join = d.merge(PF, 1070)
excuse = d.act(PF, 1150, "Mark Excused Absence<br>on the Class Roster", w=240, h=52)
lunch = d.act(PF, 1230, "Cancel Lunch Registrations<br>Before the Cutoff (Not if Kept)", w=250, h=52)
approved = d.act(PF, 1310, "Set Approved & Notify<br>the Parent and the Teacher", w=250, h=52)
note_a = d.act(PA, 1310, "Receive the<br>Approval Notice", w=200, h=52)
withdraw = d.dec(PA, 1400, "Withdraw Before<br>the Cutoff?", w=190, h=80)
restore = d.act(PF, 1400, "Restore Roster & Lunch,<br>Notify the Teacher", w=250, h=52)
end_a = d.end(PA, 1495)
end_w = d.end(PF, 1495)

d.edge(info_t, need, exit="left", entry="right")
d.text(TE - 100, 742, "No", w=24)
d.edge(need, update, exit="left", entry="right")
d.edge(update, fill, exit="left", entry="left", points=[(16, 760), (16, 180)])
d.edge(dec_t, reject, exit="left", entry="right")
d.text(TE - 112, 862, "Rejected", w=52)
d.edge(dec_b, reject, exit="left", entry="bottom", points=[(PF, 980)])
d.text(SB - 150, 962, "Rejected", w=52)
d.edge(reject, note_r, exit="left", entry="right")
d.edge(note_r, end_r, exit="bottom", entry="top")
d.edge(dec_t, join, exit="bottom", entry="right", points=[(TE, 1070)])
d.text(TE + 36, 945, "Approved", w=52)
d.edge(dec_b, join, exit="bottom", entry="right", points=[(SB, 1070)])
d.text(SB + 40, 1040, "Approved", w=52)
d.edge(join, excuse, exit="bottom", entry="top")
d.edge(excuse, lunch, exit="bottom", entry="top")
d.edge(lunch, approved, exit="bottom", entry="top")
d.edge(approved, note_a, exit="left", entry="right")
d.edge(note_a, withdraw, exit="bottom", entry="top")
d.edge(withdraw, restore, exit="right", entry="left")
d.text(PA + 120, 1382, "Yes", w=26)
d.edge(withdraw, end_a, exit="bottom", entry="top")
d.text(PA + 28, 1460, "No", w=24)
d.edge(restore, end_w, exit="bottom", entry="top")

if __name__ == "__main__":
    print(export_png(d.save(OUT)))
