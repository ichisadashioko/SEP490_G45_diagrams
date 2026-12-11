#!/usr/bin/env python3
"""Build every diagram of Reports 2, 3 and 4 into PNG files, then collect them in dist/.

The ERD is shared: erd/ holds the one schema snapshot and the conceptual and logical ERD scripts, used by Report 3
(Figures 1.4.5, 1.4.6) and Report 4 (Figure 2.1). Building report3 or report4 builds erd first.

Each diagram is built the way its source needs:

- Python script: run it. Report 2 and Report 4 scripts draw with Pillow (report4/sawpdraw); Report 3 scripts write
  a .drawio file and export it with the draw.io CLI (report3/diagrams/srsdraw.py); Report 4's export_drawio.py
  writes report4/drawio/figure_<n>/ (.drawio + PNG); the Report 4 live-figure fixes write their pages.
- .drawio without a generator: every page is exported with the draw.io CLI (<stem>.png for a one-page file,
  <stem>__<page name>.png otherwise).
- .svg: converted with rsvg-convert.

Afterwards every writable .drawio of the report is beautified (format_drawio.py), so the stored files stay
readable and diffable.

The PNG files are build output: they are not committed (.gitignore); GitHub Actions ("Build PNG", run by hand)
uploads dist/ as an artifact.

Usage:
    python3 build.py                  # everything
    python3 build.py report3          # one report (report2, report3, report4) and the erd it uses
    python3 build.py erd              # the shared ERD only
    python3 build.py --list           # show what would run

Needs: Python 3 with Pillow (requirements.txt), the draw.io desktop app as `drawio` on PATH, rsvg-convert (only
for .svg sources), and the Liberation fonts for the Pillow diagrams.
"""
import argparse
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import format_drawio

ROOT = Path(__file__).resolve().parent
DIST = ROOT / "dist"

# Generators per report, in the order they must run. Globs are relative to ROOT.
GENERATORS = {
    "erd": ["erd/diagrams/fig_*.py"],                    # shared by Report 3 and Report 4
    "report2": ["report2/diagrams/fig_*.py"],
    "report3": ["report3/diagrams/fig_*.py"],
    "report4": [
        "report4/diagrams/render_all.py",               # Pillow PNGs -> report4/images (used by the Word build)
        "report4/diagrams/export_drawio.py",            # editable .drawio + PNG -> report4/drawio/figure_<n>/
        "report4/live_fig_1_1_1/fix_system_archi.py",   # team's live Figure 1.1.1, fixed
        "report4/live_fig_1_1_1/fix_fe_package.py",     # team's live Figure 1.2.1, redrawn (after the one above)
        "report4/live_fig_1_1_1/fix_software_archi.py", # team's live Figure 1.1.2, texts updated (after the two above)
    ],
}
# Builds that a report needs first: the shared ERD.
NEEDS = {"report3": ["erd"], "report4": ["erd"]}
# .drawio files that a generator writes, or that are inputs kept as a record: never exported on their own.
NO_EXPORT = [
    "erd/figures/*.drawio",              # written and exported by erd/diagrams
    "report3/figures/*.drawio",          # written and exported by report3/diagrams
    "report4/drawio/**/*.drawio",        # written and exported by export_drawio.py
    "report4/live_fig_1_1_1/*.drawio",   # original download (record) and the fixed file (pages exported by the fixes)
]


def run(script):
    t0 = time.time()
    r = subprocess.run([sys.executable, str(script)], cwd=str(script.parent), capture_output=True, text=True)
    status = "ok" if r.returncode == 0 else "FAILED"
    print(f"  {status:6} {script.relative_to(ROOT)} ({time.time() - t0:.1f}s)", flush=True)
    if r.returncode:
        print(r.stdout[-2000:], r.stderr[-4000:], sep="\n")
    return r.returncode == 0


def pages(drawio):
    return re.findall(r'<diagram\b[^>]*\bname="([^"]*)"', drawio.read_text(encoding="utf-8")) or [""]


def export_drawio(src):
    names = pages(src)
    ok = True
    for i, name in enumerate(names):
        out = src.with_suffix(".png") if len(names) == 1 else \
            src.with_name(f"{src.stem}__{re.sub(r'[^A-Za-z0-9._-]+', '_', name).strip('_') or i + 1}.png")
        with tempfile.TemporaryDirectory() as tmp:
            tmp_png = Path(tmp) / out.name
            r = subprocess.run(["drawio", "-x", "-f", "png", "-s", "2", "-b", "10", "-p", str(i + 1), "-o", str(tmp_png),
                                str(src), "--no-sandbox"], capture_output=True, text=True)
            if r.returncode or not tmp_png.exists():
                print(f"  FAILED {src.relative_to(ROOT)} page {i} {name!r}\n{r.stderr[-2000:]}")
                ok = False
                continue
            shutil.move(str(tmp_png), out)
        print(f"  ok     {out.relative_to(ROOT)}")
    return ok


def export_svg(src):
    r = subprocess.run(["rsvg-convert", "-z", "2", "-o", str(src.with_suffix(".png")), str(src)],
                       capture_output=True, text=True)
    print(f"  {'ok' if r.returncode == 0 else 'FAILED':6} {src.relative_to(ROOT)}")
    if r.returncode:
        print(r.stderr[-2000:])
    return r.returncode == 0


def standalone(report, suffix):
    skip = {p for g in NO_EXPORT for p in ROOT.glob(g)}
    return sorted(p for p in (ROOT / report).rglob(f"*{suffix}") if p not in skip and not p.name.startswith("_"))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("reports", nargs="*", metavar="REPORT", help="erd, report2, report3 or report4 (default: all)")
    ap.add_argument("--list", action="store_true", help="list the steps without running them")
    args = ap.parse_args()
    bad = [r for r in args.reports if r not in GENERATORS]
    if bad:
        ap.error(f"unknown report(s): {', '.join(bad)}; choose from {', '.join(GENERATORS)}")
    requested = args.reports or list(GENERATORS)
    reports = []
    for rep in requested:
        for needed in NEEDS.get(rep, []):
            if needed not in reports:
                reports.append(needed)
        if rep not in reports:
            reports.append(rep)
    ok = True
    for rep in reports:
        print(f"== {rep}", flush=True)
        scripts = [p for g in GENERATORS[rep] for p in sorted(ROOT.glob(g))]
        drawios, svgs = standalone(rep, ".drawio"), standalone(rep, ".svg")
        if args.list:
            for p in scripts + drawios + svgs:
                print("  ", p.relative_to(ROOT))
            continue
        for s in scripts:
            ok &= run(s)
        for d in drawios:
            ok &= export_drawio(d)
        for s in svgs:
            ok &= export_svg(s)
        # the generators write one-line XML: keep the stored .drawio files readable and diffable
        ok &= format_drawio.main([str(ROOT / rep), "--quiet"]) == 0
    if args.list:
        return
    # dist/<report>/...: every PNG of the built reports, same relative paths
    for rep in reports:
        shutil.rmtree(DIST / rep, ignore_errors=True)
        for png in sorted((ROOT / rep).rglob("*.png")):
            dst = DIST / png.relative_to(ROOT)
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(png, dst)
    n = sum(1 for _ in DIST.rglob("*.png")) if DIST.exists() else 0
    print(f"{n} PNG files in {DIST.relative_to(ROOT)}/" + ("" if ok else " (some steps FAILED)"))
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
