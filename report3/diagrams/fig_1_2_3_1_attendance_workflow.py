"""Figure 1.2.3.1 Daily Attendance Tracking Workflow (SSAWP-144, SSAWP-155).

28/11/2026 (OVR-10, docs/private/srs_overrides.md; drafted 27/11 as proposal P1): the team's 27/11 attendance
flow merged with the contact note:
- From the team's figure: after saving the session, a fork bar starts the parallel branches; the lunch meal
  update has three outcomes (a Morning change to an excused absence before the kitchen cutoff cancels the meal,
  a change back to present or late before the cutoff restores it, anything else keeps the meal list) and the
  Service Staff receive the updated meal count; second flow: the Teacher asks Office Staff to re-take a locked
  sheet and Office Staff correct or fill in the attendance with a reason (UC-21, UC-22, UC-23 A3, BR-74).
- OVR-10 instead of the absence notice: SAWP never notifies the Parent, so there is no Parent lane, no absence notice
  and no retraction notice. For each unexcused absence the Teacher contacts the family outside SAWP and records a
  contact note; Office Staff review the unexcused absences without a contact note and follow them up with the
  homeroom Teacher (UC-23 A1, A2, BR-62).
Each branch that stops early ends in a flow final node. No requirement ids inside shapes.
"""
from pathlib import Path

from srsdraw import Diagram, export_png

OUT = Path(__file__).resolve().parents[1] / "figures" / "fig_1_2_3_1_attendance_workflow.drawio"

L_TE, L_PF, L_SS, L_OS = (0, 340), (340, 780), (780, 980), (980, 1260)
TE, PF, SS, OS = (sum(l) / 2 for l in (L_TE, L_PF, L_SS, L_OS))
TOP, BOTTOM = 40, 1280
FORK_Y = 340
BR = 140  # offset of the side meal branches from the platform lane centre

d = Diagram()
d.heading(0, 4, L_OS[1], "Daily Attendance Tracking Workflow")
for (x0, x1), name in ((L_TE, "Teacher"), (L_PF, "SAWP Platform"), (L_SS, "Service Staff"),
                       (L_OS, "Office Staff")):
    d.lane(x0, x1, TOP, BOTTOM, name)

# ---- Flow 1: record a session, then meal update, contact note and Office Staff follow-up in parallel
start = d.start(TE, 100)
verify = d.act(TE, 170, "Check Who Is Present<br>in Class", w=200, h=52)
record = d.act(TE, 260, "Record Attendance<br>for the Session", w=200, h=52)
save = d.act(PF, 260, "Save the Session's<br>Attendance Records", w=220, h=52)
d.bar(TE - 60, OS + 60, FORK_Y)

d.edge(start, verify, exit="bottom", entry="top")
d.edge(verify, record, exit="bottom", entry="top")
d.edge(record, save, exit="right", entry="left")
d.edge(save, (PF, FORK_Y - 3), exit="bottom")

# Lunch meal update (platform) and the updated meal count (Service Staff)
meal = d.dec(PF, 430, "Morning Status<br>Changed?", w=170, h=80)
cancel = d.act(PF - BR, 550, "Cancel the<br>Lunch Meal", w=130, h=52)
restore = d.act(PF, 550, "Restore the<br>Lunch Meal", w=130, h=52)
keep = d.act(PF + BR, 550, "Keep the Current<br>Meal List", w=130, h=52)
m1 = d.merge(PF, 640)
headcount = d.act(SS, 710, "Receive the Updated<br>Daily Meal Count", w=180, h=52)
ff1 = d.flow_final(SS, 790)

d.edge((PF, FORK_Y + 3), meal, entry="top")
d.edge(meal, cancel, exit="left", entry="top", points=[(PF - BR, 430)])
d.text(PF - 118, 418, "Excused", w=56)
d.edge(meal, restore, exit="bottom", entry="top")
d.text(PF + 36, 494, "Restored", w=60)
d.edge(meal, keep, exit="right", entry="top", points=[(PF + BR, 430)])
d.text(PF + 116, 418, "Other", w=40)
d.edge(cancel, m1, exit="bottom", entry="left", points=[(PF - BR, 640)])
d.edge(restore, m1, exit="bottom", entry="top")
d.edge(keep, m1, exit="bottom", entry="right", points=[(PF + BR, 640)])
d.edge(m1, headcount, exit="bottom", entry="left", points=[(PF, 710)])
d.edge(headcount, ff1, exit="bottom", entry="top")

# Contact note on each unexcused absence (Teacher)
unexcused = d.dec(TE, 430, "Unexcused<br>Absence?", w=150, h=76)
ff2 = d.flow_final(TE - 125, 430)
contact = d.act(TE, 600, "Contact the Family<br>outside SAWP", w=200, h=52)
note = d.act(TE, 800, "Record a<br>Contact Note", w=200, h=52)
save_note = d.act(PF, 800, "Save the Contact Note<br>with Its Author and Time", w=240, h=52)
end = d.end(PF, 880)

d.edge((TE, FORK_Y + 3), unexcused, entry="top")
d.edge(unexcused, ff2, exit="left", entry="right")
d.text(TE - 112, 412, "No", w=24)
d.edge(unexcused, contact, exit="bottom", entry="top")
d.text(TE + 22, 500, "Yes", w=26)
d.edge(contact, note, exit="bottom", entry="top")
d.edge(note, save_note, exit="right", entry="left")
d.edge(save_note, end, exit="bottom", entry="top")

# Office Staff follow-up of absences without a contact note
review = d.act(OS, 430, "Review Unexcused Absences<br>Without a Contact Note", w=230, h=52)
missing = d.dec(OS, 550, "Contact Note<br>Missing?", w=160, h=78)
ff3 = d.flow_final(OS + 105, 640)
follow = d.act(OS, 700, "Follow Up with the<br>Homeroom Teacher", w=200, h=52)
ff4 = d.flow_final(OS, 780)

d.edge((OS, FORK_Y + 3), review, entry="top")
d.edge(review, missing, exit="bottom", entry="top")
d.edge(missing, ff3, exit="right", entry="top", points=[(OS + 105, 550)])
d.text(OS + 96, 536, "No", w=24)
d.edge(missing, follow, exit="bottom", entry="top")
d.text(OS + 22, 620, "Yes", w=26)
d.edge(follow, ff4, exit="bottom", entry="top")

# ---- Flow 2: re-attendance request and correction with a reason
start2 = d.start(TE, 970)
request = d.act(TE, 1050, "Request Re-Attendance<br>for a Locked Sheet", w=200, h=52)
correct = d.act(OS, 1050, "Correct or Fill In<br>Attendance with a Reason", w=240, h=52)
save2 = d.act(PF, 1140, "Save the Correction &<br>Update Today's Meal", w=240, h=52)
end2 = d.end(PF, 1220)

d.edge(start2, request, exit="bottom", entry="top")
d.edge(request, correct, exit="right", entry="left")
d.edge(correct, save2, exit="bottom", entry="right", points=[(OS, 1140)])
d.edge(save2, end2, exit="bottom", entry="top")

if __name__ == "__main__":
    print(export_png(d.save(OUT)))
