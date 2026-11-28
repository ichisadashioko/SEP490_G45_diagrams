# SEP490 G45 (SAWP) – report diagrams

Sources of the diagrams in the SAWP capstone reports: Report 2 (Project Management Plan), Report 3 (SRS) and
Report 4 (SDD). Each diagram is drawn from a stored source (a Python script, a `.drawio` file or an `.svg` file),
and its PNG is built from that source. PNG files are build output and are never committed (`.gitignore`).

## Layout

| Folder | Source | Output |
| --- | --- | --- |
| `report2/diagrams/fig_*.py` | Pillow scripts (use `report4/sawpdraw`) | `report2/images/*.png` |
| `report3/diagrams/fig_*.py` | write `.drawio` via `srsdraw.py`, exported by the draw.io CLI; the ERDs are SVG rendered by headless Chrome | `report3/figures/*.drawio`, `*.svg`, `*.png` |
| `report4/diagrams/fig_*.py` | Pillow scripts (`report4/sawpdraw`); ERD from `report4/data/schema.json` | `report4/images/*.png` |
| `report4/diagrams/export_drawio.py` | the same scripts recorded as draw.io cells | `report4/drawio/figure_<n>/*.drawio`, `*.png` |
| `report4/live_fig_1_1_1/` | fixes of the team's live draw.io file (Figures 1.1.1 and 1.2.1) | `fig_1_1_1_*.png`, `fig_1_2_1_*.png` |

A `.drawio` or `.svg` file that no script writes is exported on its own by `build.py` (every page of a `.drawio`).

Diagram rules (black and white, the G81 sample fills only, no requirement ids in shapes, orthogonal routing, no
text crossed by a line) are in the report project's `CLAUDE.md`.

## Build locally

Needs Python 3 with Pillow (`python3 -m pip install -r requirements.txt`), the draw.io desktop app as `drawio` on
`PATH`, the Liberation fonts, `rsvg-convert` (only for stand-alone `.svg` files) and Chrome or Chromium for the
Report 3 ERDs (`$CHROME`, or `chromium` / `google-chrome` on `PATH`). No Docker.

```bash
python3 build.py              # all reports
python3 build.py report3      # one report
python3 build.py --list       # what would run
```

The PNG files are written next to their sources and copied to `dist/<report>/…`.

## Formatting .drawio files

```bash
python3 format_drawio.py            # beautify every .drawio (one element per line, indented)
python3 format_drawio.py --check    # list the files that are not formatted; exit 1 if any
```

Compressed pages are expanded to plain XML; only whitespace between elements changes, which the script checks
before writing. Read-only files (stored downloads) are skipped. `build.py` formats the files its generators
write, so a diff of a `.drawio` file shows the real change. After editing a diagram in draw.io, run it again
before committing.

## Build on GitHub (by hand)

Actions → **Build PNG** → Run workflow. Inputs:

- **reports:** `report2 report3 report4`, or empty for all.
- **publish:** also commit the PNG files to the branch `png`. Every figure then has a stable address that always
  shows the latest published build, e.g.
  `https://raw.githubusercontent.com/ichisadashioko/SEP490_G45_diagrams/png/report3/figures/fig_1_2_3_1_attendance_workflow.png`.
- **drawio_version:** the draw.io desktop release to install.

The PNG files are always uploaded as the run's artifact `diagrams-png` (kept for 30 days). The workflow never runs
on push.

## Linking a figure from a report

The report builds link each figure caption to the figure's `.drawio` file here, on `main`, so the link never goes
out of date when a figure is redrawn; a figure without one (Report 2) links to its script. `sources.py` finds the
file of a PNG (`python3 sources.py` lists them all):

- Report 2 (`docs/final/report2_dev/docx/build_pmp_docx.py`) and Report 4 (`docs/final/report4_sdd/docx/ooxml.py`,
  `Document.figure`): every figure built here.
- Report 3 (`docs/final/report3_srs/src/srs_edits.py`, edits W): our figures; the team's figures, which have no
  source here, keep their captions.
