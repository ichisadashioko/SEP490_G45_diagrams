"""Drawing primitives for the Report 4 diagrams (Pillow only).

All coordinates are logical units (about one CSS pixel). A canvas renders at
SCALE output pixels per unit, supersampled SS times and downsampled on save, so
lines, arrowheads and rounded corners are anti-aliased.

Fonts are looked up by file name in the usual font folders of Linux, Windows
and macOS (Liberation Sans/Arial first, then DejaVu Sans/Noto Sans); all of
them cover Vietnamese. Set SAWPDRAW_FONT_DIR to prefer another folder.
"""
import math
import os
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

SCALE = 2          # output pixels per logical unit
SS = 2             # supersampling factor
K = SCALE * SS     # internal pixels per logical unit

# draw.io-like palette: name -> (fill, stroke)
PALETTE = {
    'blue': ('#DAE8FC', '#6C8EBF'),
    'orange': ('#FFE6CC', '#D79B00'),
    'green': ('#D5E8D4', '#82B366'),
    'purple': ('#E1D5E7', '#9673A6'),
    'yellow': ('#FFF2CC', '#D6B656'),
    'red': ('#F8CECC', '#B85450'),
    'gray': ('#F5F5F5', '#666666'),
    'teal': ('#D4F1EF', '#3D9A93'),
    'white': ('#FFFFFF', '#333333'),
    'pink': ('#FCE4EC', '#C2185B'),
}
INK = '#1F1F1F'
MUTED = '#555555'

_FONT_FILES = {
    ('sans', False, False): ['LiberationSans-Regular.ttf', 'arial.ttf', 'Arial.ttf', 'DejaVuSans.ttf', 'NotoSans-Regular.ttf'],
    ('sans', True, False): ['LiberationSans-Bold.ttf', 'arialbd.ttf', 'Arial Bold.ttf', 'DejaVuSans-Bold.ttf', 'NotoSans-Bold.ttf'],
    ('sans', False, True): ['LiberationSans-Italic.ttf', 'ariali.ttf', 'Arial Italic.ttf', 'DejaVuSans-Oblique.ttf', 'NotoSans-Italic.ttf'],
    ('sans', True, True): ['LiberationSans-BoldItalic.ttf', 'arialbi.ttf', 'Arial Bold Italic.ttf', 'DejaVuSans-BoldOblique.ttf', 'NotoSans-BoldItalic.ttf'],
    ('mono', False, False): ['LiberationMono-Regular.ttf', 'cour.ttf', 'Courier New.ttf', 'DejaVuSansMono.ttf', 'NotoSansMono-Regular.ttf'],
    ('mono', True, False): ['LiberationMono-Bold.ttf', 'courbd.ttf', 'Courier New Bold.ttf', 'DejaVuSansMono-Bold.ttf', 'NotoSansMono-Bold.ttf'],
    ('mono', False, True): ['LiberationMono-Italic.ttf', 'couri.ttf', 'DejaVuSansMono-Oblique.ttf', 'NotoSansMono-Regular.ttf'],
    ('mono', True, True): ['LiberationMono-BoldItalic.ttf', 'courbi.ttf', 'DejaVuSansMono-BoldOblique.ttf', 'NotoSansMono-Bold.ttf'],
}
_FONT_DIRS = ['/usr/share/fonts', '/usr/local/share/fonts', '~/.fonts', '~/.local/share/fonts',
              'C:/Windows/Fonts', '~/AppData/Local/Microsoft/Windows/Fonts',
              '/Library/Fonts', '/System/Library/Fonts', '/System/Library/Fonts/Supplemental', '~/Library/Fonts']


@lru_cache(maxsize=None)
def _font_index():
    dirs = _FONT_DIRS[:]
    if os.environ.get('SAWPDRAW_FONT_DIR'):
        dirs.insert(0, os.environ['SAWPDRAW_FONT_DIR'])
    index = {}
    for d in dirs:
        p = Path(os.path.expanduser(d))
        if not p.is_dir():
            continue
        for f in p.rglob('*.tt[fc]'):
            index.setdefault(f.name.lower(), str(f))
    return index


@lru_cache(maxsize=None)
def font_path(family='sans', bold=False, italic=False):
    index = _font_index()
    for name in _FONT_FILES[(family, bold, italic)]:
        if name.lower() in index:
            return index[name.lower()]
    raise RuntimeError('No font found for %s bold=%s italic=%s; set SAWPDRAW_FONT_DIR' % (family, bold, italic))


@lru_cache(maxsize=None)
def get_font(px, family='sans', bold=False, italic=False):
    return ImageFont.truetype(font_path(family, bold, italic), px)


def rgb(c):
    if c is None or isinstance(c, tuple):
        return c
    c = c.lstrip('#')
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


# ---------------------------------------------------------------- text metrics
def text_w(s, size=13, bold=False, italic=False, mono=False):
    """Width of a single line in logical units."""
    if not s:
        return 0.0
    f = get_font(round(size * K), 'mono' if mono else 'sans', bold, italic)
    return f.getlength(s) / K


def line_h(size=13, gap=1.28):
    return size * gap


def _split_long(word, size, max_w, **kw):
    """Break a token without spaces (URLs, identifiers) at separators."""
    parts, cur = [], ''
    for ch in word:
        cand = cur + ch
        if cur and text_w(cand, size, **kw) > max_w:
            # prefer breaking after a separator already in cur, then before a capital (camelCase)
            cut = max(cur.rfind(c) for c in '/.,(_?&=-')
            caps = [i for i, x in enumerate(cur) if x.isupper() and i > len(cur) // 3]
            if 0 < cut < len(cur) - 1:
                parts.append(cur[:cut + 1])
                cur = cur[cut + 1:] + ch
            elif caps:
                k = caps[-1]
                parts.append(cur[:k])
                cur = cur[k:] + ch
            else:
                parts.append(cur)
                cur = ch
        else:
            cur = cand
    if cur:
        parts.append(cur)
    return parts


def wrap(s, size=13, max_w=200, bold=False, italic=False, mono=False):
    """Greedy word wrap; explicit newlines are kept."""
    kw = dict(bold=bold, italic=italic, mono=mono)
    out = []
    for para in str(s).split('\n'):
        words = para.split(' ')
        cur = ''
        for w in words:
            cand = (cur + ' ' + w) if cur else w
            if text_w(cand, size, **kw) <= max_w:
                cur = cand
                continue
            if cur:
                out.append(cur)
            if text_w(w, size, **kw) > max_w:
                pieces = _split_long(w, size, max_w, **kw)
                out.extend(pieces[:-1])
                cur = pieces[-1]
            else:
                cur = w
        out.append(cur)
    return out


def block_size(lines, size=13, bold=False, italic=False, mono=False, gap=1.28):
    w = max([text_w(l, size, bold, italic, mono) for l in lines] or [0])
    return w, len(lines) * line_h(size, gap)


# ---------------------------------------------------------------- geometry
def _dash_polyline(pts, dash, offset=0.0):
    """Split a polyline into dash segments (list of point lists)."""
    on, off = dash
    period = on + off
    segs, cur = [], []
    pos = offset % period
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        seg_len = math.hypot(x1 - x0, y1 - y0)
        if seg_len == 0:
            continue
        ux, uy = (x1 - x0) / seg_len, (y1 - y0) / seg_len
        t = 0.0
        while t < seg_len:
            in_on = pos < on
            step = (on - pos) if in_on else (period - pos)
            step = min(step, seg_len - t)
            px, py = x0 + ux * t, y0 + uy * t
            qx, qy = x0 + ux * (t + step), y0 + uy * (t + step)
            if in_on:
                if not cur:
                    cur = [(px, py)]
                cur.append((qx, qy))
            elif cur:
                segs.append(cur)
                cur = []
            t += step
            pos = (pos + step) % period
            if pos == 0 and cur:
                segs.append(cur)
                cur = []
    if cur:
        segs.append(cur)
    return segs


def rounded_rect_points(x, y, w, h, r, n=8):
    r = max(0.0, min(r, w / 2, h / 2))
    if r == 0:
        return [(x, y), (x + w, y), (x + w, y + h), (x, y + h), (x, y)]
    pts = []
    for cx, cy, a0 in ((x + w - r, y + r, -90), (x + w - r, y + h - r, 0), (x + r, y + h - r, 90), (x + r, y + r, 180)):
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    pts.append(pts[0])
    return pts


class Canvas:
    """A white drawing surface in logical units."""

    def __init__(self, width, height, bg='#FFFFFF'):
        self.W, self.H = float(width), float(height)
        self.img = Image.new('RGB', (max(1, round(width * K)), max(1, round(height * K))), rgb(bg))
        self.d = ImageDraw.Draw(self.img)

    # -- low level
    @staticmethod
    def _p(pts):
        return [(x * K, y * K) for x, y in pts]

    def polyline(self, pts, color=INK, width=1.2, dash=None):
        color = rgb(color)
        wpx = max(1, round(width * K))
        if dash:
            for seg in _dash_polyline(pts, dash):
                self.d.line(self._p(seg), fill=color, width=wpx, joint='curve')
        else:
            self.d.line(self._p(pts), fill=color, width=wpx, joint='curve')

    def polygon(self, pts, fill=None, outline=INK, width=1.2):
        if fill is not None:
            self.d.polygon(self._p(pts), fill=rgb(fill))
        if outline is not None and width > 0:
            closed = list(pts) + [pts[0]]
            self.polyline(closed, outline, width)

    def rect(self, x, y, w, h, fill=None, outline=INK, width=1.2, radius=0, dash=None):
        if fill is not None:
            if radius:
                self.d.rounded_rectangle([x * K, y * K, (x + w) * K, (y + h) * K], radius=radius * K, fill=rgb(fill))
            else:
                self.d.rectangle([x * K, y * K, (x + w) * K, (y + h) * K], fill=rgb(fill))
        if outline is not None and width > 0:
            pts = rounded_rect_points(x, y, w, h, radius)
            self.polyline(pts, outline, width, dash)

    def ellipse(self, x, y, w, h, fill=None, outline=INK, width=1.2):
        self.d.ellipse([x * K, y * K, (x + w) * K, (y + h) * K], fill=rgb(fill),
                       outline=rgb(outline) if outline else None,
                       width=max(1, round(width * K)) if outline else 0)

    # -- text
    def text(self, x, y, s, size=13, bold=False, italic=False, color=INK, anchor='la', mono=False):
        f = get_font(round(size * K), 'mono' if mono else 'sans', bold, italic)
        self.d.text((x * K, y * K), s, font=f, fill=rgb(color), anchor=anchor)

    def text_lines(self, x, y, lines, size=13, bold=False, italic=False, color=INK, align='left',
                   mono=False, gap=1.28):
        """Draw lines starting at top y. x is the left edge, centre or right edge by align."""
        lh = line_h(size, gap)
        anchor = {'left': 'lm', 'center': 'mm', 'right': 'rm'}[align]
        for i, ln in enumerate(lines):
            self.text(x, y + lh * i + lh / 2, ln, size, bold, italic, color, anchor, mono)
        return lh * len(lines)

    def text_box(self, x, y, w, h, s, size=13, bold=False, italic=False, color=INK, align='center',
                 valign='middle', pad=4, mono=False, gap=1.28):
        lines = wrap(s, size, w - 2 * pad, bold, italic, mono) if isinstance(s, str) else list(s)
        th = len(lines) * line_h(size, gap)
        if valign == 'top':
            ty = y + pad
        elif valign == 'bottom':
            ty = y + h - pad - th
        else:
            ty = y + (h - th) / 2
        tx = {'left': x + pad, 'center': x + w / 2, 'right': x + w - pad}[align]
        self.text_lines(tx, ty, lines, size, bold, italic, color, align, mono, gap)
        return th

    def label(self, x, y, s, size=11, color=INK, bg='#FFFFFF', anchor='mm', pad=2, bold=False, italic=False,
              max_w=None):
        """Text with a background patch (for line labels). Anchor refers to the whole block."""
        lines = wrap(s, size, max_w, bold, italic) if max_w else str(s).split('\n')
        w, h = block_size(lines, size, bold, italic)
        ax, ay = anchor[0], anchor[1]
        left = x - w / 2 if ax == 'm' else (x if ax == 'l' else x - w)
        top = y - h / 2 if ay == 'm' else (y if ay == 't' else y - h)
        if bg:
            self.rect(left - pad, top - pad / 2, w + 2 * pad, h + pad, fill=bg, outline=None)
        self.text_lines(left + w / 2, top, lines, size, bold, italic, color, 'center')
        return w, h

    # -- arrows
    def arrow(self, pts, color=INK, width=1.2, dash=None, head='filled', tail=None, size=9):
        pts = [tuple(p) for p in pts]
        line_pts = pts[:]
        if head:
            line_pts[-1] = _shorten(pts[-2], pts[-1], _inset(head, size))
        if tail:
            line_pts[0] = _shorten(pts[1], pts[0], _inset(tail, size))
        self.polyline(line_pts, color, width, dash)
        if head:
            self._head(pts[-2], pts[-1], head, color, width, size)
        if tail:
            self._head(pts[1], pts[0], tail, color, width, size)

    def _head(self, p_from, p_to, kind, color, width, size):
        (x0, y0), (x1, y1) = p_from, p_to
        a = math.atan2(y1 - y0, x1 - x0)
        ca, sa = math.cos(a), math.sin(a)

        def pt(back, side):
            return (x1 - back * ca - side * sa, y1 - back * sa + side * ca)
        if kind in ('filled', 'open', 'hollow'):
            half = size * 0.45
            p1, p2 = pt(size, half), pt(size, -half)
            if kind == 'filled':
                self.polygon([p_to, p1, p2], fill=color, outline=color, width=width * 0.6)
            elif kind == 'hollow':
                self.polygon([p_to, p1, p2], fill='#FFFFFF', outline=color, width=width)
            else:
                self.polyline([p1, p_to, p2], color, width)
        elif kind in ('diamond', 'odiamond'):
            half = size * 0.42
            pts = [p_to, pt(size * 0.85, half), pt(size * 1.7, 0), pt(size * 0.85, -half)]
            self.polygon(pts, fill=color if kind == 'diamond' else '#FFFFFF', outline=color, width=width)
        elif kind in ('one', 'only_one', 'zero_one', 'many', 'zero_many', 'one_many'):
            self._crow(p_from, p_to, kind, color, width, size)

    def _crow(self, p_from, p_to, kind, color, width, size):
        """Crow's-foot end markers (ERD)."""
        (x0, y0), (x1, y1) = p_from, p_to
        a = math.atan2(y1 - y0, x1 - x0)
        ca, sa = math.cos(a), math.sin(a)

        def pt(back, side):
            return (x1 - back * ca - side * sa, y1 - back * sa + side * ca)
        s = size
        if kind in ('many', 'zero_many', 'one_many'):
            self.polyline([pt(0, s * 0.55), pt(s * 1.0, 0), pt(0, -s * 0.55)], color, width)
            self.polyline([pt(0, 0), pt(s * 1.0, 0)], color, width)
            if kind == 'one_many':
                self.polyline([pt(s * 1.35, s * 0.55), pt(s * 1.35, -s * 0.55)], color, width)
            elif kind == 'zero_many':
                r = s * 0.32
                cx, cy = pt(s * 1.0 + r + 1.5, 0)
                self.ellipse(cx - r, cy - r, 2 * r, 2 * r, fill='#FFFFFF', outline=color, width=width)
        else:
            self.polyline([pt(s * 0.55, s * 0.55), pt(s * 0.55, -s * 0.55)], color, width)
            if kind in ('one', 'only_one'):
                self.polyline([pt(s * 0.95, s * 0.55), pt(s * 0.95, -s * 0.55)], color, width)
            else:
                r = s * 0.32
                cx, cy = pt(s * 0.95 + r, 0)
                self.ellipse(cx - r, cy - r, 2 * r, 2 * r, fill='#FFFFFF', outline=color, width=width)

    # -- shapes
    def box(self, x, y, w, h, title=None, subtitle=None, color='blue', radius=6, size=13, sub_size=None,
            bold=True, dash=None, width=1.3, align='center', valign='middle', title_color=INK, pad=6,
            sub_italic=False, fill=None, stroke=None):
        f, s = PALETTE.get(color, (color, INK))
        f, s = fill or f, stroke or s
        self.rect(x, y, w, h, fill=f, outline=s, width=width, radius=radius, dash=dash)
        sub_size = sub_size or max(9, size - 2)
        lines_t = wrap(title, size, w - 2 * pad, bold) if title else []
        lines_s = wrap(subtitle, sub_size, w - 2 * pad, False, sub_italic) if subtitle else []
        th = len(lines_t) * line_h(size) + len(lines_s) * line_h(sub_size) + (3 if lines_t and lines_s else 0)
        ty = y + (h - th) / 2 if valign == 'middle' else y + pad
        tx = {'left': x + pad, 'center': x + w / 2, 'right': x + w - pad}[align]
        ty += self.text_lines(tx, ty, lines_t, size, bold, False, title_color, align)
        if lines_s:
            ty += 3
            self.text_lines(tx, ty, lines_s, sub_size, False, sub_italic, MUTED, align)

    def container(self, x, y, w, h, title=None, color='gray', dash=(6, 4), radius=10, size=13, fill=None,
                  width=1.3, title_align='left', title_color=None):
        f, s = PALETTE.get(color, (color, INK))
        self.rect(x, y, w, h, fill=fill if fill is not None else None, outline=s, width=width, radius=radius,
                  dash=dash)
        if title:
            tx = x + 12 if title_align == 'left' else x + w / 2
            self.text(tx, y + 8 + size * 0.64, title, size, True, False, title_color or s,
                      'lm' if title_align == 'left' else 'mm')

    def cylinder(self, x, y, w, h, fill='#E1D5E7', outline='#9673A6', width=1.3, title=None, subtitle=None,
                 size=13):
        ry = min(h * 0.14, 10)
        fill, outline = rgb(fill), rgb(outline)
        self.rect(x, y + ry, w, h - 2 * ry, fill=fill, outline=None)
        self.ellipse(x, y + h - 2 * ry, w, 2 * ry, fill=fill, outline=outline, width=width)
        self.rect(x + width / 2, y + ry, w - width, h - 2 * ry, fill=fill, outline=None)
        self.polyline([(x, y + ry), (x, y + h - ry)], outline, width)
        self.polyline([(x + w, y + ry), (x + w, y + h - ry)], outline, width)
        self.ellipse(x, y, w, 2 * ry, fill=fill, outline=outline, width=width)
        if title:
            lines_t = wrap(title, size, w - 8, True)
            lines_s = wrap(subtitle, size - 2, w - 8) if subtitle else []
            th = len(lines_t) * line_h(size) + len(lines_s) * line_h(size - 2)
            ty = y + 2 * ry + (h - 3 * ry - th) / 2
            ty += self.text_lines(x + w / 2, ty, lines_t, size, True, align='center')
            self.text_lines(x + w / 2, ty, lines_s, size - 2, color=MUTED, align='center')

    def actor(self, cx, top, h=44, color=INK, width=1.4, label=None, size=12):
        r = h * 0.14
        self.ellipse(cx - r, top, 2 * r, 2 * r, fill='#FFFFFF', outline=color, width=width)
        neck, hip = top + 2 * r, top + h * 0.62
        self.polyline([(cx, neck), (cx, hip)], color, width)
        self.polyline([(cx - h * 0.26, neck + h * 0.14), (cx + h * 0.26, neck + h * 0.14)], color, width)
        self.polyline([(cx - h * 0.22, top + h), (cx, hip), (cx + h * 0.22, top + h)], color, width)
        if label:
            self.text(cx, top + h + 4 + size * 0.64, label, size, True, anchor='mm')

    def folder(self, x, y, w, h, title, color='yellow', size=13, tab_w=None, tab_h=None, width=1.3,
               fill=None, title_in_tab=True, dash=None):
        f, s = PALETTE.get(color, (color, INK))
        f = fill or f
        tab_h = tab_h or size * 1.7
        tab_w = tab_w or min(w * 0.6, text_w(title, size, True) + 20)
        if title_in_tab:
            self.rect(x, y, tab_w, tab_h, fill=f, outline=s, width=width, radius=2)
            self.rect(x, y + tab_h, w, h - tab_h, fill=f, outline=s, width=width, radius=2, dash=dash)
            self.text(x + 10, y + tab_h / 2, title, size, True, anchor='lm')
        else:
            self.rect(x, y, tab_w, tab_h * 0.6, fill=f, outline=s, width=width, radius=2)
            self.rect(x, y + tab_h * 0.6, w, h - tab_h * 0.6, fill=f, outline=s, width=width, radius=2, dash=dash)
            self.text(x + 10, y + tab_h * 0.6 + 6 + size * 0.64, title, size, True, anchor='lm')

    def note(self, x, y, w, h, text, size=11, fill='#FFFBE6', outline='#B8A04B', width=1.0, align='left'):
        c = 10
        self.polygon([(x, y), (x + w - c, y), (x + w, y + c), (x + w, y + h), (x, y + h)], fill=fill,
                     outline=outline, width=width)
        self.polyline([(x + w - c, y), (x + w - c, y + c), (x + w, y + c)], outline, width)
        self.text_box(x, y, w - 4, h, text, size, align=align, pad=6)

    def save(self, path):
        out = self.img.resize((max(1, round(self.W * SCALE)), max(1, round(self.H * SCALE))), Image.LANCZOS)
        # 256-colour palette without dithering: visually identical for diagrams, about 60 % smaller
        out = out.quantize(colors=256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        out.save(path, optimize=True)
        return path


def _inset(kind, size):
    if kind in ('hollow', 'filled'):
        return size * 0.9
    if kind in ('diamond', 'odiamond'):
        return size * 1.7
    return 0


def _shorten(p_from, p_to, by):
    (x0, y0), (x1, y1) = p_from, p_to
    d = math.hypot(x1 - x0, y1 - y0)
    if d == 0 or by == 0:
        return p_to
    t = max(0.0, (d - by) / d)
    return (x0 + (x1 - x0) * t, y0 + (y1 - y0) * t)


def ortho(p, q, mode='hvh', mid=None):
    """Orthogonal route between two points: 'h', 'v', 'hv', 'vh', 'hvh', 'vhv'."""
    (x0, y0), (x1, y1) = p, q
    if mode == 'h' or mode == 'v' or (x0 == x1 or y0 == y1):
        return [p, q]
    if mode == 'hv':
        return [p, (x1, y0), q]
    if mode == 'vh':
        return [p, (x0, y1), q]
    if mode == 'hvh':
        mx = (x0 + x1) / 2 if mid is None else mid
        return [p, (mx, y0), (mx, y1), q]
    if mode == 'vhv':
        my = (y0 + y1) / 2 if mid is None else mid
        return [p, (x0, my), (x1, my), q]
    raise ValueError(mode)


def polyline_mid(pts, t=0.5):
    """Point at fraction t of the polyline length, and the segment direction there."""
    lens = [math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:])]
    total = sum(lens) or 1
    target = total * t
    for (a, b), L in zip(zip(pts, pts[1:]), lens):
        if target <= L and L > 0:
            u = target / L
            return (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u), ('h' if abs(b[1] - a[1]) < 1e-6 else 'v')
        target -= L
    return pts[-1], 'h'
