#!/usr/bin/env python3
"""Render every Report 4 figure: runs each diagrams/fig_*.py in its own process.

Usage: python3 diagrams/render_all.py [name-filter]
Needs Pillow (python3 -m pip install pillow). Output goes to images/.
"""
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main():
    flt = sys.argv[1] if len(sys.argv) > 1 else ''
    scripts = sorted(p for p in HERE.glob('fig_*.py') if flt in p.name)
    failed = []
    for p in scripts:
        t0 = time.time()
        r = subprocess.run([sys.executable, str(p)], cwd=str(HERE), capture_output=True, text=True)
        status = 'ok' if r.returncode == 0 else 'FAILED'
        print(f'{status:6} {p.name} ({time.time() - t0:.1f}s)')
        if r.returncode != 0:
            failed.append(p.name)
            print(r.stderr)
    print(f'{len(scripts) - len(failed)}/{len(scripts)} figures rendered')
    sys.exit(1 if failed else 0)


if __name__ == '__main__':
    main()
