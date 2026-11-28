"""Helpers for UML package diagrams (folders with nested sub-packages)."""
from sawpdraw.core import PALETTE, MUTED, text_w

INK = '#333333'


def package(c, x, y, w, h, name, color='yellow', subs=(), cols=None, sub_h=44, note=None, size=14,
            sub_color='white'):
    """Draw a package with sub-packages in a grid. Returns the body rectangle."""
    c.folder(x, y, w, h, name, color, size=size)
    tab_h = size * 1.7
    if not subs:
        if note:
            c.text_box(x + 8, y + tab_h + 4, w - 16, h - tab_h - 8, note, 11.5, color=MUTED, align='left',
                       valign='top')
        return
    cols = cols or len(subs)
    gap = 10
    inner_w = w - 2 * 12
    sw = (inner_w - gap * (cols - 1)) / cols
    top = y + tab_h + 12
    for i, sub in enumerate(subs):
        label, desc = (sub if isinstance(sub, tuple) else (sub, None))
        r, k = divmod(i, cols)
        sx = x + 12 + k * (sw + gap)
        sy = top + r * (sub_h + gap)
        fill, stroke = PALETTE[sub_color]
        ttab = min(sw * 0.55, text_w(label, 12, True) + 14)
        c.rect(sx, sy, ttab, 9, fill=fill, outline=PALETTE[color][1], width=1.0, radius=1)
        c.rect(sx, sy + 9, sw, sub_h - 9, fill=fill, outline=PALETTE[color][1], width=1.0, radius=2)
        if desc:
            fs = 10.0
            while fs > 8.0 and text_w(desc, fs) > sw - 10:
                fs -= 0.25
            c.text(sx + sw / 2, sy + 9 + (sub_h - 9) * 0.36, label, 12, True, anchor='mm')
            c.text(sx + sw / 2, sy + 9 + (sub_h - 9) * 0.72, desc, fs, color=MUTED, anchor='mm')
        else:
            c.text(sx + sw / 2, sy + 9 + (sub_h - 9) / 2, label, 12, True, anchor='mm')
    if note:
        rows = (len(subs) + cols - 1) // cols
        c.text_box(x + 10, top + rows * (sub_h + gap) - 4, w - 20, h - (top - y) - rows * (sub_h + gap), note, 11,
                   color=MUTED, align='left', valign='top')


def dep(c, pts, label='«use»', at=0.5, dx=0, dy=-10, dash=(6, 4)):
    c.arrow(pts, INK, 1.3, dash=dash, head='open', size=10)
    if label:
        (x0, y0), (x1, y1) = pts[0], pts[-1]
        if len(pts) == 2:
            mx, my = x0 + (x1 - x0) * at, y0 + (y1 - y0) * at
        else:
            k = len(pts) // 2
            mx, my = (pts[k - 1][0] + pts[k][0]) / 2, (pts[k - 1][1] + pts[k][1]) / 2
        c.label(mx + dx, my + dy, label, 10.5, color=MUTED, italic=True)
