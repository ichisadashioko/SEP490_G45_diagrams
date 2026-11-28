"""UML sequence diagrams with automatic layout.

    sd = Sequence()
    sd.actor('u', 'Teacher')
    sd.part('fe', 'AttendancePage', 'React page', color='blue')
    sd.part('api', 'AttendanceController', 'controller')
    sd.db('db', 'SQL Server')
    sd.call('u', 'fe', 'open attendance')
    with sd.alt('sheet is editable') as alt:
        sd.call('fe', 'api', 'PUT /api/attendance/classes/{id}/sheet')
        sd.ret('api', 'fe', '200 OK, MSG18')
        alt.else_('locked')
        sd.ret('api', 'fe', '409, MSG19')
    sd.render('out.png')

`call` activates the callee until its matching `ret`; messages are numbered
"1:", "2:", ... like the sample report.
"""
from contextlib import contextmanager
from pathlib import Path

from .core import Canvas, PALETTE, INK, MUTED, text_w, wrap, line_h, rgb

LIFELINE = '#8A8A8A'
FRAME = '#5A5A5A'


class _Frag:
    def __init__(self, seq, fid):
        self.seq, self.fid = seq, fid

    def else_(self, cond):
        self.seq.events.append(('else', self.fid, cond))


class Sequence:
    def __init__(self, size=14, max_label_w=190, min_gap=28, margin=18, numbered=True):
        self.size = size
        self.max_label_w = max_label_w
        self.min_gap = min_gap
        self.margin = margin
        self.numbered = numbered
        self.parts, self.idx, self.events = [], {}, []
        self._n = 0
        self._fid = 0

    # ---------------------------------------------------------- participants
    LAYER = {'actor': 0, 'ui': 1, 'controller': 2, 'service': 3, 'repository': 4, 'database': 5, 'other': 9}
    COLOR_LAYER = {'blue': 'ui', 'orange': 'controller', 'green': 'service', 'yellow': 'repository'}

    def _add(self, pid, name, stereo, kind, color):
        layer = 'actor' if kind == 'actor' else 'database' if kind == 'db' else self.COLOR_LAYER.get(color, 'other')
        self.idx[pid] = len(self.parts)
        self.parts.append(dict(id=pid, name=name, stereo=stereo, kind=kind, color=color, layer=layer))

    def actor(self, pid, name):
        self._add(pid, name, None, 'actor', None)

    def part(self, pid, name, stereo=None, color='orange'):
        self._add(pid, name, stereo, 'box', color)

    def db(self, pid, name, stereo=None):
        self._add(pid, name, stereo, 'db', 'purple')

    # ---------------------------------------------------------- events
    def _num(self, text):
        if not self.numbered:
            return text
        self._n += 1
        return f'{self._n}:\u00a0{text}'          # keep the number with the first word

    def call(self, a, b, text, activate=True, todo=False):
        """todo=True: this call does not exist in the current implementation (or is done by the wrong layer)"""
        self.events.append(('msg', a, b, self._num(text), 'call', activate, todo))

    def send(self, a, b, text):
        """Asynchronous message (open arrowhead, no activation)."""
        self.events.append(('msg', a, b, self._num(text), 'async', False, False))

    def ret(self, a, b, text='', todo=False):
        self.events.append(('msg', a, b, self._num(text) if text else '', 'ret', False, todo))

    def self_call(self, a, text):
        self.events.append(('self', a, self._num(text)))

    def note(self, a, text, b=None, width=None, todo=False):
        """todo=True: a note about an implementation that has to be changed (drawn in red)"""
        self.events.append(('note', a, b or a, ('TO BE MODIFIED – ' + text) if todo else text, width, todo))

    def space(self, h=10):
        self.events.append(('space', h))

    @contextmanager
    def frag(self, kind, cond=None):
        self._fid += 1
        fid = self._fid
        self.events.append(('start', fid, kind, cond))
        yield _Frag(self, fid)
        self.events.append(('end', fid))

    def alt(self, cond):
        return self.frag('alt', cond)

    def opt(self, cond):
        return self.frag('opt', cond)

    def loop(self, cond):
        return self.frag('loop', cond)

    # ---------------------------------------------------------- layout
    def _header(self, p):
        s = self.size
        if p['kind'] == 'actor':
            lines = wrap(p['name'], s, 130, True)
            w = max(60, max(text_w(l, s, True) for l in lines) + 16)
            h = 40 + len(lines) * line_h(s)
            return w, h, lines, []
        name_lines = wrap(p['name'], s, 170, True)
        st_lines = wrap(p['stereo'], s - 2, 170, False, True) if p['stereo'] else []
        w = max([text_w(l, s, True) for l in name_lines] + [text_w(l, s - 2, False, True) for l in st_lines]) + 22
        w = max(w, 96)
        h = len(name_lines) * line_h(s) + len(st_lines) * line_h(s - 2) + 16
        if p['kind'] == 'db':
            h += 16
            w = max(w, 96)
        return w, h, name_lines, st_lines

    def _label_lines(self, text):
        return wrap(text, self.size - 1, self.max_label_w) if text else []

    # ---------------------------------------------------------- pattern check
    ALLOWED = {('actor', 'ui'), ('ui', 'controller'), ('controller', 'service'), ('service', 'service'),
               ('service', 'repository'), ('repository', 'database')}

    def check(self, name=''):
        """Check the layered pattern UI -> API controller -> service -> repository -> database."""
        L = lambda pid: self.parts[self.idx[pid]]['layer']
        issues = []
        ranks = [self.LAYER[p['layer']] for p in self.parts]
        if ranks != sorted(ranks):
            issues.append('lifelines are not ordered actor, UI, controller, service, repository, database')
        for p in self.parts:
            if p['layer'] == 'other':
                issues.append(f'lifeline {p["name"]} is outside the five layers')
        have = {p['layer'] for p in self.parts}
        for need in ('ui', 'controller', 'service', 'repository', 'database'):
            if need not in have:
                issues.append(f'no {need} lifeline')
        state, snaps, opened = dict(db=False, open=False), [], None
        for ev in self.events:
            if ev[0] == 'start':
                snaps.append(dict(state))
            elif ev[0] == 'else':
                state = dict(snaps[-1])
            elif ev[0] == 'end':
                snaps.pop()
            elif ev[0] == 'msg' and ev[1] != ev[2]:
                a, b, style = ev[1], ev[2], ev[4]
                la, lb = L(a), L(b)
                label = ev[3][:50]
                if style == 'ret':
                    if (lb, la) not in self.ALLOWED:
                        issues.append(f'return {la} -> {lb} ({label})')
                    if la == 'repository' and lb == 'service':
                        if state['open'] and not state['db']:
                            issues.append(f'repository returns without a database access ({label})')
                        state = dict(db=False, open=False)
                else:
                    if (la, lb) not in self.ALLOWED:
                        issues.append(f'call {la} -> {lb} ({label})')
                    if la == 'service' and lb == 'repository':
                        state['open'] = True
                    if la == 'repository' and lb == 'database':
                        state['db'] = True
        print(f'  {name}: ' + ('follows UI -> controller -> service -> repository -> database'
                               if not issues else '') + ''.join('\n    ! ' + i for i in issues))
        return not issues

    def render(self, path):
        self.check(Path(path).stem)
        s = self.size
        n = len(self.parts)
        heads = [self._header(p) for p in self.parts]
        head_h = max(h for _, h, _, _ in heads)
        widths = [w for w, _, _, _ in heads]
        lab = s - 1
        lh = line_h(lab)

        # ---- horizontal spacing
        gaps = [(widths[i] + widths[i + 1]) / 2 + self.min_gap for i in range(n - 1)]
        needs = []
        self_extra = [0.0] * n
        for ev in self.events:
            if ev[0] == 'msg' and ev[1] != ev[2]:
                i, j = sorted((self.idx[ev[1]], self.idx[ev[2]]))
                lines = self._label_lines(ev[3])
                lw = max([text_w(l, lab) for l in lines] or [0])
                needs.append((j - i, i, j, lw + 30))
            elif ev[0] == 'self':
                i = self.idx[ev[1]]
                lines = self._label_lines(ev[2])
                lw = max([text_w(l, lab) for l in lines] or [0])
                self_extra[i] = max(self_extra[i], lw + 46)
            elif ev[0] == 'note':
                i, j = sorted((self.idx[ev[1]], self.idx[ev[2]]))
                nw = ev[4] or min(240, max(text_w(l, lab) for l in wrap(ev[3], lab, 240)) + 20)
                if i == j:
                    if i < n - 1:
                        needs.append((1, i, i + 1, nw / 2 + widths[i + 1] / 2 + 10))
                else:
                    needs.append((j - i, i, j, nw - 30))
        for i in range(n - 1):
            if self_extra[i]:
                needs.append((1, i, i + 1, self_extra[i] + 12))
        for span, i, j, req in sorted(needs):
            cur = sum(gaps[i:j])
            if cur < req:
                add = (req - cur) / span
                for k in range(i, j):
                    gaps[k] += add

        # fragment nesting depth (for horizontal padding)
        depth_below, stack = {}, []
        for ev in self.events:
            if ev[0] == 'start':
                stack.append(ev[1])
                depth_below.setdefault(ev[1], 0)
            elif ev[0] == 'end':
                fid = stack.pop()
                for k, outer in enumerate(reversed(stack)):
                    depth_below[outer] = max(depth_below.get(outer, 0), depth_below[fid] + k + 1)
        max_depth = max(depth_below.values(), default=-1) + 1

        left_pad = 26 + 9 * max_depth if max_depth else 0
        xs = [self.margin + max(widths[0] / 2, left_pad + 6)]
        for g in gaps:
            xs.append(xs[-1] + g)

        # ---- vertical pass
        y = self.margin + head_h + 22
        depth = [0] * n
        bars = []                       # (participant, y0, y1, level)
        open_bars = [[] for _ in range(n)]
        draw_msgs, draw_selfs, draw_notes = [], [], []
        frags, frag_open, frag_parts = {}, [], {}
        BAR = 5.5                        # half width of an activation bar

        def touch(pi):
            for fid in frag_open:
                frag_parts[fid].add(pi)

        def edge(pi, toward_right):
            lvl = depth[pi]
            if lvl == 0 or self.parts[pi]['kind'] == 'actor':
                return xs[pi]
            cx = xs[pi] + (lvl - 1) * 5
            return cx + BAR if toward_right else cx - BAR

        for ev in self.events:
            kind = ev[0]
            if kind == 'msg':
                _, a, b, text, style, activate, todo = ev
                ia, ib = self.idx[a], self.idx[b]
                touch(ia), touch(ib)
                avail = abs(xs[ib] - xs[ia]) - 30
                lines = wrap(text, lab, max(self.max_label_w, avail)) if text else []
                ty = y
                ay = y + len(lines) * lh + 5
                right = ib > ia
                x0 = edge(ia, right)
                if style == 'ret':
                    if open_bars[ia] and self.parts[ia]['kind'] != 'actor':
                        y0, lvl, _ = open_bars[ia].pop()
                        bars.append((ia, y0, ay, lvl))
                        depth[ia] -= 1
                    x1 = edge(ib, not right)
                else:
                    if activate and self.parts[ib]['kind'] != 'actor':
                        top_bar = open_bars[ib][-1] if open_bars[ib] else None
                        # a further call from the same caller continues the open activation
                        if not (top_bar and top_bar[2] == ia):
                            depth[ib] += 1
                            open_bars[ib].append((ay, depth[ib], ia))
                    x1 = edge(ib, not right)
                draw_msgs.append((x0, x1, ay, ty, lines, style, todo))
                y = ay + 13
            elif kind == 'self':
                _, a, text = ev
                ia = self.idx[a]
                touch(ia)
                lines = self._label_lines(text)
                y0 = y + 2
                y_dep = y0 + 6
                y_arr = y_dep + max(len(lines) * lh, 16) + 2
                xb = edge(ia, True)
                lvl = depth[ia] + 1
                bar_right = xs[ia] + (lvl - 1) * 5 + BAR
                bars.append((ia, y_arr - 3, y_arr + 15, lvl))
                lx = max(xb, bar_right) + 24
                draw_selfs.append((xb, y0, y_dep, y_arr, bar_right, lx, lines))
                y = y_arr + 26
            elif kind == 'note':
                _, a, b, text, width, todo = ev
                ia, ib = sorted((self.idx[a], self.idx[b]))
                touch(ia), touch(ib)
                nw = width or min(240, max(text_w(l, lab) for l in wrap(text, lab, 240)) + 20)
                if ia != ib:
                    nw = max(nw, xs[ib] - xs[ia] + 40)
                lines = wrap(text, lab, nw - 16)
                nh = len(lines) * lh + 12
                cx = (xs[ia] + xs[ib]) / 2
                draw_notes.append((cx - nw / 2, y + 2, nw, nh, lines, todo))
                y += nh + 14
            elif kind == 'space':
                y += ev[1]
            elif kind == 'start':
                _, fid, fkind, cond = ev
                y += 4
                frags[fid] = dict(kind=fkind, cond=cond, top=y, elses=[], bottom=None,
                                  snap=[list(b) for b in open_bars])
                frag_open.append(fid)
                frag_parts[fid] = set()
                y += 30
            elif kind == 'else':
                _, fid, cond = ev
                y += 2
                frags[fid]['elses'].append((y, cond))
                # branches are exclusive: restore the activations that were open when the fragment began
                snap = frags[fid]['snap']
                for pi in range(n):
                    for b in open_bars[pi]:
                        if b not in snap[pi]:
                            bars.append((pi, b[0], y, b[1]))
                    restored = [b if b in open_bars[pi] else (y + 2, b[1], b[2]) for b in snap[pi]]
                    open_bars[pi] = restored
                    depth[pi] = len(restored)
                y += 26
            elif kind == 'end':
                fid = ev[1]
                y += 4
                frags[fid]['bottom'] = y
                frag_open.remove(fid)
                y += 12
        for pi in range(n):
            while open_bars[pi]:
                y0, lvl, _ = open_bars[pi].pop()
                bars.append((pi, y0, y - 4, lvl))
        bottom = y + 8

        # fragment horizontal extents
        right_extent = xs[-1] + widths[-1] / 2
        for fid, f in frags.items():
            ps = frag_parts.get(fid) or {0, n - 1}
            pad = 26 + 9 * depth_below.get(fid, 0)
            lo, hi = min(ps), max(ps)
            f['left'] = xs[lo] - pad - (8 if lo == 0 else 0)
            f['right'] = xs[hi] + pad + (self_extra[hi] if hi == n - 1 else 0) + (8 if hi == n - 1 else 0)
            label_w = text_w(f['kind'], s - 2, True) + 22 + text_w(f'[{f["cond"]}]', s - 2) + 16
            f['right'] = max(f['right'], f['left'] + label_w)
            right_extent = max(right_extent, f['right'])
        for xb, y0, y_dep, y_arr, bar_right, lx, lines in draw_selfs:
            right_extent = max(right_extent, lx + 12 + max([text_w(l, lab) for l in lines] or [0]))
        for x, y0, w, h, _, _t in draw_notes:
            right_extent = max(right_extent, x + w)
        width = right_extent + self.margin
        height = bottom + self.margin

        # ---- draw
        c = Canvas(width, height)
        top = self.margin
        for p, x, (w, h, nl, sl) in zip(self.parts, xs, heads):
            self._draw_header(c, p, x, top, w, head_h, nl, sl)
            c.polyline([(x, top + head_h), (x, bottom)], LIFELINE, 1.0, dash=(5, 4))
        for pi, y0, y1, lvl in sorted(bars, key=lambda b: b[3]):
            cx = xs[pi] + (lvl - 1) * 5
            fill, stroke = PALETTE.get(self.parts[pi]['color'] or 'gray')
            c.rect(cx - BAR, y0, 2 * BAR, max(6, y1 - y0), fill='#FFFFFF', outline=stroke, width=1.1)
            c.rect(cx - BAR + 1, y0 + 1, 2 * BAR - 2, max(4, y1 - y0 - 2), fill=fill, outline=None)
        for fid, f in sorted(frags.items(), key=lambda kv: kv[0]):
            self._draw_frag(c, f)
        for x0, x1, ay, ty, lines, style, todo in draw_msgs:
            red = '#C0392B'
            if style == 'ret':
                c.arrow([(x0, ay), (x1, ay)], red if todo else '#333333', 1.1, dash=(6, 4), head='open', size=9)
            elif style == 'async':
                c.arrow([(x0, ay), (x1, ay)], INK, 1.2, head='open', size=9)
            else:
                c.arrow([(x0, ay), (x1, ay)], red if todo else INK, 1.3, head='filled', size=10)
            mid = (x0 + x1) / 2
            for k, ln in enumerate(lines):
                lw = text_w(ln, lab)
                c.rect(mid - lw / 2 - 2, ty + k * lh, lw + 4, lh, fill='#FFFFFF', outline=None)
                c.text(mid, ty + k * lh + lh / 2, ln, lab, color=red if todo else INK, anchor='mm')
        for xb, y0, y_dep, y_arr, bar_right, lx, lines in draw_selfs:
            c.polyline([(xb, y_dep), (lx, y_dep), (lx, y_arr)], INK, 1.3)
            c.arrow([(lx, y_arr), (bar_right, y_arr)], INK, 1.3, head='filled', size=10)
            for k, ln in enumerate(lines):
                lw = text_w(ln, lab)
                c.rect(lx + 6, y0 + k * lh, lw + 4, lh, fill='#FFFFFF', outline=None)
                c.text(lx + 8, y0 + k * lh + lh / 2, ln, lab, anchor='lm')
        for x, y0, w, h, lines, todo in draw_notes:
            if todo:
                c.note(x, y0, w, h, '\n'.join(lines), size=lab, fill='#FDECEA', outline='#C0392B')
            else:
                c.note(x, y0, w, h, '\n'.join(lines), size=lab)
        return c.save(path)

    def _draw_header(self, c, p, x, top, w, head_h, name_lines, st_lines):
        s = self.size
        if p['kind'] == 'actor':
            c.actor(x, top + 2, 34)
            c.text_lines(x, top + 40, name_lines, s, True, align='center')
            return
        if p['kind'] == 'db':
            th = len(name_lines) * line_h(s) + len(st_lines) * line_h(s - 2)
            c.cylinder(x - w / 2, top, w, head_h, fill=PALETTE['purple'][0], outline=PALETTE['purple'][1])
            ty = top + 14 + (head_h - 14 - th) / 2
            ty += c.text_lines(x, ty, name_lines, s, True, align='center')
            c.text_lines(x, ty, st_lines, s - 2, italic=True, color=MUTED, align='center')
            return
        fill, stroke = PALETTE[p['color']]
        c.rect(x - w / 2, top, w, head_h, fill=fill, outline=stroke, width=1.3, radius=3)
        th = len(name_lines) * line_h(s) + len(st_lines) * line_h(s - 2)
        ty = top + (head_h - th) / 2
        ty += c.text_lines(x, ty, st_lines, s - 2, italic=True, color=MUTED, align='center')
        c.text_lines(x, ty, name_lines, s, True, align='center')

    def _draw_frag(self, c, f):
        s = self.size - 2
        x0, x1, y0, y1 = f['left'], f['right'], f['top'], f['bottom']
        c.rect(x0, y0, x1 - x0, y1 - y0, fill=None, outline=FRAME, width=1.2)
        kw = text_w(f['kind'], s, True) + 14
        c.polygon([(x0, y0), (x0 + kw + 6, y0), (x0 + kw + 6, y0 + 12), (x0 + kw, y0 + 20), (x0, y0 + 20)],
                  fill='#F2F2F2', outline=FRAME, width=1.0)
        c.text(x0 + 7, y0 + 10, f['kind'], s, True, anchor='lm')
        if f['cond']:
            c.label(x0 + kw + 12, y0 + 10, f'[{f["cond"]}]', s, color='#333333', anchor='lm')
        for ey, cond in f['elses']:
            c.polyline([(x0, ey), (x1, ey)], FRAME, 1.1, dash=(6, 4))
            if cond:
                c.label(x0 + 8, ey + 12, f'[{cond}]', s, color='#333333', anchor='lm')
