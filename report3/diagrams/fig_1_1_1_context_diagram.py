"""Figure 1.1.1 Context diagram for SAWP system (redrawn 09/12/2026, T19, T20).

Replaces the team's figure of 27/11, which had grown into a tangle of crossing lines and still showed removed functions
(account request decisions, OVR-25; calendar settings of the System Administrator, OVR-19; "Class Roaster" typos), and
missed school notices and contact notes.

Content: one flow per group of use cases of each actor, read from the actors of the use case specifications (Section 2):
- an arrow into SAWP is data the actor gives the system, an arrow out of SAWP is data the system gives the actor;
- the Email Service is the only external system (UC-11, UC-66, UC-67: activation, recovery and email change links).

Layout: the system is the ellipse in the middle; the actors stand in two columns, and every flow is one straight
horizontal line from the actor's box to the ellipse, with its label just above the line (never on it). The lines of one
actor stay within the height of its box, so no line crosses another line or a box.

Colours (user, 09/12/2026: "keep the color scheme", as in the G81 sample's context diagram): actors yellow
(#fff2cc, border #d6b656), the external system green (#d5e8d4, border #82b366), the system blue (#dae8fc, border
#6c8ebf). The caption names them. Lines and text stay in the theme's default colour.

Usage:  python3 fig_1_1_1_context_diagram.py   (writes ../figures/fig_1_1_1_context_diagram.drawio and its PNG)
"""
import math
from pathlib import Path

from srsdraw import Diagram, export_png

OUT = Path(__file__).resolve().parents[1] / "figures" / "fig_1_1_1_context_diagram.drawio"

# Colours of the G81 sample's context diagram (confirmed by the user on 09/12/2026)
ACTOR_FILL = "#fff2cc"       # pale yellow: a role of the school or a guest
ACTOR_BORDER = "#d6b656"     # darker yellow border of an actor
EXTERNAL_FILL = "#d5e8d4"    # pale green: an external system
EXTERNAL_BORDER = "#82b366"  # darker green border of an external system
SYSTEM_FILL = "#dae8fc"      # pale blue: SAWP itself
SYSTEM_BORDER = "#6c8ebf"    # darker blue border of SAWP

IN = "in"    # the actor gives the data to SAWP: the arrow points at the ellipse
OUT_ = "out"  # SAWP gives the data to the actor: the arrow points at the actor

# Each column, top to bottom: (actor name, is external system, flows). A flow is (label, direction).
LEFT = [
    ("School Board", False, [
        ("Students, classes & history", OUT_),
        ("Attendance & contact notes", OUT_),
        ("Student, lunch & request reports", OUT_),
        ("Staff list & audit log", OUT_),
        ("Escalated leave decisions", IN),
        ("Transfer & document decisions", IN),
        ("School notices", IN),
    ]),
    ("Office Staff", False, [
        ("Student & guardian records, imports", IN),
        ("Parent accounts", IN),
        ("School years, classes & placements", IN),
        ("School calendar", IN),
        ("Attendance corrections & unlocks", IN),
        ("Request reviews & issued documents", IN),
        ("School notices", IN),
        ("Absences without a contact note", OUT_),
        ("Reports & audit log", OUT_),
    ]),
    ("Teacher", False, [
        ("Class roster & student profiles", OUT_),
        ("Daily attendance & contact notes", IN),
        ("Re-attendance requests", IN),
        ("Leave decisions", IN),
        ("Class feed posts & weekly evaluations", IN),
        ("Parent comments & acknowledgements", OUT_),
        ("Attendance summary & class meals", OUT_),
    ]),
    ("Guest", False, [
        ("Sign-in email & password", IN),
        ("Password recovery request", IN),
    ]),
]
RIGHT = [
    ("Parent", False, [
        ("Children's profiles & class information", OUT_),
        ("Contact information updates", IN),
        ("Child attendance", OUT_),
        ("Leave & absence requests", IN),
        ("Lunch registrations & cancellations", IN),
        ("Child lunch calendar", OUT_),
        ("Transfer, document & other requests", IN),
        ("Request status & issued documents", OUT_),
        ("Class feed & weekly evaluations", OUT_),
        ("Comments, likes & acknowledgements", IN),
        ("Notifications & school notices", OUT_),
    ]),
    ("System Administrator", False, [
        ("Staff accounts & staff import file", IN),
        # No profile links (OVR-61), password resets (OVR-40) or system settings (OVR-58) any more.
        ("Account enabling, roles & permissions", IN),
        ("Parent account list", OUT_),
        ("Audit log", OUT_),
    ]),
    ("Service Staff", False, [
        ("Lunch service days, cutoffs & meal locks", IN),
        ("Meal restorations", IN),
        ("Daily meal list & counts", OUT_),
        ("Lunch reports", OUT_),
    ]),
    # The label is HTML, so the stereotype brackets are written as entities
    ("&lt;&lt;External Service&gt;&gt;<br>Email Service", True, [
        ("Activation links", OUT_),
        ("Password recovery links", OUT_),
        ("Email change confirmation links", OUT_),
        ("Delivery status", IN),
    ]),
]

FLOW_STEP = 26        # vertical distance between two flow lines; the label sits in the space above its line
BOX_PADDING = 22      # space above the first and below the last line inside an actor's box
ACTOR_GAP = 34        # vertical gap between two actors of a column
BOX_W = 170           # width of an actor box
SIDE_GAP = 250        # horizontal distance between the actor boxes and the widest point of the ellipse
RX = 290              # half width of the ellipse
TOP = 30              # y of the first box
LEFT_X = 20           # x of the left column's boxes
LABEL_RISE = 8        # how far a label sits above its line


def column_height(column):
    """Height of a column: its boxes and the gaps between them."""
    height = 0
    for _name, _external, flows in column:
        height += len(flows) * FLOW_STEP + 2 * BOX_PADDING
    height += ACTOR_GAP * (len(column) - 1)
    return height


total_height = max(column_height(LEFT), column_height(RIGHT))
CX = LEFT_X + BOX_W + SIDE_GAP + RX                     # centre of the ellipse
CY = TOP + total_height / 2
RY = total_height / 2 + 45                              # taller than the columns, so every line meets the ellipse
RIGHT_X = CX + RX + SIDE_GAP                            # x of the right column's boxes


def ellipse_x(y, side):
    """x where a horizontal line at height y meets the ellipse, on the left (-1) or right (+1) side."""
    dy = (y - CY) / RY
    half_width = RX * math.sqrt(1 - dy * dy)
    return CX + side * half_width


d = Diagram("Figure 1.1.1 Context diagram for SAWP system")
d.vertex(CX, CY, 2 * RX, 2 * RY, "<b><font style=\"font-size: 26px;\">SAWP</font></b><br>School Administration and Workflow Platform<br>for Primary Schools",
         f"ellipse;strokeColor={SYSTEM_BORDER};fontSize=15;", fill=SYSTEM_FILL)


def draw_column(column, box_x, side):
    """Draw the actors of one column and their flows. side: -1 for the left column, +1 for the right one."""
    # A column shorter than the other is centred on the ellipse
    y = TOP + (total_height - column_height(column)) / 2
    for name, external, flows in column:
        box_h = len(flows) * FLOW_STEP + 2 * BOX_PADDING
        if external:
            fill, border = EXTERNAL_FILL, EXTERNAL_BORDER
        else:
            fill, border = ACTOR_FILL, ACTOR_BORDER
        d.vertex(box_x, y, BOX_W, box_h, name, f"rounded=0;strokeColor={border};fontSize=14;fontStyle=1;",
                 centre=False, fill=fill)
        # The edge of the box that faces the ellipse
        if side < 0:
            box_edge = box_x + BOX_W
        else:
            box_edge = box_x
        for index, (label, direction) in enumerate(flows):
            # The label takes the upper part of the line's slot, the line the lower part
            line_y = y + BOX_PADDING + FLOW_STEP * index + FLOW_STEP * 0.6
            actor_end = (box_edge, line_y)
            system_end = (ellipse_x(line_y, side), line_y)
            if direction == IN:
                source, target = actor_end, system_end
            else:
                source, target = system_end, actor_end
            d.edge(source, target, label, straight=True, label_offset=(0, -LABEL_RISE))
        y += box_h + ACTOR_GAP


draw_column(LEFT, LEFT_X, -1)
draw_column(RIGHT, RIGHT_X, +1)


if __name__ == "__main__":
    print(export_png(d.save(OUT)))
