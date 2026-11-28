"""UML class diagrams with hand-placed boxes and orthogonal connectors.

    cd = ClassDiagram()
    cd.cls('ctl', 'AuthController', 40, 40, stereo='controller', color='orange',
           attrs=['- _authService: IAuthService'], ops=['+ Login(dto): Task<IActionResult>'])
    cd.cls('svc', 'IAuthService', 400, 40, stereo='interface', color='green', ops=[...])
    cd.rel('ctl', 'svc', 'dep', label='uses')
    cd.render('out.png')

Relation kinds: assoc, directed, dep, realize, inherit, comp, aggr.
Box positions are top-left corners in logical units; sizes follow the text.
"""
from pathlib import Path

from .core import Canvas, PALETTE, INK, MUTED, text_w, line_h, ortho, polyline_mid

KINDS = {
    #          dash      head       tail
    'assoc': (None, None, None),
    'directed': (None, 'open', None),
    'dep': ((6, 4), 'open', None),
    'realize': ((6, 4), 'hollow', None),
    'inherit': (None, 'hollow', None),
    'comp': (None, 'open', 'diamond'),
    'aggr': (None, 'open', 'odiamond'),
}


class ClassDiagram:
    def __init__(self, size=13, margin=20):
        self.size = size
        self.margin = margin
        self.boxes, self.order = {}, []
        self.rels, self.groups, self.notes, self.texts = [], [], [], []

    # ------------------------------------------------------------- elements
    def cls(self, key, name, x, y, stereo=None, attrs=(), ops=(), color='blue', w=None, min_w=150, dashed=False):
        s = self.size
        attrs, ops = list(attrs), list(ops)
        widths = [text_w(name, s + 1, True)]
        if stereo:
            widths.append(text_w(f'«{stereo}»', s - 1, False, True))
        widths += [text_w(a, s - 1) for a in attrs + ops]
        bw = w or max(min_w, max(widths) + 20)
        head_h = line_h(s + 1) + (line_h(s - 1) if stereo else 0) + 10
        sec = lambda items: (len(items) * line_h(s - 1) + 8) if items else 8
        bh = head_h + sec(attrs) + sec(ops)
        self.boxes[key] = dict(name=name, x=x, y=y, w=bw, h=bh, head_h=head_h, stereo=stereo,
                               attrs=attrs, ops=ops, color=color, dashed=dashed)
        self.order.append(key)
        return self.boxes[key]

    def box(self, key):
        return self.boxes[key]

    def right_of(self, key, gap=60):
        b = self.boxes[key]
        return b['x'] + b['w'] + gap

    def below(self, key, gap=50):
        b = self.boxes[key]
        return b['y'] + b['h'] + gap

    def rel(self, a, b, kind='assoc', label=None, a_side=None, b_side=None, a_t=None, b_t=None, route=None,
            mid=None, ma=None, mb=None, label_t=0.5, label_dx=0, label_dy=0, pts=None, at=None):
        """a_t / b_t: where the line meets the box side (fraction). Left out, two boxes that face each other and
        overlap get one common coordinate, i.e. a straight line (``at`` picks it: y for left/right sides, x for
        top/bottom sides); any other pair gets the middle of each side and one or two bends."""
        self.rels.append(dict(a=a, b=b, kind=kind, label=label, a_side=a_side, b_side=b_side, a_t=a_t, b_t=b_t,
                              route=route, mid=mid, ma=ma, mb=mb, label_t=label_t, label_dx=label_dx,
                              label_dy=label_dy, pts=pts, at=at))

    # ------------------------------------------------------------- placement helpers
    def move(self, key, x=None, y=None):
        b = self.boxes[key]
        b['x'] = b['x'] if x is None else x
        b['y'] = b['y'] if y is None else y
        return b

    def stack(self, keys, x, y, gap=50):
        """Place boxes in a column, top to bottom; returns the y below the last one."""
        for k in keys:
            self.move(k, x, y)
            y += self.boxes[k]['h'] + gap
        return y - gap

    def bottom(self, key):
        b = self.boxes[key]
        return b['y'] + b['h']

    def right(self, key):
        b = self.boxes[key]
        return b['x'] + b['w']

    def group(self, title, keys, pad=18, color='gray', top_pad=30):
        self.groups.append(dict(title=title, keys=keys, pad=pad, color=color, top_pad=top_pad))

    def note(self, x, y, w, h, text, todo=False):
        """todo=True: a red note about an implementation that has to be changed"""
        self.notes.append((x, y, w, h, ('TO BE MODIFIED – ' + text) if todo else text, todo))

    def text(self, x, y, s, size=None, bold=False, italic=True, color=MUTED, anchor='la'):
        self.texts.append((x, y, s, size or self.size - 1, bold, italic, color, anchor))

    # ------------------------------------------------------------- geometry
    def anchor(self, key, side, t=0.5):
        b = self.boxes[key]
        x, y, w, h = b['x'], b['y'], b['w'], b['h']
        return {'l': (x, y + h * t), 'r': (x + w, y + h * t), 't': (x + w * t, y), 'b': (x + w * t, y + h)}[side]

    def _sides(self, a, b):
        A, B = self.boxes[a], self.boxes[b]
        overlap_y = A['y'] < B['y'] + B['h'] and B['y'] < A['y'] + A['h']
        if overlap_y:
            return ('r', 'l') if A['x'] < B['x'] else ('l', 'r')
        return ('b', 't') if A['y'] < B['y'] else ('t', 'b')

    def _route(self, r):
        if r['pts']:
            return r['pts']
        sa, sb = r['a_side'], r['b_side']
        if not sa or not sb:
            da, db = self._sides(r['a'], r['b'])
            sa, sb = sa or da, sb or db
        A, B = self.boxes[r['a']], self.boxes[r['b']]
        if r['a_t'] is None and r['b_t'] is None and r['route'] is None:
            facing = {('r', 'l'): 'y', ('l', 'r'): 'y', ('b', 't'): 'x', ('t', 'b'): 'x'}.get((sa, sb))
            if facing:
                k0, k1 = ('y', 'h') if facing == 'y' else ('x', 'w')
                lo, hi = max(A[k0], B[k0]), min(A[k0] + A[k1], B[k0] + B[k1])
                if hi - lo >= 14:
                    v = r['at'] if r['at'] is not None else (lo + hi) / 2
                    v = min(max(v, lo + 6), hi - 6)
                    pa = (A['x'] + (A['w'] if sa == 'r' else 0), v) if facing == 'y' else (v, A['y'] + (A['h'] if sa == 'b' else 0))
                    pb = (B['x'] + (B['w'] if sb == 'r' else 0), v) if facing == 'y' else (v, B['y'] + (B['h'] if sb == 'b' else 0))
                    return [pa, pb]
        p = self.anchor(r['a'], sa, 0.5 if r['a_t'] is None else r['a_t'])
        q = self.anchor(r['b'], sb, 0.5 if r['b_t'] is None else r['b_t'])
        mode = r['route']
        if not mode:
            hor = lambda s: s in 'lr'
            if hor(sa) and hor(sb):
                mode = 'hvh'
            elif not hor(sa) and not hor(sb):
                mode = 'vhv'
            elif hor(sa):
                mode = 'hv'
            else:
                mode = 'vh'
        return ortho(p, q, mode, r['mid'])

    def _bounds(self):
        xs, ys = [], []
        for b in self.boxes.values():
            xs += [b['x'], b['x'] + b['w']]
            ys += [b['y'], b['y'] + b['h']]
        for g in self.groups:
            gx0, gy0, gx1, gy1 = self._group_rect(g)
            xs += [gx0, gx1]
            ys += [gy0, gy1]
        for x, y, w, h, _, _t in self.notes:
            xs += [x, x + w]
            ys += [y, y + h]
        for r in self.rels:
            pts = self._route(r)
            for x, y in pts:
                xs.append(x)
                ys.append(y)
            if r['label']:
                (mx, my), _ = polyline_mid(pts, r['label_t'])
                half = text_w(r['label'], self.size - 2, False, True) / 2 + 4
                xs += [mx + r['label_dx'] - half, mx + r['label_dx'] + half]
        return min(xs), min(ys), max(xs), max(ys)

    def _group_rect(self, g):
        bs = [self.boxes[k] for k in g['keys']]
        x0 = min(b['x'] for b in bs) - g['pad']
        y0 = min(b['y'] for b in bs) - g['top_pad']
        x1 = max(b['x'] + b['w'] for b in bs) + g['pad']
        y1 = max(b['y'] + b['h'] for b in bs) + g['pad']
        return x0, y0, x1, y1

    # ------------------------------------------------------------- layout check
    def check(self, name=''):
        """Print what is not clean: boxes that overlap, lines through boxes, lines with more than one bend."""
        issues, bends = [], 0
        keys = list(self.boxes)
        for i, a in enumerate(keys):
            for b in keys[i + 1:]:
                A, B = self.boxes[a], self.boxes[b]
                if A['x'] < B['x'] + B['w'] and B['x'] < A['x'] + A['w'] and A['y'] < B['y'] + B['h'] and B['y'] < A['y'] + A['h']:
                    issues.append(f'boxes overlap: {a} / {b}')
        for r in self.rels:
            pts = self._route(r)
            nb = len(pts) - 2
            bends += nb > 0
            if nb > 1:
                issues.append(f'{r["a"]}->{r["b"]}: {nb} bends')
            for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
                for k, B in self.boxes.items():
                    if k in (r['a'], r['b']):
                        continue
                    if (min(x0, x1) < B['x'] + B['w'] and max(x0, x1) > B['x'] and
                            min(y0, y1) < B['y'] + B['h'] and max(y0, y1) > B['y']):
                        issues.append(f'{r["a"]}->{r["b"]}: passes through {k}')
        print(f'  {name}: {len(self.rels)} lines, {len(self.rels) - bends} straight, {bends} with bends'
              + ''.join('\n    ! ' + i for i in sorted(set(issues))))

    # ------------------------------------------------------------- render
    def render(self, path):
        """Coordinates are absolute; the canvas grows to the right/bottom extents."""
        self.check(Path(path).stem)
        x0, y0, x1, y1 = self._bounds()
        assert x0 >= 0 and y0 >= 0, 'place elements at non-negative coordinates'
        c = Canvas(x1 + self.margin, y1 + self.margin)
        for g in self.groups:
            gx0, gy0, gx1, gy1 = self._group_rect(g)
            c.container(gx0, gy0, gx1 - gx0, gy1 - gy0, g['title'], g['color'], size=self.size)
        for r in self.rels:
            self._draw_rel(c, r)
        for k in self.order:
            self._draw_box(c, self.boxes[k])
        for x, y, w, h, t, todo in self.notes:
            if todo:
                c.note(x, y, w, h, t, size=self.size - 1, fill='#FDECEA', outline='#C0392B')
            else:
                c.note(x, y, w, h, t, size=self.size - 1)
        for x, y, s, size, bold, italic, color, anchor in self.texts:
            c.text(x, y, s, size, bold, italic, color, anchor)
        return c.save(path)

    def _draw_box(self, c, b):
        s = self.size
        fill, stroke = PALETTE[b['color']]
        x, y, w, h = b['x'], b['y'], b['w'], b['h']
        dash = (6, 4) if b['dashed'] else None
        c.rect(x, y, w, h, fill='#FFFFFF', outline=stroke, width=1.3, dash=dash)
        c.rect(x, y, w, b['head_h'], fill=fill, outline=stroke, width=1.3, dash=dash)
        ty = y + 5
        if b['stereo']:
            c.text(x + w / 2, ty + line_h(s - 1) / 2, f'«{b["stereo"]}»', s - 1, italic=True, color=MUTED, anchor='mm')
            ty += line_h(s - 1)
        italic = b['stereo'] in ('interface', 'abstract')
        c.text(x + w / 2, ty + line_h(s + 1) / 2, b['name'], s + 1, True, italic, anchor='mm')
        yy = y + b['head_h'] + 4
        for a in b['attrs']:
            c.text(x + 9, yy + line_h(s - 1) / 2, a, s - 1, anchor='lm')
            yy += line_h(s - 1)
        yy = y + b['head_h'] + ((len(b['attrs']) * line_h(s - 1) + 8) if b['attrs'] else 8)
        c.polyline([(x, yy), (x + w, yy)], stroke, 1.0)
        yy += 4
        for o in b['ops']:
            c.text(x + 9, yy + line_h(s - 1) / 2, o, s - 1, anchor='lm')
            yy += line_h(s - 1)

    def _draw_rel(self, c, r):
        dash, head, tail = KINDS[r['kind']]
        pts = self._route(r)
        c.arrow(pts, '#333333', 1.2, dash=dash, head=head, tail=tail, size=11)
        s = self.size - 2
        if r['label']:
            (mx, my), _ = polyline_mid(pts, r['label_t'])
            c.label(mx + r['label_dx'], my + r['label_dy'], r['label'], s, color='#333333', italic=True)
        for mult, (p, q) in ((r['ma'], (pts[0], pts[1])), (r['mb'], (pts[-1], pts[-2]))):
            if not mult:
                continue
            (x0, y0), (x1, y1) = p, q
            horizontal = abs(y1 - y0) < 1e-6
            if horizontal:
                sx = 1 if x1 > x0 else -1
                c.text(x0 + sx * 28, y0 - 11, mult, s, anchor='lm' if sx > 0 else 'rm', color='#333333')
            else:
                sy = 1 if y1 > y0 else -1
                c.text(x0 + 12, y0 + sy * 28, mult, s, anchor='lm', color='#333333')
