"""Where a figure comes from: the editable file of a built PNG, and its address on GitHub.

The report builds (Reports 2, 3, 4) link each figure caption to the figure's file here, so the link always shows
the current version on main and never goes out of date. The link goes to the figure's .drawio file, which is the
easiest to open and fix (user, 28/11/2026); a figure without one (Report 2, drawn with Pillow only) links to its
script.

    from sources import source_url
    source_url("report3/figures/fig_1_2_3_1_attendance_workflow.png")
    # -> https://github.com/ichisadashioko/SEP490_G45_diagrams/blob/main/report3/figures/fig_1_2_3_1_attendance_workflow.drawio

A PNG's .drawio is the one with the same name next to it or anywhere in its report (Report 4: drawio/figure_<n>/);
otherwise the only writable .drawio in the PNG's folder (report4/live_fig_1_1_1: the fixed file of several pages).

A PNG's script is a script in the PNG's own folder that names it; otherwise the script in <report>/diagrams/ with
the same name; otherwise the script that names the PNG (one script can draw several figures, e.g. the use case
diagrams); otherwise the script whose figure number is the
longest prefix of the PNG's. None when the PNG is not built here (e.g. a team figure kept as an image).
"""
import os
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_URL = "https://github.com/ichisadashioko/SEP490_G45_diagrams/blob/main/"


def _number(stem):
    m = re.match(r"fig((?:_\d+)+)(?:_|$)", stem)
    return m.group(1) if m else ""


def source_path(png):
    png = Path(png)
    png = (png if png.is_absolute() else ROOT / png).resolve()
    try:
        report = png.relative_to(ROOT).parts[0]
    except ValueError:
        return None
    scripts = sorted((ROOT / report / "diagrams").glob("fig_*.py"))
    for s in sorted(png.parent.glob("*.py")):  # a script next to the PNG that writes it (e.g. report4/live_fig_1_1_1)
        if png.name in s.read_text(encoding="utf-8"):
            return s
    for s in scripts:
        if s.stem == png.stem:
            return s
    for s in scripts:
        if png.stem in s.read_text(encoding="utf-8"):
            return s
    num = _number(png.stem)
    fits = [s for s in scripts if _number(s.stem) and (num == _number(s.stem) or num.startswith(_number(s.stem) + "_"))]
    return max(fits, key=lambda s: len(_number(s.stem)), default=None)


def drawio_path(png):
    png = Path(png)
    png = (png if png.is_absolute() else ROOT / png).resolve()
    try:
        report = ROOT / png.relative_to(ROOT).parts[0]
    except ValueError:
        return None
    same = png.with_suffix(".drawio")
    if same.exists():
        return same
    found = sorted(report.rglob(f"{png.stem}.drawio"))
    if found:
        return found[0]
    local = [d for d in sorted(png.parent.glob("*.drawio")) if os.access(d, os.W_OK) and not d.name.startswith("_")]
    return local[0] if len(local) == 1 else None


def source_url(png):
    src = drawio_path(png) or source_path(png)
    return REPO_URL + src.relative_to(ROOT).as_posix() if src else None


if __name__ == "__main__":
    for p in sorted(ROOT.glob("report*/**/*.png")):
        if "dist" not in p.parts:
            print(p.relative_to(ROOT), "->", source_url(p))
