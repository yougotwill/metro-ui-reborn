#!/usr/bin/env python3
"""Pack a folder into a foobar2000 mobile .fbskin (format 2).

Writes a flat zip with STORED entries and zip version 2.0 headers, matching
skins known to load on Android (e.g. Reformation). Files are added in sorted
order with skindef.txt first.

    python3 tools/pack.py <folder> <out.fbskin>
"""
import sys
import zipfile
from pathlib import Path


def pack(folder: Path, out: Path):
    files = sorted((p for p in folder.iterdir() if p.is_file() and not p.name.startswith(".")),
                   key=lambda p: (p.name != "skindef.txt", p.name.lower()))
    out.parent.mkdir(parents=True, exist_ok=True)
    out.unlink(missing_ok=True)
    with zipfile.ZipFile(out, "w", compression=zipfile.ZIP_STORED) as z:
        for p in files:
            info = zipfile.ZipInfo(p.name, date_time=(2026, 1, 1, 0, 0, 0))
            info.create_system = 3                 # Unix
            info.external_attr = 0o644 << 16
            info.compress_type = zipfile.ZIP_STORED
            z.writestr(info, p.read_bytes())
    return len(files)


if __name__ == "__main__":
    n = pack(Path(sys.argv[1]), Path(sys.argv[2]))
    print(f"packed {n} files into {sys.argv[2]}")
