"""Figure 1.2.7.1 Home-School Communication & Contact Book Workflow (redrawn 09/12/2026).

Drawn from UC-61 to UC-64. The weekly evaluation is published to the Parent, who reads it and may acknowledge it
with optional feedback; the acknowledgement locks the evaluation and notifies the Teacher (UC-64, BR-59). OVR-27
removed only the broadcast read-count use case, not this acknowledgement.
- the homeroom Teacher publishes a class post (title, content, attachments, pin, comments on or off); SAWP checks the post
  (title, content, link, attachments) and saves it, or the Teacher corrects it (UC-61 E1); only the class's homeroom
  Teacher can post at all (UC-61 E2), so that check offers nothing to correct;
- Parents of the class read the post and may react and comment while comments are on; the Teacher can moderate
  comments (UC-62);
- once a week the Teacher records each student's evaluation (rating, badges, remarks); SAWP publishes it to the
  Parent, who reads it and may acknowledge it with optional feedback (UC-63, UC-64). Feedback is sent only with the
  acknowledgement.
The System Administrator takes no part (OVR-19). No requirement ids inside shapes.
"""
from pathlib import Path

from srsdraw import Diagram, export_png

OUT = Path(__file__).resolve().parents[1] / "figures" / "fig_1_2_7_1_home_school_workflow.drawio"

L_TE, L_PF, L_PA = (0, 300), (300, 680), (680, 940)
TE, PF, PA = (sum(l) / 2 for l in (L_TE, L_PF, L_PA))
TOP, BOTTOM = 40, 1000

d = Diagram()
d.heading(0, 4, L_PA[1], "Home-School Communication & Contact Book Workflow")
for (x0, x1), name in ((L_TE, "Homeroom Teacher"), (L_PF, "SAWP Platform"), (L_PA, "Parent")):
    d.lane(x0, x1, TOP, BOTTOM, name)

start = d.start(TE, 100)
write = d.act(TE, 180, "Write a Class Post<br>(Attachments, Pin, Comments)", w=250, h=52)
check = d.dec(PF, 280, "Post Valid?", w=220, h=84)
fix = d.act(TE, 280, "Correct the Post", w=200, h=48)
save = d.act(PF, 400, "Save & Publish the Post<br>to the Class", w=230, h=52)
read = d.act(PA, 400, "Read the Post, React<br>and Comment", w=220, h=52)
moder = d.act(TE, 500, "Lock Comments, Edit<br>or Delete the Post", w=250, h=52)
end1 = d.end(PA, 480)
end_m = d.end(TE, 580)

d.edge(start, write, exit="bottom", entry="top")
d.edge(write, check, exit="right", entry="top", points=[(PF, 180)])
d.edge(check, fix, exit="left", entry="right")
d.text(PF - 126, 262, "No", w=24)
d.edge(fix, write, exit="top", entry="bottom")
d.edge(check, save, exit="bottom", entry="top")
d.text(PF + 14, 350, "Yes", w=26)
d.edge(save, read, exit="right", entry="left")
d.edge(moder, end_m, exit="bottom", entry="top")
d.edge(read, end1, exit="bottom", entry="top")
d.edge(save, moder, exit="bottom", entry="right", points=[(PF, 500)])

# Weekly evaluation
start2 = d.start(TE, 640)
evaluate = d.act(TE, 720, "Record the Student's Weekly<br>Evaluation (Rating, Badges, Remarks)", w=270, h=64)
publish = d.act(PF, 720, "Save & Publish the<br>Evaluation to the Parent", w=240, h=52)
view = d.act(PA, 720, "Read the Weekly Evaluation", w=220, h=48)
fb = d.dec(PA, 820, "Acknowledge<br>the Evaluation?", w=200, h=84)
send = d.act(PF, 820, "Save the Acknowledgement,<br>Lock the Evaluation &<br>Notify the Teacher", w=250, h=76)
see = d.act(TE, 820, "Read the Parent's<br>Acknowledgement<br>and Feedback", w=220, h=76)
end2 = d.end(PA, 920)
end3 = d.end(TE, 920)

d.edge(start2, evaluate, exit="bottom", entry="top")
d.edge(evaluate, publish, exit="right", entry="left")
d.edge(publish, view, exit="right", entry="left")
d.edge(view, fb, exit="bottom", entry="top")
d.edge(fb, send, exit="left", entry="right")
d.text(PA - 90, 802, "Yes", w=26)
d.edge(send, see, exit="left", entry="right")
d.edge(see, end3, exit="bottom", entry="top")
d.edge(fb, end2, exit="bottom", entry="top")
d.text(PA + 14, 880, "No", w=24)

if __name__ == "__main__":
    print(export_png(d.save(OUT)))
