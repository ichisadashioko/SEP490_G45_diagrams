# SEP490 G45 (SAWP) – report diagrams

Sources of the diagrams in the SAWP capstone reports: Report 2 (Project Management Plan), Report 3 (SRS) and
Report 4 (SDD). Each diagram is drawn from a stored source (a Python script, a `.drawio` file or an `.svg` file),
and its PNG is built from that source. PNG files are build output and are never committed (`.gitignore`).

## Layout

| Folder | Source | Output |
| --- | --- | --- |
| `report2/diagrams/fig_*.py` | Pillow scripts (use `report4/sawpdraw`) | `report2/images/*.png` |
| `erd/diagrams/fig_*.py` | the one ERD of SAWP, shared by Report 3 (Figures 1.4.5, 1.4.6) and Report 4 (Figure 2.1), generated from `erd/data/schema.json` (below) | `erd/figures/*.drawio`, `*.svg`, `*.png` |
| `report3/diagrams/fig_*.py` | write `.drawio` via `srsdraw.py`, exported by the draw.io CLI | `report3/figures/*.drawio`, `*.png` |
| `report4/diagrams/fig_*.py` | Pillow scripts (`report4/sawpdraw`) | `report4/images/*.png` |
| `report4/diagrams/export_drawio.py` | the same scripts recorded as draw.io cells | `report4/drawio/figure_<n>/*.drawio`, `*.png` |
| `report4/live_fig_1_1_1/` | fixes of the team's live draw.io file (Figures 1.1.1, 1.1.2 and 1.2.1) | `fig_1_1_1_*.png`, `fig_1_1_2_*.png`, `fig_1_2_1_*.png` |

A `.drawio` or `.svg` file that no script writes is exported on its own by `build.py` (every page of a `.drawio`).

`tools/extract_schema.py` writes the app's database schema (`erd/data/schema.json`) from the EF Core model snapshot
of `SAWP.Backend` (see "Shared ERD"). There is one snapshot and one ERD for both reports; `build.py report3` and
`build.py report4` build `erd` first.

## Diagram rules

Every diagram here follows these rules; the scripts refer to them as "Diagram rules".

- **Formats as in the G81 sample SRS** (`SEP490_G81_Report3_SRS.docx`):
  - Use case diagrams put the actor on the left and the system boundary on the right. Inside it the use cases are
    grouped by feature group: one summary ellipse per group, joined by a dashed line to a note that lists the group's
    use cases by name. External systems are actors on the far right, linked to the note of the use cases they take
    part in.
  - The screen flow is one figure per site, with screens as rounded boxes linked from the login and dashboard screens.
  - The conceptual ERD uses Chen notation (entities, relationship diamonds, 1 / N). The logical ERD shows tables with
    typed columns (PK / FK) and crow's-foot relationships.
- **Black and white.** No greys, tints, gradients, shadows, icons or emoji. Fills and backgrounds stay unset
  (transparent), and stroke and font colours are the theme default (draw.io `default`), so a diagram follows the
  viewer's theme. Export in the light theme.
- **The only fills, as in the G81 sample:**
  - use case ellipses and use-case-list notes: `#dae8fc`;
  - workflow (activity) diagrams: action blocks `#dae8fc`, decision and merge diamonds `#f8cecc`;
  - conceptual ERD: entities `#ffff33`, relationship diamonds `#ffe6cc` with an orange border `#d79b00`;
  - logical ERD: each table's header band by feature group, with draw.io's pastel presets (the caption names the
    colour of each group).

  Any other colour is added only when it carries meaning, and is explained in a legend or the caption.
- **No commentary inside the image.** No note boxes or callouts that restate a rule; that goes in the report text or
  the caption. The use-case-list notes of a use case diagram are content and are allowed.
- **No requirement ids in shapes.** Write "Activate the school year", not "Activate the school year (UC-13)".
- **Routing:** connectors are orthogonal and never run through or along a box; leave a gap between a line and any
  box edge. To reach a lower box in another lane, leave the source, run across, then drop straight down into the
  target.
- **No text crossed by a line.** Put an edge label (e.g. a decision's "Yes" / "No") in clear space beside or just
  above its line, never on it, not even with a masking background. Keep labels short.
- **No wrapped labels.** A box or actor label must not wrap mid-phrase: widen it or set `whiteSpace=nowrap`, and use
  `<br>` only where a break is meant.

## Build locally

Needs Python 3 with Pillow (`python3 -m pip install -r requirements.txt`), the draw.io desktop app as `drawio` on
`PATH`, the Liberation fonts and `rsvg-convert` (only for stand-alone `.svg` files). No Docker.

```bash
python3 build.py              # all reports
python3 build.py report3      # one report
python3 build.py --list       # what would run
```

The PNG files are written next to their sources and copied to `dist/<report>/…`.

## Shared ERD (generated)

`erd/` holds the one ERD of SAWP. Report 3 shows it as Figures 1.4.5 (conceptual) and 1.4.6 (logical); Report 4 shows
the logical ERD as Figure 2.1 Database Design, and its table schemas cover the same tables. No report keeps its own
schema copy or ERD script.

`erd/diagrams/fig_1_4_5_1_4_6_erd.py` draws Figure 1.4.5 (conceptual, Chen) and Figure 1.4.6 (logical, tables
with typed columns and crow's feet) without any hand placement:

- **Tables** come from the app: `erd/data/schema.json`, extracted from the EF Core model snapshot. Refresh it
  after a migration, with the path of the app's `SAWP.Backend` folder:

  ```bash
  python3 tools/extract_schema.py --backend <path to SAWP.Backend> --out erd/data/schema.json
  ```

- **SRS overlay** (`erd/diagrams/erd_overlay.py`): tables left out (out of scope), planned entities that the
  app does not have yet, the feature group of each table, and the relationship names. A new table in no group stops
  the build. A foreign key to User is drawn only when it has a name there; the others are shown as `→ User` in their
  table.
- **Layout:** logical ERD: each feature group is a block (parents above children), and blocks are placed so that
  related groups are neighbours. Conceptual ERD, in the style of the G81 sample: entities on a grid optimised by simulated
  annealing, hubs in the middle, every relationship one straight (also diagonal) line with its diamond in the middle,
  few crossings and never through an entity (fixed seeds, so the result is the same on every run). Logical ERD lines
  are routed orthogonally around the tables. A run takes about 7 minutes.
- **Check:** with `--srs <SRS Markdown file>`, a run also prints how the drawn entities differ from the SRS entity
  table (1.4.6).

```bash
python3 erd/diagrams/fig_1_4_5_1_4_6_erd.py           # both figures
python3 erd/diagrams/fig_1_4_5_1_4_6_erd.py --check   # model only, no figures
```

### Conceptual ERD in the G81 style (hand-laid SVG)

`erd/diagrams/fig_1_4_5_conceptual_erd_svg.py` draws Figure 1.4.5 as an SVG like the G81 sample: yellow entities,
peach relationship diamonds, straight (also diagonal) lines, hubs in the middle. The content comes from the same
model as above; the placement is set by hand in `POS` (grid cells), with `DIAMOND_AT` to move a diamond along its
line and `ROUTES` to bend a line that has no clear straight path. A table without a position stops the build, and
every run reports a line through an entity or a diamond, or diamonds that overlap. Output: `erd/figures/fig_1_4_5_conceptual_erd_g81.svg` (PNG by `build.py`).

### Logical ERD in the G81 style (SVG)

`erd/diagrams/fig_1_4_6_logical_erd_svg.py` draws Figure 1.4.6 like the G81 sample: rounded tables with a white
body and a header band coloured by feature group (purple accounts, yellow students and guardians, blue years and
classes, green attendance, orange lunch and boarding, red requests, grey communication), rows `name: TYPE` with
`PK` / `FK` in bold, and orthogonal crow's-foot lines (`||` one, `o|` zero or one, `o<` zero or many). Content
and feature-group blocks are those of the generated logical ERD. To keep crossings and turns few, the placement is
searched (the 40 best block arrangements, tables swapped inside each row, scored by straight-line crossings and
lines that must turn), the router charges more for a crossing or a turn, and each line is then ripped up and
rerouted around all the others while that improves it; the run prints the bends / crossings (about 1 minute). For
viewability the blocks of a grid column are stacked without shared rows (less empty space), text is 12–13 px, and a
horizontal line jumps over a vertical one where they cross. Hand placement on top: `PIN` fixes the position of
named tables, `ANCHOR` fixes where a line meets a table, and `STRAIGHT` lists relationships that must be one
straight line (the run reports any that is not). Several foreign keys between the same two tables are drawn as one
line.
Output:
`erd/figures/fig_1_4_6_logical_erd_g81.svg` (PNG by `build.py`).

## Report 3 screen layout wireframes (generated)

Each use case of the SRS (section 2, "a. Screen Layouts") has a low-fidelity wireframe, `report3/figures/wf_uc_NN.png`,
drawn in black and white like the other figures: boxes for fields, buttons, tables and panels, no styling. Each one
follows the app's page (menus, titles, labels, buttons, table columns) and shows the decided SRS version where the
app does not follow it yet; a comment above the screen names that decision.

- `report3/diagrams/wireframe.py` – the building blocks (page with title bar, left menu and role bar; headings, fields,
  tables, stat cards, panels, tabs, dialogs, columns) and their layout.
- `report3/diagrams/wireframe_screens.py` – every screen as data, one `screen(N, Screen(...))` per use case.
- `report3/diagrams/fig_2_x_wireframes.py` – writes the `.drawio` files and exports them one at a time (parallel
  draw.io exports can hang). `python3 fig_2_x_wireframes.py 21 47` redraws only those use cases.

To change a screen, edit its entry in `wireframe_screens.py` and redraw it; keep the texts in Vietnamese as on the app's
screens, and the sample data made up.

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

- Reports 2 and 4: every figure built here.
- Report 3: the figures built here; the figures that have no source here keep their captions.
