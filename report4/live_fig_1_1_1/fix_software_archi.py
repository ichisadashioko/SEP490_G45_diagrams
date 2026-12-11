"""Report 4, Figure 1.1.2 SAWP Software Architecture - content update of the team's live figure.

Source: page "software archit" (id YSHtOidKEYxJk2lYumnS) of the team's draw.io file, in SAWP_figures_fixed.drawio.
The supervisor approved the figure's format in the live Report 4, so only texts change, never the layout or style:
  - Middlewares: "JWT, Errors, Data Scope" becomes "JWT, Errors, Password Gate". The API registers JwtBearer
    authentication, ExceptionHandlingMiddleware and PasswordChangeGate (Program.cs, code main 99c39aa); the data
    scope is checked in the services, and the DataScopeFilter class in the Middlewares folder is not registered.

Run after fix_system_archi.py and fix_fe_package.py (fix_system_archi.py rewrites the whole file from the original
download). A text that is no longer the expected one stops the script instead of overwriting the team's edit.

Usage: python3 fix_software_archi.py -> SAWP_figures_fixed.drawio + fig_1_1_2_software_architecture.png
"""
import re
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
FIXED_FILE = HERE / "SAWP_figures_fixed.drawio"
PNG = HERE / "fig_1_1_2_software_architecture.png"
PAGE_ID = "YSHtOidKEYxJk2lYumnS"

# (cell id, old text, new text); the texts are as stored in the file (HTML of the label, XML-escaped).
TEXT_CHANGES = [
    ("Z4Xl2Iew6sS5wZ1_9uHR-11", "JWT, Errors, Data Scope", "JWT, Errors, Password Gate"),
]


def page_of(document):
    """The <diagram> element of the page, as text."""
    page_pattern = re.compile(rf'<diagram id="{PAGE_ID}".*?</diagram>', re.S)
    match = page_pattern.search(document)
    if not match:
        raise SystemExit(f"page {PAGE_ID} (software archit) not found in {FIXED_FILE.name}")
    return match


def changed_page(page):
    for cell_id, old_text, new_text in TEXT_CHANGES:
        cell_start = page.index(f'id="{cell_id}"')
        cell_end = page.index(">", cell_start)
        cell_tag = page[cell_start:cell_end]
        if new_text in cell_tag:
            continue                                   # already changed by an earlier run
        if old_text not in cell_tag:
            raise SystemExit(f"cell {cell_id}: '{old_text}' not found; the team may have changed the figure")
        page = page[:cell_start] + cell_tag.replace(old_text, new_text) + page[cell_end:]
    return page


def main():
    document = FIXED_FILE.read_text(encoding="utf-8")
    match = page_of(document)
    page = changed_page(match.group(0))
    document = document[:match.start()] + page + document[match.end():]
    FIXED_FILE.write_text(document, encoding="utf-8")
    single_page_file = HERE / "_software_archit.drawio"
    single_page_file.write_text(f'<mxfile host="fix">{page}</mxfile>', encoding="utf-8")
    subprocess.run(["drawio", "-x", "-f", "png", "-s", "2", "-b", "10", "-o", str(PNG), str(single_page_file),
                    "--no-sandbox"], check=True, capture_output=True)
    single_page_file.unlink()
    print(f"updated page 'software archit' -> {FIXED_FILE.name}, {PNG.name}")


if __name__ == "__main__":
    main()
