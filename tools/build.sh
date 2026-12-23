#!/usr/bin/env bash
# Build both skins from src/<palette>/:
#   dist/Metro UI Reborn (Dark).fbskin
#   dist/Metro UI Reborn (Light).fbskin
#
#   tools/build.sh             regenerate layouts + skindef, lint, pack, refresh screenshots
#   tools/build.sh --render    also re-render all PNGs first (needs ImageMagick)
#
# Palettes live in tools/palette.py.
set -euo pipefail
cd "$(dirname "$0")/.."

# Python 3.9+: "python3" on macOS/Linux, usually "python" on Windows (where
# "python3" can be a Microsoft Store placeholder), or set $PYTHON.
PY=${PYTHON:-}
if [[ -z $PY ]]; then
  for c in python3 python; do
    if "$c" -c 'import sys; sys.exit(sys.version_info < (3, 9))' 2>/dev/null; then PY=$c; break; fi
  done
fi
[[ -n $PY ]] || { echo "Python 3.9+ not found (install it or set PYTHON=...)" >&2; exit 1; }

PALETTES=(dark light)
STAGE=build/pack

"$PY" tools/palette.py > /dev/null || { "$PY" tools/palette.py; exit 1; }   # contrast check

for p in "${PALETTES[@]}"; do
  name="Metro UI Reborn ($(tr '[:lower:]' '[:upper:]' <<< "${p:0:1}")${p:1})"
  [[ ${1:-} == --render ]] && tools/render_assets.sh "$p" "src/$p" > /dev/null
  "$PY" tools/gen_layouts.py --palette "$p" --name "$name" > /dev/null
  "$PY" tools/lint.py "src/$p" | tail -1

  rm -rf "$STAGE" && mkdir -p "$STAGE"
  cp "src/$p"/*.png "src/$p"/*.txt "$STAGE/"
  out="dist/$name.fbskin"
  "$PY" tools/pack.py "$STAGE" "$out" > /dev/null
  "$PY" -c 'import os, sys, zipfile; f = sys.argv[1]
print(f"built {f} ({os.path.getsize(f) // 1024}K, {len(zipfile.ZipFile(f).namelist())} files)")' "$out"
done

# README screenshots follow every UI change (needs ImageMagick; skipped without it)
if command -v magick > /dev/null; then
  tools/screenshots.sh
else
  echo "screenshots: skipped (ImageMagick 7 'magick' not found)"
fi
