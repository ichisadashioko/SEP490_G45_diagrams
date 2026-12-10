"""Figure 1.2.6.1 Day Boarding Service Management Workflow (redrawn 09/12/2026).

Drawn from UC-29 to UC-35 under OVR-14 (one standard lunch): the team's figure had diets, allergens and meal types,
which SAWP no longer tracks (BR-75), so they are gone.
- Service Staff configure the service days, the registration cutoff and the day's menu, and publish the calendar
  (UC-32);
- the Parent registers or cancels a meal for a service day; SAWP refuses a change after the cutoff or a registration
  that conflicts with an approved leave (UC-29, UC-30), otherwise saves it and updates the meal count;
- Service Staff review the meal list and headcount, lock the day's list, and restore a cancelled meal when needed (a
  reason is required after the cutoff); the summaries follow (UC-33, UC-34, UC-35).
The System Administrator takes no part (OVR-19). No requirement ids inside shapes.
"""
from pathlib import Path

from srsdraw import Diagram, export_png

OUT = Path(__file__).resolve().parents[1] / "figures" / "fig_1_2_6_1_day_boarding_workflow.drawio"

L_SS, L_PF, L_PA = (0, 300), (300, 680), (680, 940)
SS, PF, PA = (sum(l) / 2 for l in (L_SS, L_PF, L_PA))
TOP, BOTTOM = 40, 1160

d = Diagram()
d.heading(0, 4, L_PA[1], "Day Boarding Service Management Workflow")
for (x0, x1), name in ((L_SS, "Service Staff"), (L_PF, "SAWP Platform"), (L_PA, "Parent")):
    d.lane(x0, x1, TOP, BOTTOM, name)

start = d.start(SS, 100)
config = d.act(SS, 180, "Configure Service Days, Cutoff<br>and the Day's Menu", w=250, h=52)
publish = d.act(PF, 180, "Publish the Lunch<br>Calendar", w=230, h=52)
reg = d.act(PA, 260, "Register or Cancel a Meal<br>for a Service Day", w=220, h=52)
allowed = d.dec(PF, 380, "Before Cutoff, No<br>Leave Conflict?", w=210, h=84)
refuse = d.act(PA, 380, "Receive the Refusal", w=200, h=48)
end_r = d.end(PA, 460)
save = d.act(PF, 510, "Save the Registration or<br>Cancellation & Update the<br>Meal Count", w=250, h=64)
review = d.act(SS, 610, "Review the Meal List<br>and Headcount", w=230, h=52)
lock = d.act(SS, 700, "Lock the Day's List", w=200, h=48)
restore_q = d.dec(SS, 800, "Meal to<br>Restore?", w=170, h=76)
restore = d.act(SS, 910, "Restore the Meal<br>(Reason after the Cutoff)", w=250, h=52)
update = d.act(PF, 910, "Update the Meal List<br>& Count", w=230, h=52)
summ = d.act(SS, 1020, "View the Meal Summaries", w=230, h=48)
end = d.end(SS, 1100)

d.edge(start, config, exit="bottom", entry="top")
d.edge(config, publish, exit="right", entry="left")
d.edge(publish, reg, exit="right", entry="top", points=[(PA, 180)])
d.edge(reg, allowed, exit="left", entry="top", points=[(PF, 260)])
d.edge(allowed, refuse, exit="right", entry="left")
d.text(PF + 124, 362, "No", w=24)
d.edge(refuse, end_r, exit="bottom", entry="top")
d.edge(allowed, save, exit="bottom", entry="top")
d.text(PF + 14, 450, "Yes", w=26)
d.edge(save, review, exit="left", entry="top", points=[(SS, 510)])
d.edge(review, lock, exit="bottom", entry="top")
d.edge(lock, restore_q, exit="bottom", entry="top")
d.edge(restore_q, restore, exit="bottom", entry="top")
d.text(SS + 10, 862, "Yes", w=26)
d.edge(restore_q, summ, exit="left", entry="left", points=[(16, 800), (16, 1020)])
d.text(SS - 100, 782, "No", w=24)
d.edge(restore, update, exit="right", entry="left")
d.edge(update, summ, exit="bottom", entry="right", points=[(PF, 1020)])
d.edge(summ, end, exit="bottom", entry="top")

if __name__ == "__main__":
    print(export_png(d.save(OUT)))
