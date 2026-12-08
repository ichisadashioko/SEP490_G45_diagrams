"""Report 4, Figure 1.1.1 SAWP System Architecture - production setup in the APPLICATION SERVER block.

Source: the team's draw.io file on Drive (id 1PuEHMUCYAkUWnBhS-emNhAp6EwK8Dxiq), page "system archi"
(id 4UAjpdcfmL5Fd3A_sHkr), downloaded 26/11/2026 as original_20261126_<sha>.drawio (read-only). The page "RP4"
that the shared link opens is an older version of the figure and is not touched.

Only the middle block (APPLICATION SERVER) changes; the client layer and the storage / external services
block keep their content and style. The block showed the development setup:
  - "sawp-frontend: React + Vite :5173" is the Vite dev server and "/api (Vite dev proxy)" exists only in
    development. In the deployment the React app is a production build bundled into the API's wwwroot folder.
  - The deployment has no separate web server or reverse proxy (user, 26/11/2026): the ASP.NET Core process
    (Kestrel) takes the HTTPS requests itself, serves the bundled front end on / and the API on /api/*.
  - ":5299" is the development port; the label now names the process (Kestrel, HTTPS).
  - The arrow from the client stopped at the block's border ("/"); it now ends at the API process (HTTPS), and the
    old dev-proxy arrow now shows the API serving the bundled front end.
Note: code f05a172 does not serve static files yet (no UseStaticFiles / fallback to index.html in Program.cs,
no step that copies the Vite build into wwwroot) - a gap for the team.

Every page of the output loses the source prefixes that the original file has on some requirement ids.

Usage: python3 fix_system_archi.py -> SAWP_figures_fixed.drawio (whole file) + fig_1_1_1_system_architecture.png
"""
import html
import re
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = sorted(HERE.glob("original_*.drawio"))[-1]
OUT = HERE / "SAWP_figures_fixed.drawio"
PNG = HERE / "fig_1_1_1_system_architecture.png"
PAGE = "4UAjpdcfmL5Fd3A_sHkr"
P = "YBHAyoNRnKxVqR6vjCf2-"
BOX = ("rounded=1;arcSize=11;whiteSpace=wrap;html=1;fillColor=#f8cecc;strokeColor=#b85450;strokeWidth=1.3;"
       "verticalAlign=bottom;spacingBottom=6;")
TILE = "rounded=1;arcSize=24;whiteSpace=wrap;html=1;fillColor=#2f3e46;strokeColor=#222222;strokeWidth=1.0;"
LABEL = "text;html=1;align=center;verticalAlign=middle;whiteSpace=nowrap;fontSize=10;fontColor=#000;"
EDGE = "edgeStyle=none;rounded=0;html=1;endArrow=block;endFill=1;strokeColor=#000000;"


def v(title, sub):
    return (f'<font style="font-size:11px;color:#000"><b>{title}</b></font><br>'
            f'<font style="font-size:10px;color:#000">{sub}</font>')


def cell(cid, value, style, geo, vertex=True):
    x, y, w, h = geo
    kind = 'vertex="1"' if vertex else 'edge="1"'
    return (f'<mxCell id="{cid}" parent="1" style="{style}" value="{html.escape(value, quote=True)}" {kind}>'
            f'<mxGeometry height="{h}" width="{w}" x="{x}" y="{y}" as="geometry" /></mxCell>')


def edge(cid, pts, src=None, dst=None, extra=""):
    (sx, sy), *mid, (tx, ty) = pts
    arr = ("<Array as=\"points\">" + "".join(f'<mxPoint x="{x}" y="{y}" />' for x, y in mid) + "</Array>") if mid else ""
    ends = (f' source="{src}"' if src else "") + (f' target="{dst}"' if dst else "")
    return (f'<mxCell id="{cid}" edge="1" parent="1"{ends} style="{EDGE}{extra}"><mxGeometry relative="1" '
            f'as="geometry">{arr}<mxPoint x="{sx}" y="{sy}" as="sourcePoint" /><mxPoint x="{tx}" y="{ty}" '
            f'as="targetPoint" /></mxGeometry></mxCell>')


# replaced cells (same ids)
REPLACE = {
    # React dev server -> production build bundled into the API's wwwroot
    P + "108": cell(P + "108", v("sawp-frontend", "React build in wwwroot"), BOX.replace("arcSize=11", "arcSize=12"),
                    (971, 390, 130, 120)),
    # API process: takes HTTPS directly, no public dev port
    P + "111": cell(P + "111", v("SAWP.Backend API", "ASP.NET Core 8, Kestrel"), BOX, (1131, 520, 130, 130)),
    # client -> API process over HTTPS (the arrow used to stop at the block's border)
    P + "130": edge(P + "130", [(661, 585), (1131, 585)], P + "93", P + "111",
                    "exitX=1;exitY=0.6458;exitDx=0;exitDy=0;entryX=0;entryY=0.5;entryDx=0;entryDy=0;"),
    P + "131": cell(P + "131", "HTTPS", LABEL.replace("fontSize=10", "fontSize=11"), (696, 566, 60, 16)),
    # the Vite dev proxy arrow becomes: the API process serves the bundled front end
    P + "138": edge(P + "138", [(1196, 520), (1196, 450), (1101, 450)], P + "111", P + "108",
                    "exitX=0.5;exitY=0;exitDx=0;exitDy=0;entryX=1;entryY=0.5;entryDx=0;entryDy=0;"),
    P + "139": cell(P + "139", "serves / (static files)", LABEL.replace("align=center", "align=left"),
                    (1112, 431, 130, 16)),
}
NEW = []


def main():
    doc = SRC.read_text(encoding="utf-8")
    m = re.search(rf'<diagram id="{PAGE}".*?</diagram>', doc, re.S)
    page = m.group(0)
    for cid, new in REPLACE.items():
        cm = re.search(rf'<mxCell id="{re.escape(cid)}"[^>]*?(?:/>|>.*?</mxCell>)', page, re.S)
        if not cm:
            raise SystemExit(f"cell {cid} not found - the team changed the page; re-check before patching")
        page = page.replace(cm.group(0), new, 1)
    # new cells go right after the APPLICATION SERVER block, so they are drawn above it
    anchor = re.search(rf'<mxCell id="{P}104"[^>]*?(?:/>|>.*?</mxCell>)', page, re.S).group(0)
    page = page.replace(anchor, anchor + "".join(NEW), 1)
    doc = doc[:m.start()] + page + doc[m.end():]
    # No source prefix before a requirement id, on any page (e.g. "Page-5"): write BR-11, as the SRS does
    doc = re.sub(r"\b(?:pub|priv):(?=(?:UC|BR|MSG)-?(?:\d|xx))", "", doc)
    OUT.write_text(doc, encoding="utf-8")
    single = HERE / "_page.drawio"
    single.write_text(f'<mxfile host="fix">{page}</mxfile>', encoding="utf-8")
    subprocess.run(["drawio", "-x", "-f", "png", "-s", "2", "-b", "10", "-o", str(PNG), str(single), "--no-sandbox"],
                   check=True, capture_output=True)
    single.unlink()
    print(f"patched page 'system archi' -> {OUT.name}, {PNG.name}")


if __name__ == "__main__":
    main()
