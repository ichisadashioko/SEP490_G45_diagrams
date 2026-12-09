"""Tiny draw.io writer for the SRS figures (workflows, use case diagrams, screen flow, ERD).

Style rule (README.md, "Diagram rules"): black and white only. No fill or background colour is set on
any cell; stroke and font colours are draw.io's `default`, so a figure follows the viewer's theme and exports
as black on white (light) or white on black (draw.io dark theme).

Usage in a figure script:
    d = Diagram('Title')
    a = d.act(x, y, 'Text')            # positions are cell centres
    d.edge(a, b, 'label', exit='bottom', entry='top', points=[(x, y)])
    d.save(Path('fig.drawio')); d.export_png(Path('fig.drawio'))
"""
from __future__ import annotations

import subprocess
import tempfile
from pathlib import Path
from xml.sax.saxutils import escape

INK = "strokeColor=default;fontColor=default;fillColor=none;"
# The only fills allowed (README.md, "Diagram rules": the only fills):
FILL_BLUE = "#dae8fc"   # workflow action blocks, use case ellipses, use-case-list notes
FILL_RED = "#f8cecc"    # workflow decision and merge diamonds
TEXT = "fontFamily=Helvetica;fontSize=12;whiteSpace=wrap;html=1;"
SIDES = {"top": (0.5, 0), "bottom": (0.5, 1), "left": (0, 0.5), "right": (1, 0.5)}


class Diagram:
    def __init__(self, title: str | None = None):
        self.cells: list[str] = []
        self.n = 1
        self.title = title

    def _id(self) -> str:
        self.n += 1
        return f"c{self.n}"

    def vertex(self, x: float, y: float, w: float, h: float, value: str, style: str, centre: bool = True,
               fill: str | None = None) -> str:
        cid = self._id()
        ink = INK.replace("fillColor=none;", f"fillColor={fill};") if fill else INK
        if centre:
            x, y = x - w / 2, y - h / 2
        self.cells.append(
            f'<mxCell id="{cid}" value="{escape(value, {chr(34): "&quot;"})}" style="{ink}{TEXT}{style}" vertex="1" parent="1">'
            f'<mxGeometry x="{x:.0f}" y="{y:.0f}" width="{w:.0f}" height="{h:.0f}" as="geometry"/></mxCell>')
        return cid

    # --- activity diagram shapes -------------------------------------------------------------
    def lane(self, x0: float, x1: float, y0: float, y1: float, name: str) -> str:
        return self.vertex(x0, y0, x1 - x0, y1 - y0, name,
                           "swimlane;startSize=30;fontStyle=1;swimlaneFillColor=none;rounded=0;", centre=False)

    def heading(self, x0: float, y0: float, w: float, text: str) -> str:
        return self.vertex(x0, y0, w, 30, text, "text;strokeColor=none;align=center;verticalAlign=middle;"
                                               "fontSize=15;fontStyle=1;", centre=False)

    def act(self, x: float, y: float, text: str, w: float = 210, h: float = 48) -> str:
        return self.vertex(x, y, w, h, text, "rounded=1;arcSize=20;", fill=FILL_BLUE)

    def dec(self, x: float, y: float, text: str, w: float = 190, h: float = 80) -> str:
        return self.vertex(x, y, w, h, text, "rhombus;", fill=FILL_RED)

    def merge(self, x: float, y: float) -> str:
        return self.vertex(x, y, 30, 30, "", "rhombus;", fill=FILL_RED)

    def start(self, x: float, y: float) -> str:
        return self.vertex(x, y, 44, 44, "Start", "ellipse;fontSize=10;")

    def end(self, x: float, y: float) -> str:
        return self.vertex(x, y, 44, 44, "End", "ellipse;shape=doubleEllipse;fontSize=10;")

    def flow_final(self, x: float, y: float) -> str:
        """Flow final node: ends one branch only (circle with a cross)."""
        return self.vertex(x, y, 30, 30, "", "shape=sumEllipse;perimeter=ellipsePerimeter;")

    def bar(self, x0: float, x1: float, y: float) -> str:
        """Fork/join bar: a thick line in the stroke colour (no fill)."""
        return self.vertex(x0, y - 3, x1 - x0, 6, "", "line;strokeWidth=5;perimeter=none;", centre=False)

    def note(self, x: float, y: float, text: str, w: float = 200, h: float = 50) -> str:
        return self.vertex(x, y, w, h, text, "shape=note;size=12;fontSize=10;align=left;spacingLeft=6;")

    # --- use case diagrams -----------------------------------------------------------------------
    def actor(self, x: float, y: float, name: str, w: float = 30, h: float = 56, side: str = "bottom") -> str:
        """UML stick figure centred at (x, y); the name sits on one line under it (side="bottom") or to its
        left (side="left"), out of the way of associations that leave from its feet."""
        pos = ("verticalLabelPosition=bottom;verticalAlign=top;labelPosition=center;align=center;"
               if side == "bottom" else
               "verticalLabelPosition=middle;verticalAlign=middle;labelPosition=left;align=right;spacingRight=6;")
        return self.vertex(x, y, w, h, name, f"shape=umlActor;{pos}whiteSpace=nowrap;fontStyle=1;")

    def usecase(self, x: float, y: float, text: str, w: float = 250, h: float = 40) -> str:
        return self.vertex(x, y, w, h, text, "ellipse;fontSize=11;spacingLeft=8;spacingRight=8;", fill=FILL_BLUE)

    def boundary(self, x0: float, y0: float, w: float, h: float, name: str, align: str = "center") -> str:
        return self.vertex(x0, y0, w, h, name, f"rounded=0;verticalAlign=top;align={align};fontStyle=1;"
                                               "spacingTop=6;spacingLeft=10;", centre=False)

    # --- screen flow / ERD -----------------------------------------------------------------------
    def box(self, x: float, y: float, text: str, w: float = 170, h: float = 44, bold: bool = False,
            fill: str | None = None) -> str:
        return self.vertex(x, y, w, h, text, "rounded=1;arcSize=12;" + ("fontStyle=1;" if bold else ""), fill=fill)

    def entity(self, x0: float, y0: float, name: str, fields: list[str], w: float = 190) -> str:
        """ERD table: bold name on top, a rule, then one field per line (PK / FK marked in front)."""
        h = 30 + 16 * len(fields) + 8
        body = "<br>".join(fields)
        value = (f'<div style="text-align:center;font-weight:bold;padding:2px 0 4px 0;'
                 f'border-bottom:1px solid currentColor;">{name}</div>'
                 f'<div style="text-align:left;padding:3px 0 0 6px;line-height:16px;font-size:11px;">{body}</div>')
        return self.vertex(x0, y0, w, h, value, "rounded=0;verticalAlign=top;align=left;spacing=0;"
                                                "overflow=hidden;", centre=False)

    def rel(self, x: float, y: float, text: str, w: float = 96, h: float = 40) -> str:
        """Chen-style relationship diamond for the conceptual ERD."""
        return self.vertex(x, y, w, h, text, "rhombus;fontSize=10;")

    def text(self, x: float, y: float, text: str, w: float = 40, h: float = 18) -> str:
        return self.vertex(x, y, w, h, text, "text;strokeColor=none;align=center;verticalAlign=middle;"
                                             "fontSize=10;whiteSpace=nowrap;")

    # --- edges ---------------------------------------------------------------------------------
    def edge(self, src, dst, label: str = "", exit: str | tuple | None = None,
             entry: str | tuple | None = None, points: list[tuple[float, float]] | None = None,
             dashed: bool = False, arrow: str = "block", style: str = "",
             label_offset: tuple[float, float] | None = None, mask: bool = False,
             straight: bool = False, start_arrow: str | None = None,
             label_pos: float | None = None) -> str:
        """src/dst: a cell id, or an (x, y) point (e.g. a spot on a fork/join bar, which has no perimeter).

        mask=True centres the label on the line with an opaque, theme-following background (draw.io
        `default`), so the line never crosses the letters (README.md, "Diagram rules": no text crossed by a line).
        straight=True draws a straight segment (use-case associations, ERD relationships)."""
        cid = self._id()
        bg = "labelBackgroundColor=default;spacing=3;" if mask else "labelBackgroundColor=none;"
        route = "edgeStyle=none;" if straight else "edgeStyle=orthogonalEdgeStyle;"
        s = (f"{route}rounded=0;html=1;{bg}fontSize=10;"
             f"strokeColor=default;fontColor=default;endArrow={arrow};endFill=1;endSize=7;")
        if start_arrow:
            s += f"startArrow={start_arrow};startFill=0;startSize=10;"
        if dashed:
            s += "dashed=1;"
        for key, side in (("exit", exit), ("entry", entry)):
            if side is not None:
                px, py = SIDES[side] if isinstance(side, str) else side
                s += f"{key}X={px};{key}Y={py};{key}Dx=0;{key}Dy=0;"
        s += style
        pts = "".join(f'<mxPoint x="{px:.0f}" y="{py:.0f}"/>' for px, py in points or [])
        inner = f'<Array as="points">{pts}</Array>' if pts else ""
        ends = ""
        if isinstance(src, tuple):
            inner += f'<mxPoint x="{src[0]:.0f}" y="{src[1]:.0f}" as="sourcePoint"/>'
        else:
            ends += f' source="{src}"'
        if isinstance(dst, tuple):
            inner += f'<mxPoint x="{dst[0]:.0f}" y="{dst[1]:.0f}" as="targetPoint"/>'
        else:
            ends += f' target="{dst}"'
        if label_offset:
            inner += f'<mxPoint x="{label_offset[0]:.0f}" y="{label_offset[1]:.0f}" as="offset"/>'
        at = f' x="{label_pos}"' if label_pos is not None else ""  # -1 = source end, 0 = middle, 1 = target end
        geo = f'<mxGeometry{at} relative="1" as="geometry">{inner}</mxGeometry>'
        self.cells.append(f'<mxCell id="{cid}" value="{escape(label)}" style="{s}" edge="1" parent="1"{ends}>'
                          f'{geo}</mxCell>')
        return cid

    # --- output --------------------------------------------------------------------------------
    def xml(self) -> str:
        body = "".join(self.cells)
        return ('<mxfile host="srsdraw"><diagram name="Page-1" id="p1"><mxGraphModel grid="0" page="0" '
                'background="none"><root><mxCell id="0"/><mxCell id="1" parent="0"/>'
                f"{body}</root></mxGraphModel></diagram></mxfile>\n")

    def save(self, path: Path) -> Path:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(self.xml(), encoding="utf-8")
        return path


def export_png(src: Path, scale: int = 2) -> Path:
    """Export with the draw.io desktop CLI in the light theme: black on white."""
    out = src.with_suffix(".png")
    with tempfile.TemporaryDirectory() as tmp:
        tmp_png = Path(tmp) / out.name
        cmd = ["drawio", "-x", "-f", "png", "-s", str(scale), "-b", "12", "-o", str(tmp_png), str(src), "--no-sandbox"]
        for attempt in (1, 2):                         # draw.io sometimes hangs: stop it and try once more
            try:
                r = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
                break
            except subprocess.TimeoutExpired:
                if attempt == 2:
                    raise RuntimeError(f"draw.io export of {src.name} timed out twice")
        if not tmp_png.exists():
            raise RuntimeError(f"draw.io export failed: {r.stderr[-500:]}")
        if out.exists():
            out.chmod(0o644)
        out.write_bytes(tmp_png.read_bytes())
    return out
