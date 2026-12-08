"""Figure 2.1.1 - The backlog-driven Iterative & Incremental Model applied to SAWP (revised 2026-11-18:
current SRS scope; the increments are the 08/10 baseline, later changes are in Table 1.1.2;
redrawn 2026-11-26 in black and white without in-image title or notes). Dates are the supervisor's tasklist dates.

Uses the sawpdraw toolkit from ../../report4. Run: python3 report2/diagrams/fig_2_1_1_process.py
Writes ../images/fig_2_1_1_process.png
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / 'images' / 'fig_2_1_1_process.png'
sys.path.insert(0, str(HERE.parents[1] / 'report4'))

from sawpdraw.core import Canvas  # noqa: E402

INK = '#000000'  # black and white only (README.md, Diagram rules): no fills, no greys
INCREMENTS = [
    ('Inc. 1 · 09/10 – 29/10', ['Accounts, staff, students,', 'classes, calendar, schedule']),
    ('Inc. 2 · 30/10 – 12/11', ['Daily attendance, leave', 'requests, review, escalation']),
    ('Inc. 3 · 13/11 – 10/12', ['Lunch, requests, notifications,', 'reports, audit']),
]


def main():
    c = Canvas(660, 272)
    # baseline backlog
    top, bh0 = 14, 42
    c.rect(20, top, 620, bh0, outline=INK, width=1.3, radius=7)
    c.text(330, top + 14, 'Baseline backlog: Reports 1 to 3 and the SRS (10 features, 69 use cases);', 10.5,
           color=INK, anchor='mm')
    c.text(330, top + 29, 'refined through iteration feedback and change control (2.4)', 10.5, color=INK,
           anchor='mm')
    xs = [20, 239, 458]
    bw, by, bh = 182, 84, 120
    for x, (title, lines) in zip(xs, INCREMENTS):
        c.arrow([(x + bw / 2, top + bh0), (x + bw / 2, by)], INK, 1.2, size=6)
        c.rect(x, by, bw, bh, outline=INK, width=1.3, radius=7)
        c.text(x + 14, by + 20, title, 10.5, True, color=INK, anchor='lm')
        for i, ln in enumerate(lines):
            c.text(x + 14, by + 36 + i * 14, ln, 9.5, color=INK, anchor='lm')
        c.polyline([(x + 14, by + 78), (x + bw - 14, by + 78)], INK, 0.8)
        c.text(x + 14, by + 90, 'Iterate: design, code, test', 9.5, color=INK, anchor='lm')
        c.text(x + 14, by + 104, 'then supervisor review', 9.5, color=INK, anchor='lm')
    for x in xs[:2]:
        c.arrow([(x + bw, by + 34), (x + bw + 37, by + 34)], INK, 1.2, size=6)
    fx, fy = xs[2], 232
    c.arrow([(fx + bw / 2, by + bh), (fx + bw / 2, fy)], INK, 1.2, size=6)
    c.rect(fx, fy, bw, 30, outline=INK, width=1.3, radius=7)
    c.text(fx + bw / 2, fy + 15, 'Final release · 23/12/2026', 10.5, True, color=INK, anchor='mm')
    c.save(OUT)
    print(OUT)


if __name__ == '__main__':
    main()
