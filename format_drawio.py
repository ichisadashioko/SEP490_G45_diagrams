#!/usr/bin/env python3
"""Beautify draw.io files: one XML element per line, indented, so a diff shows what changed in a diagram.

- A compressed page (<diagram> holding base64 + deflate text, the draw.io default for some versions) is expanded
  into a plain <mxGraphModel> child. draw.io opens both forms the same way.
- Attribute order and values are kept; only whitespace between elements changes. Before writing, the result is
  parsed again and compared with the input (elements, attributes, text): a file whose content would change is
  left as it is and reported.
- Read-only files (e.g. a stored download kept as a record) are skipped.

Usage:
    python3 format_drawio.py                    # every .drawio under this folder (dist/ excluded)
    python3 format_drawio.py report3 a.drawio   # given folders and files
    python3 format_drawio.py --check            # list the files that are not formatted; exit 1 if any
"""
import argparse
import base64
import os
import sys
import urllib.parse
import xml.etree.ElementTree as ET
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent
INDENT = "  "


def parse(text):
    parser = ET.XMLParser(target=ET.TreeBuilder(insert_comments=True))
    return ET.fromstring(text, parser=parser)


def expand(diagram):
    """Replace a compressed page's text with the <mxGraphModel> it encodes."""
    data = (diagram.text or "").strip()
    if not data or len(diagram):
        return False
    xml = urllib.parse.unquote(zlib.decompress(base64.b64decode(data), -15).decode("utf-8"))
    diagram.text = None
    diagram.append(parse(xml))
    return True


def content(el):
    """What the file means: tags, attributes and non-blank text, in order (layout whitespace ignored)."""
    text = (el.text or "").strip()
    tail = (el.tail or "").strip()
    return (el.tag if isinstance(el.tag, str) else "comment", tuple(el.attrib.items()), text, tail,
            tuple(content(c) for c in el))


def format_text(text):
    root = parse(text)
    pages = root.iter("diagram") if root.tag == "mxfile" else []
    expanded = [expand(d) for d in pages]
    before = content(parse(text)) if not any(expanded) else None
    ET.indent(root, space=INDENT)
    head = '<?xml version="1.0" encoding="UTF-8"?>\n' if text.lstrip().startswith("<?xml") else ""
    out = head + ET.tostring(root, encoding="unicode") + "\n"
    if before is not None and content(parse(out)) != before:
        raise ValueError("formatting would change the diagram content")
    return out


def files(args):
    paths = [Path(a) for a in args] or [ROOT]
    for p in paths:
        if p.is_dir():
            yield from sorted(f for f in p.rglob("*.drawio") if "dist" not in f.relative_to(p).parts[:1])
        elif p.suffix == ".drawio":
            yield p
        else:
            print(f"skip   {p} (not a .drawio file or folder)", file=sys.stderr)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("paths", nargs="*", help="files or folders (default: this folder)")
    ap.add_argument("--check", action="store_true", help="only report unformatted files; exit 1 if any")
    ap.add_argument("-q", "--quiet", action="store_true", help="print only changed or failed files")
    args = ap.parse_args(argv)
    changed = failed = 0
    for f in files(args.paths):
        name = os.path.relpath(f)
        text = f.read_text(encoding="utf-8")
        try:
            out = format_text(text)
        except (ET.ParseError, ValueError, zlib.error, base64.binascii.Error) as e:
            print(f"FAILED {name}: {e}")
            failed += 1
            continue
        if out == text:
            if not args.quiet:
                print(f"ok     {name}")
            continue
        if not os.access(f, os.W_OK):
            if not args.quiet:
                print(f"skip   {name} (read-only)")
        elif args.check:
            print(f"unformatted {name}")
            changed += 1
        else:
            f.write_text(out, encoding="utf-8")
            print(f"formatted {name}")
            changed += 1
    if args.check and changed:
        print(f"{changed} file(s) need python3 format_drawio.py")
    return 1 if failed or (args.check and changed) else 0


if __name__ == "__main__":
    sys.exit(main())
