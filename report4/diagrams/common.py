"""Shared settings for the Report 4 diagram scripts.

Each fig_*.py script draws one figure into ../images/ and can be run on its own:
    python3 diagrams/fig_1_1_deployment.py
or all at once with diagrams/render_all.py.
"""
import json
import sys
from pathlib import Path

SDD_DIR = Path(__file__).resolve().parents[1]
if str(SDD_DIR) not in sys.path:
    sys.path.insert(0, str(SDD_DIR))

IMAGES = SDD_DIR / 'images'
# The one schema snapshot of the app, shared with Report 3 (docs/diagrams/erd/).
SCHEMA = SDD_DIR.parent / 'erd' / 'data' / 'schema.json'


def out(name):
    IMAGES.mkdir(parents=True, exist_ok=True)
    return str(IMAGES / name)


def load_schema():
    return json.loads(SCHEMA.read_text(encoding='utf-8'))
