# Report 4 – Figure 1.1.1 SAWP System Architecture (fix of the team's live figure)

The team draws Figure 1.1.1 in a shared draw.io file on Drive
(<https://app.diagrams.net/#G1PuEHMUCYAkUWnBhS-emNhAp6EwK8Dxiq>, 13 pages). The current figure is page
"system archi"; page "RP4", which the shared link opens, is an older version and is not touched.

- `original_20261126_<sha>.drawio` – the file as downloaded on 26/11/2026 (read-only, all 13 pages).
- `fix_system_archi.py` – changes only the APPLICATION SERVER block of page "system archi" (see its docstring):
  the development setup (Vite dev server :5173, "/api (Vite dev proxy)", API :5299) becomes the deployment one –
  no reverse proxy; the ASP.NET Core process (Kestrel) takes HTTPS and serves the React build from wwwroot on `/`
  and the API on `/api/*`.
- `fix_fe_package.py` – redraws page "fe package" (Report 4 §1.2.1 Front-End Package Diagram) from
  `sawp-frontend/src`: one package per folder, only `pages` expanded into its portal folders and page files,
  dependencies from the real imports (transitive reduction). Run it after `fix_system_archi.py`.
- `fix_software_archi.py` – updates texts of page "software archit" (Report 4 §1.1.2 SAWP Software Architecture);
  the format the supervisor approved stays. Run it after the two scripts above.
- `SAWP_figures_fixed.drawio` – the whole file with the fixed pages; `fig_1_1_1_system_architecture.png`,
  `fig_1_2_1_frontend_packages.png` – the two pages.

To publish: in draw.io open the Drive file, or replace it with `SAWP_figures_fixed.drawio` (File → Import / upload a
new version on Drive), then re-insert the PNG into Report 4. Download the file again first: if the team edited
page "system archi" since 26/11, `fix_system_archi.py` stops ("cell … not found") instead of overwriting their work.
