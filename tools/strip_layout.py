#!/usr/bin/env python3
"""Remove parts of generated layouts, for building device-test variants.

    python3 tools/strip_layout.py DIR --no-conditionals     drop every *if ... *end block
    python3 tools/strip_layout.py DIR --drop volume          drop all [volume] elements
    python3 tools/strip_layout.py DIR --drop-button mute     drop [button]s with that action

Edits every layout .txt in DIR (not skindef.txt) in place.
"""
import argparse
from pathlib import Path

PARAMS = {"[rectangle]": 2, "[frame]": 2, "[line]": 2, "[image]": 2, "[albumart]": 2,
          "[label]": 3, "[position]": 4, "[volume]": 4, "[button]": 6}


def strip(lines, no_conditionals, drop, drop_buttons):
    out, depth, i = [], 0, 0
    while i < len(lines):
        s = lines[i].strip()
        if s.startswith("*if"):
            depth += 1
            if not no_conditionals:
                out.append(lines[i])
            i += 1
            continue
        if s == "*end":
            depth -= 1
            if not no_conditionals:
                out.append(lines[i])
            i += 1
            continue
        if no_conditionals and depth > 0:
            i += 1
            continue
        if s in PARAMS:
            block = lines[i:i + 1 + PARAMS[s]]
            kind = s.strip("[]")
            action = block[2].strip() if s == "[button]" and len(block) > 2 else None
            if kind not in drop and action not in drop_buttons:
                out.extend(block)
            i += 1 + PARAMS[s]
            continue
        out.append(lines[i])
        i += 1
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dir", type=Path)
    ap.add_argument("--no-conditionals", action="store_true")
    ap.add_argument("--drop", action="append", default=[], help="element type, e.g. volume")
    ap.add_argument("--drop-button", action="append", default=[], help="button action, e.g. mute")
    a = ap.parse_args()
    for f in sorted(a.dir.glob("*.txt")):
        if f.name == "skindef.txt":
            continue
        lines = f.read_text(encoding="utf-8").splitlines()
        f.write_text("\n".join(strip(lines, a.no_conditionals, set(a.drop), set(a.drop_button))) + "\n",
                     encoding="utf-8")


if __name__ == "__main__":
    main()
