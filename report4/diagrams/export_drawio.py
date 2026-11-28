#!/usr/bin/env python3
"""Export every Report 4 figure as an editable draw.io file plus its PNG, into ../drawio/figure_<n>/.

One directory per figure (figure_1.1, figure_3.4.2, ...) holding fig_<n>_<name>.drawio and the PNG that draw.io
exports from it, so each directory can be linked from the report on its own (e.g. a Google Drive folder link).

The figure scripts draw through sawpdraw.core.Canvas. This script swaps in DrawioCanvas, which records the
same calls as draw.io cells (boxes, ellipses, text, edges with arrowheads) instead of painting pixels, runs
each fig_*.py unchanged, then lets the draw.io desktop CLI render the PNGs. The ERD (fig_2_1) is built
natively by export_erd_drawio.py (swimlane tables, edges attached to rows).

Usage: python3 diagrams/export_drawio.py [name-filter] [--no-png]
Needs Pillow (text metrics) and the draw.io desktop app (`drawio` on PATH) for the PNG step.
"""
import base64
import html
import math
import re
import runpy
import shutil
import subprocess
import sys
import tempfile
import zlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common  # noqa: E402
import sawpdraw.core as core  # noqa: E402
import sawpdraw.sequence, sawpdraw.classdiag, sawpdraw.erd  # noqa: E402,F401
from sawpdraw.classdiag import KINDS  # noqa: E402

OUT_DIR = common.SDD_DIR / 'drawio'

ARROWS = {  # Canvas head kind -> (draw.io arrow, fill)
    'filled': ('block', 1), 'open': ('open', 0), 'hollow': ('block', 0),
    'diamond': ('diamondThin', 1), 'odiamond': ('diamondThin', 0),
    'one': ('ERmandOne', 0), 'only_one': ('ERmandOne', 0), 'zero_one': ('ERzeroToOne', 0),
    'many': ('ERmany', 0), 'zero_many': ('ERzeroToMany', 0), 'one_many': ('ERoneToMany', 0),
}


def esc(s):
    return html.escape(str(s), quote=True)


def hexcol(c):
    return 'none' if c is None else (c if isinstance(c, str) else '#%02x%02x%02x' % tuple(c))


def num(v):
    return f'{v:.1f}'.rstrip('0').rstrip('.')


class DrawioCanvas(core.Canvas):
    def __init__(self, width, height, bg='#FFFFFF'):
        self.W, self.H, self.bg = float(width), float(height), bg
        self.cells, self.n = [], 1

    # ---------------------------------------------------------------- helpers
    def _id(self):
        self.n += 1
        return f'c{self.n}'

    def _vertex(self, x, y, w, h, style, value=''):
        self.cells.append(f'<mxCell id="{self._id()}" value="{esc(value)}" style="{style}" vertex="1" parent="1">'
                          f'<mxGeometry x="{num(x)}" y="{num(y)}" width="{num(w)}" height="{num(h)}" as="geometry"/></mxCell>')

    def _edge(self, pts, style, value=''):
        pts = [(float(x), float(y)) for x, y in pts]
        mid = ''.join(f'<mxPoint x="{num(x)}" y="{num(y)}"/>' for x, y in pts[1:-1])
        mid = f'<Array as="points">{mid}</Array>' if mid else ''
        self.cells.append(
            f'<mxCell id="{self._id()}" value="{esc(value)}" style="html=1;rounded=0;{style}" edge="1" parent="1">'
            f'<mxGeometry relative="1" as="geometry"><mxPoint x="{num(pts[0][0])}" y="{num(pts[0][1])}" as="sourcePoint"/>'
            f'<mxPoint x="{num(pts[-1][0])}" y="{num(pts[-1][1])}" as="targetPoint"/>{mid}</mxGeometry></mxCell>')

    @staticmethod
    def _stroke(color, width, dash):
        s = f'strokeColor={hexcol(color)};strokeWidth={num(width)};'
        if dash:
            s += f'dashed=1;dashPattern={num(dash[0])} {num(dash[1])};'
        return s

    @staticmethod
    def _font(size, bold=False, italic=False, color='#1F1F1F', mono=False):
        st = (1 if bold else 0) | (2 if italic else 0)
        fam = 'fontFamily=Courier New;' if mono else ''
        return f'fontSize={num(size)};fontStyle={st};fontColor={hexcol(color)};{fam}'

    # ---------------------------------------------------------------- low level
    def polyline(self, pts, color=core.INK, width=1.2, dash=None):
        self._edge(pts, 'endArrow=none;startArrow=none;' + self._stroke(color, width, dash))

    def polygon(self, pts, fill=None, outline=core.INK, width=1.2):
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        x0, y0 = min(xs), min(ys)
        w, h = max(max(xs) - x0, 1), max(max(ys) - y0, 1)
        path = f'<move x="{num(pts[0][0] - x0)}" y="{num(pts[0][1] - y0)}"/>' + ''.join(
            f'<line x="{num(px - x0)}" y="{num(py - y0)}"/>' for px, py in pts[1:]) + '<close/>'
        xml = (f'<shape name="p" w="{num(w)}" h="{num(h)}" aspect="variable" strokewidth="inherit">'
               f'<foreground><path>{path}</path><fillstroke/></foreground></shape>')
        raw = zlib.compressobj(9, zlib.DEFLATED, -15)
        enc = base64.b64encode(raw.compress(xml.encode()) + raw.flush()).decode()
        self._vertex(x0, y0, w, h, f'shape=stencil({enc});whiteSpace=wrap;html=1;fillColor={hexcol(fill)};'
                     + self._stroke(outline, width if outline else 0, None))

    def rect(self, x, y, w, h, fill=None, outline=core.INK, width=1.2, radius=0, dash=None):
        shape = f'rounded=1;absoluteArcSize=1;arcSize={num(radius * 2)};' if radius else 'rounded=0;'
        self._vertex(x, y, w, h, f'{shape}html=1;fillColor={hexcol(fill)};'
                     + self._stroke(outline, width if outline else 0, dash))

    def ellipse(self, x, y, w, h, fill=None, outline=core.INK, width=1.2):
        self._vertex(x, y, w, h, f'ellipse;html=1;fillColor={hexcol(fill)};' + self._stroke(outline, width, None))

    # ---------------------------------------------------------------- text
    def text(self, x, y, s, size=13, bold=False, italic=False, color=core.INK, anchor='la', mono=False):
        if s == '':
            return
        w = core.text_w(s, size, bold, italic, mono) + 6
        h = size * 1.3
        ax, ay = anchor[0], anchor[1]
        left = {'l': x - 3, 'm': x - w / 2, 'r': x - w + 3}[ax]
        top = {'a': y, 't': y, 'm': y - h / 2}.get(ay, y - h)
        align = {'l': 'left', 'm': 'center', 'r': 'right'}[ax]
        self._vertex(left, top, w, h, 'text;html=1;whiteSpace=nowrap;strokeColor=none;fillColor=none;'
                     f'verticalAlign=middle;align={align};spacing=0;spacingLeft=0;spacingRight=0;'
                     + self._font(size, bold, italic, color, mono), s)

    # ---------------------------------------------------------------- arrows
    def arrow(self, pts, color=core.INK, width=1.2, dash=None, head='filled', tail=None, size=9):
        st = 'edgeStyle=none;' + self._stroke(color, width, dash)
        for end, kind in (('end', head), ('start', tail)):
            if kind:
                name, fill = ARROWS[kind]
                st += f'{end}Arrow={name};{end}Fill={fill};{end}Size={num(max(size * 0.6, 4))};'
            else:
                st += f'{end}Arrow=none;'
        self._edge(pts, st)

    # ---------------------------------------------------------------- shapes
    @staticmethod
    def _rich(lines_t, lines_s, size, sub_size, sub_italic, title_color, bold):
        t = '<br>'.join(esc(l) for l in lines_t)
        s = '<br>'.join(esc(l) for l in lines_s)
        out = f'<b>{t}</b>' if bold and t else t
        if t and s:
            out += '<br>'
        if s:
            out += (f'<font style="font-size:{num(sub_size)}px" color="{core.MUTED}">'
                    f'{"<i>" if sub_italic else ""}{s}{"</i>" if sub_italic else ""}</font>')
        return out

    def box(self, x, y, w, h, title=None, subtitle=None, color='blue', radius=6, size=13, sub_size=None,
            bold=True, dash=None, width=1.3, align='center', valign='middle', title_color=core.INK, pad=6,
            sub_italic=False, fill=None, stroke=None):
        f, s = core.PALETTE.get(color, (color, core.INK))
        f, s = fill or f, stroke or s
        sub_size = sub_size or max(9, size - 2)
        lt = core.wrap(title, size, w - 2 * pad, bold) if title else []
        ls = core.wrap(subtitle, sub_size, w - 2 * pad, False, sub_italic) if subtitle else []
        arc = f'rounded=1;absoluteArcSize=1;arcSize={num(radius * 2)};' if radius else 'rounded=0;'
        self._vertex(x, y, w, h, f'{arc}html=1;whiteSpace=nowrap;fillColor={hexcol(f)};'
                     f'align={align};verticalAlign={valign};spacingLeft={pad};spacingRight={pad};spacingTop={pad};'
                     + self._stroke(s, width, dash) + self._font(size, False, False, title_color),
                     self._rich(lt, ls, size, sub_size, sub_italic, title_color, bold))

    def cylinder(self, x, y, w, h, fill='#E1D5E7', outline='#9673A6', width=1.3, title=None, subtitle=None, size=13):
        lt = core.wrap(title, size, w - 8, True) if title else []
        ls = core.wrap(subtitle, size - 2, w - 8) if subtitle else []
        self._vertex(x, y, w, h, f'shape=cylinder3;boundedLbl=1;backgroundOutline=1;size={num(min(h * 0.14, 10))};'
                     f'html=1;whiteSpace=nowrap;fillColor={hexcol(fill)};verticalAlign=middle;spacingTop=8;'
                     + self._stroke(outline, width, None) + self._font(size),
                     self._rich(lt, ls, size, size - 2, False, core.INK, True))

    def actor(self, cx, top, h=44, color=core.INK, width=1.4, label=None, size=12):
        w = h * 0.52
        self._vertex(cx - w / 2, top, w, h, 'shape=umlActor;verticalLabelPosition=bottom;verticalAlign=top;html=1;'
                     'outlineConnect=0;fillColor=#FFFFFF;' + self._stroke(color, width, None)
                     + self._font(size, True), label or '')

    def note(self, x, y, w, h, text, size=11, fill='#FFFBE6', outline='#B8A04B', width=1.0, align='left'):
        lines = core.wrap(text, size, w - 16)
        self._vertex(x, y, w, h, f'shape=note;size=10;html=1;whiteSpace=nowrap;fillColor={hexcol(fill)};'
                     f'align={align};verticalAlign=middle;spacingLeft=6;spacingRight=6;'
                     + self._stroke(outline, width, None) + self._font(size),
                     '<br>'.join(esc(l) for l in lines))

    # ---------------------------------------------------------------- output
    def save(self, path):
        p = Path(path).with_suffix('.drawio')
        p.parent.mkdir(parents=True, exist_ok=True)
        xml = (f'<mxfile host="app.diagrams.net"><diagram name="{esc(p.stem)}" id="{esc(p.stem)}">'
               f'<mxGraphModel dx="{num(self.W)}" dy="{num(self.H)}" grid="1" gridSize="10" page="1" '
               f'pageScale="1" pageWidth="{num(self.W)}" pageHeight="{num(self.H)}" background="{hexcol(self.bg)}" '
               f'math="0" shadow="0"><root><mxCell id="0"/><mxCell id="1" parent="0"/>'
               + ''.join(self.cells) + '</root></mxGraphModel></diagram></mxfile>')
        p.write_text(xml, encoding='utf-8')
        return str(p)


def figure_dir(name):
    """fig_3_4_2_record_attendance_seq.png -> drawio/figure_3.4.2"""
    num = re.match(r'fig_(\d+(?:_\d+)*)', name).group(1).replace('_', '.')
    return OUT_DIR / f'figure_{num}'


def native_class_render(self, path):
    """ClassDiagram.render for draw.io: every class is one container (header + attribute + operation cells) and
    every relation is an edge attached to its two classes, so moving a class in draw.io keeps its lines."""
    self.check(Path(path).stem)
    x0, y0, x1, y1 = self._bounds()
    c = DrawioCanvas(x1 + self.margin, y1 + self.margin)
    s = self.size
    lh = core.line_h(s - 1)

    def lines(items):
        return '<br>'.join(re.sub(r'^( +)', lambda m: '&nbsp;' * len(m.group(1)), esc(i)) for i in items)

    for k in self.order:
        b = self.boxes[k]
        fill, stroke = core.PALETTE[b['color']]
        italic = b['stereo'] in ('interface', 'abstract')
        head = ''
        if b['stereo']:
            head = f'<i><font style="font-size:{s - 1}px" color="#555555">«{esc(b["stereo"])}»</font></i><br>'
        name = f'<b>{"<i>" if italic else ""}{esc(b["name"])}{"</i>" if italic else ""}</b>'
        dash = 'dashed=1;dashPattern=6 4;' if b['dashed'] else ''
        tid = f'C_{k}'
        c.cells.append(
            f'<mxCell id="{tid}" value="{esc(head + name)}" style="swimlane;html=1;whiteSpace=nowrap;collapsible=0;'
            f'startSize={num(b["head_h"])};fillColor={fill};strokeColor={stroke};strokeWidth=1.3;rounded=0;'
            f'swimlaneFillColor=#FFFFFF;align=center;verticalAlign=middle;fontStyle=0;fontSize={s + 1};fontColor=#1F1F1F;{dash}" '
            f'vertex="1" parent="1"><mxGeometry x="{num(b["x"])}" y="{num(b["y"])}" width="{num(b["w"])}" '
            f'height="{num(b["h"])}" as="geometry"/></mxCell>')
        attr_h = len(b['attrs']) * lh + 8 if b['attrs'] else 8
        ops_h = len(b['ops']) * lh + 8 if b['ops'] else 8
        text = (f'html=1;whiteSpace=nowrap;align=left;verticalAlign=top;spacingLeft=9;spacingTop=4;'
                f'fontSize={s - 1};fontColor=#1F1F1F;')
        c.cells.append(
            f'<mxCell id="{tid}_a" value="{esc(lines(b["attrs"]))}" style="text;strokeColor=none;fillColor=none;{text}" '
            f'vertex="1" parent="{tid}"><mxGeometry y="{num(b["head_h"])}" width="{num(b["w"])}" height="{num(attr_h)}" as="geometry"/></mxCell>')
        c.cells.append(
            f'<mxCell id="{tid}_o" value="{esc(lines(b["ops"]))}" style="shape=partialRectangle;top=1;left=0;right=0;bottom=0;'
            f'strokeColor={stroke};strokeWidth=1;fillColor=none;{text}" vertex="1" parent="{tid}">'
            f'<mxGeometry y="{num(b["head_h"] + attr_h)}" width="{num(b["w"])}" height="{num(ops_h)}" as="geometry"/></mxCell>')

    for n, r in enumerate(self.rels, 1):
        dash, head, tail = KINDS[r['kind']]
        pts = self._route(r)
        A, B = self.boxes[r['a']], self.boxes[r['b']]
        ex, ey = (pts[0][0] - A['x']) / A['w'], (pts[0][1] - A['y']) / A['h']
        nx, ny = (pts[-1][0] - B['x']) / B['w'], (pts[-1][1] - B['y']) / B['h']
        st = ('edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;strokeColor=#333333;strokeWidth=1.2;'
              f'exitX={ex:.4f};exitY={ey:.4f};entryX={nx:.4f};entryY={ny:.4f};'
              f'fontSize={s - 2};fontStyle=2;labelBackgroundColor=#FFFFFF;')
        if dash:
            st += f'dashed=1;dashPattern={dash[0]} {dash[1]};'
        for end, kind in (('end', head), ('start', tail)):
            if kind:
                name_, fill_ = ARROWS[kind]
                st += f'{end}Arrow={name_};{end}Fill={fill_};{end}Size=8;'
            else:
                st += f'{end}Arrow=none;'
        wp = ''.join(f'<mxPoint x="{num(px)}" y="{num(py)}"/>' for px, py in pts[1:-1])
        wp = f'<Array as="points">{wp}</Array>' if wp else ''
        lx = 2 * r['label_t'] - 1
        eid = f'E{n}'
        c.cells.append(
            f'<mxCell id="{eid}" value="{esc(r["label"] or "")}" style="{st}" edge="1" parent="1" '
            f'source="C_{r["a"]}" target="C_{r["b"]}"><mxGeometry x="{lx:.3f}" relative="1" as="geometry">{wp}'
            f'<mxPoint x="{r["label_dx"]}" y="{r["label_dy"]}" as="offset"/></mxGeometry></mxCell>')
        length = sum(math.hypot(q[0] - p[0], q[1] - p[1]) for p, q in zip(pts, pts[1:])) or 1
        for mult, rel_x, seg in ((r['ma'], -1 + 2 * 28 / length, (pts[0], pts[1])),
                                 (r['mb'], 1 - 2 * 28 / length, (pts[-1], pts[-2]))):
            if mult:
                horiz = abs(seg[0][1] - seg[1][1]) < 1e-6
                off = 'y="-12"' if horiz else 'x="20"'
                c.cells.append(
                    f'<mxCell id="{eid}_{"a" if rel_x < 0 else "b"}" value="{esc(mult)}" style="edgeLabel;html=1;'
                    f'align=center;verticalAlign=middle;resizable=0;points=[];fontSize={s - 2};labelBackgroundColor=none;" '
                    f'vertex="1" connectable="0" parent="{eid}"><mxGeometry x="{rel_x:.3f}" relative="1" as="geometry">'
                    f'<mxPoint {off} as="offset"/></mxGeometry></mxCell>')

    for x, y, w, h, t, todo in self.notes:
        if todo:
            c.note(x, y, w, h, t, size=s - 1, fill='#FDECEA', outline='#C0392B')
        else:
            c.note(x, y, w, h, t, size=s - 1)
    for x, y, t, size, bold, italic, color, anchor in self.texts:
        c.text(x, y, t, size, bold, italic, color, anchor)
    return c.save(path)


def install():
    core.Canvas = DrawioCanvas
    sawpdraw.classdiag.ClassDiagram.render = native_class_render
    for m in (sawpdraw.sequence, sawpdraw.classdiag, sawpdraw.erd):
        m.Canvas = DrawioCanvas

    def out(name):                      # figure scripts ask for images/<name>; we want drawio/figure_<n>/<name>
        d = figure_dir(name)
        d.mkdir(parents=True, exist_ok=True)
        return str(d / name)
    common.out = out


def export_pngs(flt=''):
    """draw.io's recursive export flattens the output, so export to a temp folder and move each PNG back."""
    sources = sorted(p for p in OUT_DIR.glob('figure_*/*.drawio') if flt in p.name)
    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp) / 'in'
        for p in sources:
            (src / p.parent.name).mkdir(parents=True, exist_ok=True)
            shutil.copy(p, src / p.parent.name / p.name)
        subprocess.run(['drawio', '-x', '-f', 'png', '-s', '2', '-b', '10', '-r', '-o', tmp, str(src), '--no-sandbox'],
                       check=False, capture_output=True)
        for p in sources:
            png = Path(tmp) / p.with_suffix('.png').name
            if png.exists():
                shutil.move(str(png), p.with_suffix('.png'))
            else:
                print('no PNG for', p.name)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    flt = args[0] if args else ''
    install()
    failed = []
    scripts = sorted(p for p in HERE.glob('fig_*.py') if flt in p.name)
    for p in scripts:
        if p.name == 'fig_2_1_erd.py':
            p = HERE / 'export_erd_drawio.py'      # native ERD, not the recorded one
        elif p.name == 'fig_1_2_2_backend_packages.py':
            p = HERE / 'export_backend_packages_drawio.py'   # native draw.io, styled like the team's Figure 1.2.1
        try:
            runpy.run_path(str(p), run_name='__main__')
            print('ok    ', p.name)
        except Exception as e:                      # keep going, report at the end
            failed.append(p.name)
            print('FAILED', p.name, repr(e))
    if '--no-png' not in sys.argv:
        export_pngs(flt)
    print(f'{len(scripts) - len(failed)}/{len(scripts)} figures exported to {OUT_DIR}')
    sys.exit(1 if failed else 0)


if __name__ == '__main__':
    main()
