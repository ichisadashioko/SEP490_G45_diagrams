"""Entity-relationship diagrams (crow's-foot notation) for the physical schema.

    erd = ERD()
    erd.table('Users', [('PK', 'Id', 'int'), ('UQ', 'Username', 'nvarchar(100)')], 40, 40, color='blue')
    erd.table('UserRoles', [('PK,FK', 'UserId', 'int'), ('PK,FK', 'RoleId', 'int')], 300, 40)
    erd.rel('UserRoles', 'UserId', 'Users')            # many-to-one, required
    erd.render('erd.png')

A connector starts at the row of the foreign-key column and ends at the row of
the referenced key. End markers: one, zero_one, zero_many, one_many.
"""
from .core import Canvas, PALETTE, INK, MUTED, text_w, ortho, polyline_mid


class ERD:
    def __init__(self, size=12, margin=20, row_gap=1.55):
        self.size = size
        self.margin = margin
        self.row_h = size * row_gap
        self.tables, self.order, self.rels, self.notes, self.groups = {}, [], [], [], []

    def table(self, key, cols, x, y, color='blue', title=None, w=None):
        s = self.size
        flag_w = max([text_w(f, s - 2, True) for f, _, _ in cols] + [0]) + 12
        name_w = max([text_w(n, s, f.startswith('PK')) for f, n, _ in cols] + [text_w(title or key, s + 1, True)])
        type_w = max([text_w(t, s - 1) for _, _, t in cols] + [0])
        tw = w or max(160, flag_w + name_w + type_w + 34)
        th = self.row_h * (len(cols) + 1) + 6
        self.tables[key] = dict(key=key, title=title or key, cols=cols, x=x, y=y, w=tw, h=th, flag_w=flag_w,
                                color=color)
        self.order.append(key)
        return self.tables[key]

    def rel(self, child, child_col, parent, parent_col='Id', child_end='zero_many', parent_end='one',
            child_side=None, parent_side=None, route=None, mid=None, pts=None, label=None, dash=None,
            parent_t=None, child_t=None):
        self.rels.append(dict(child=child, child_col=child_col, parent=parent, parent_col=parent_col,
                              child_end=child_end, parent_end=parent_end, child_side=child_side,
                              parent_side=parent_side, route=route, mid=mid, pts=pts, label=label, dash=dash,
                              parent_t=parent_t, child_t=child_t))

    def note(self, x, y, w, h, text):
        self.notes.append((x, y, w, h, text))

    def group(self, title, keys, color='gray', pad=16, top_pad=30):
        self.groups.append(dict(title=title, keys=keys, color=color, pad=pad, top_pad=top_pad))

    # ------------------------------------------------------------- geometry
    def row_y(self, key, col):
        t = self.tables[key]
        for i, (_, name, _) in enumerate(t['cols']):
            if name == col:
                return t['y'] + self.row_h * (i + 1) + 3 + self.row_h / 2
        raise KeyError(f'{key}.{col}')

    def point(self, key, col, side, t_frac=None):
        t = self.tables[key]
        if side in 'lr':
            y = self.row_y(key, col) if col else t['y'] + t['h'] / 2
            return (t['x'] if side == 'l' else t['x'] + t['w'], y)
        frac = 0.5 if t_frac is None else t_frac
        return (t['x'] + t['w'] * frac, t['y'] if side == 't' else t['y'] + t['h'])

    def _route(self, r):
        if r['pts']:
            return r['pts']
        C, P = self.tables[r['child']], self.tables[r['parent']]
        cs, ps = r['child_side'], r['parent_side']
        if not cs or not ps:
            if C['x'] > P['x'] + P['w']:
                cs, ps = cs or 'l', ps or 'r'
            elif C['x'] + C['w'] < P['x']:
                cs, ps = cs or 'r', ps or 'l'
            else:
                cs = cs or ('l' if C['x'] >= P['x'] else 'r')
                ps = ps or cs
        p = self.point(r['child'], r['child_col'] if cs in 'lr' else None, cs, r['child_t'])
        q = self.point(r['parent'], r['parent_col'] if ps in 'lr' else None, ps, r['parent_t'])
        mode = r['route']
        if not mode:
            if cs in 'lr' and ps in 'lr':
                if cs == ps:   # both on the same side: go out and come back
                    off = (min(p[0], q[0]) - 26) if cs == 'l' else (max(p[0], q[0]) + 26)
                    return [p, (off if r['mid'] is None else r['mid'], p[1]),
                            (off if r['mid'] is None else r['mid'], q[1]), q]
                mode = 'hvh'
            elif cs in 'lr':
                mode = 'hv'
            elif ps in 'lr':
                mode = 'vh'
            else:
                mode = 'vhv'
        return ortho(p, q, mode, r['mid'])

    def _group_rect(self, g):
        ts = [self.tables[k] for k in g['keys']]
        return (min(t['x'] for t in ts) - g['pad'], min(t['y'] for t in ts) - g['top_pad'],
                max(t['x'] + t['w'] for t in ts) + g['pad'], max(t['y'] + t['h'] for t in ts) + g['pad'])

    def render(self, path):
        xs, ys = [], []
        for t in self.tables.values():
            xs.append(t['x'] + t['w'])
            ys.append(t['y'] + t['h'])
        for g in self.groups:
            _, _, gx1, gy1 = self._group_rect(g)
            xs.append(gx1)
            ys.append(gy1)
        for r in self.rels:
            for x, y in self._route(r):
                xs.append(x)
                ys.append(y)
        for x, y, w, h, _ in self.notes:
            xs.append(x + w)
            ys.append(y + h)
        c = Canvas(max(xs) + self.margin, max(ys) + self.margin)
        for g in self.groups:
            gx0, gy0, gx1, gy1 = self._group_rect(g)
            c.container(gx0, gy0, gx1 - gx0, gy1 - gy0, g['title'], g['color'], size=self.size + 1)
        for r in self.rels:
            pts = self._route(r)
            c.arrow(pts, '#4A4A4A', 1.15, dash=r['dash'], head=r['parent_end'], tail=r['child_end'], size=10)
            if r['label']:
                (mx, my), _ = polyline_mid(pts)
                c.label(mx, my, r['label'], self.size - 2, color=MUTED, italic=True)
        for k in self.order:
            self._draw_table(c, self.tables[k])
        for x, y, w, h, text in self.notes:
            c.note(x, y, w, h, text, size=self.size - 1)
        return c.save(path)

    def _draw_table(self, c, t):
        s, rh = self.size, self.row_h
        fill, stroke = PALETTE[t['color']]
        x, y, w, h = t['x'], t['y'], t['w'], t['h']
        c.rect(x, y, w, h, fill='#FFFFFF', outline=stroke, width=1.3, radius=3)
        c.rect(x, y, w, rh + 3, fill=fill, outline=stroke, width=1.3, radius=3)
        c.text(x + w / 2, y + (rh + 3) / 2, t['title'], s + 1, True, anchor='mm')
        for i, (flag, name, typ) in enumerate(t['cols']):
            cy = y + rh * (i + 1) + 3 + rh / 2
            if flag:
                c.text(x + 6, cy, flag, s - 2, True, color='#8B3A00' if 'PK' in flag else '#2F5597', anchor='lm')
            c.text(x + 6 + t['flag_w'], cy, name, s, bold=flag.startswith('PK'), anchor='lm')
            c.text(x + w - 7, cy, typ, s - 1, color=MUTED, anchor='rm')
        c.polyline([(x + t['flag_w'] + 2, y + rh + 3), (x + t['flag_w'] + 2, y + h)], '#D0D0D0', 0.8)
