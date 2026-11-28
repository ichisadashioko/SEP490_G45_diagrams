"""Figure 4.1.1 - Team structures (revised: no leader roles; Dang Minh Quang is the tester, everyone else a developer).

Uses the sawpdraw toolkit from ../../report4. Run: python3 report2/diagrams/fig_4_1_1_team_structure.py
Writes ../images/fig_4_1_1_team_structure.png
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / 'images' / 'fig_4_1_1_team_structure.png'
sys.path.insert(0, str(HERE.parents[1] / 'report4'))

from sawpdraw.core import Canvas, PALETTE  # noqa: E402

SUPERVISOR = ('Pham Ngoc Ha', 'Supervisor')
DEVELOPERS = ['Nguyen The Hoang Tung', 'Nguyen Huu An Nguyen', 'Nguyen Quang Tung', 'Duong Manh Tien']
TESTER = ('Dang Minh Quang', 'Tester')


def member(c, x, y, name, role, w=250, h=72):
    c.rect(x, y, w, h, fill='#DEEBCB', outline='#8DB46E', width=1.8, radius=8)
    c.text(x + w / 2, y + h / 2 - 13, name, 15, anchor='mm')
    c.text(x + w / 2, y + h / 2 + 14, role, 14, anchor='mm')


def main():
    c = Canvas(1000, 560)
    # product team
    c.rect(16, 16, 968, 150, fill='#F3F3F3', outline='#D0D0D0', width=1.6, radius=14)
    c.text(500, 44, 'Product Team', 16, True, anchor='mm')
    member(c, 375, 66, *SUPERVISOR)

    # project team
    c.rect(16, 186, 968, 358, fill='#E1EDF9', outline=PALETTE['blue'][1], width=1.8, radius=18, dash=(8, 5))
    c.text(36, 214, 'Project Team', 16, True, anchor='lm')

    # development team: 2 x 2 developers
    dx, dy, dw, dh = 36, 240, 600, 284
    c.rect(dx, dy, dw, dh, fill='#FFFFFF', outline='#444444', width=1.8, radius=14)
    c.text(dx + dw / 2, dy + 24, 'Development Team', 16, True, anchor='mm')
    for i, name in enumerate(DEVELOPERS):
        member(c, dx + 34 + (i % 2) * 282, dy + 56 + (i // 2) * 106, name, 'Developer')

    # test team
    tx, ty, tw, th = 664, 240, 300, 284
    c.rect(tx, ty, tw, th, fill='#FFFFFF', outline='#444444', width=1.8, radius=14)
    c.text(tx + tw / 2, ty + 24, 'Test Team', 16, True, anchor='mm')
    member(c, tx + 25, ty + 24 + (th - 24 - 72) / 2, *TESTER)  # centred below the title

    c.save(OUT)
    print(OUT)


if __name__ == '__main__':
    main()
