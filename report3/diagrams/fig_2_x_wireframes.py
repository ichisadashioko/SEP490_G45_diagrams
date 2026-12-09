"""Screen layout wireframes of the SRS use cases (section 2, "a. Screen Layouts"): one figure per use case.

Writes report3/figures/wf_uc_NN.drawio for every screen in wireframe_screens.SCREENS and exports each to PNG.
Usage:
    python3 fig_2_x_wireframes.py            all screens
    python3 fig_2_x_wireframes.py 1 21 47    only these use cases
"""
from __future__ import annotations

import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from srsdraw import export_png
from wireframe_screens import SCREENS

FIG = Path(__file__).resolve().parents[1] / "figures"
PARALLEL_EXPORTS = 1         # draw.io exports at the same time (more than one can hang the draw.io CLI)


def figure_path(number: int) -> Path:
    return FIG / f"wf_uc_{number:02d}.drawio"


def main() -> None:
    if len(sys.argv) > 1:
        numbers = [int(arg) for arg in sys.argv[1:]]
    else:
        numbers = sorted(SCREENS)
    paths = []
    for number in numbers:
        paths.append(SCREENS[number].save(figure_path(number)))
    with ThreadPoolExecutor(PARALLEL_EXPORTS) as pool:
        for png in pool.map(export_png, paths):
            print(png)


if __name__ == "__main__":
    main()
