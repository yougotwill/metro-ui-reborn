#!/usr/bin/env bash
# Regenerate the README screenshots in docs/screenshots/ from the built layouts.
# Run by tools/build.sh after every build; needs ImageMagick 7 (`magick`).
# Output is deterministic (no timestamp chunk), so git only shows a change when
# the rendered UI actually changed.
set -euo pipefail
cd "$(dirname "$0")/.."

PY=${PYTHON:-}
if [[ -z $PY ]]; then
  for c in python3 python; do
    if "$c" -c 'import sys; sys.exit(sys.version_info < (3, 9))' 2>/dev/null; then PY=$c; break; fi
  done
fi

OUT=docs/screenshots
TMP=build/screenshots
mkdir -p "$OUT" "$TMP"

# name | layout | width
SHOTS=(
  "portrait-dark|src/dark/portrait-9-19.5-2250x4875.txt|720"
  "landscape-dark|src/dark/landscape-16-9-4000x2250.txt|1280"
)
for shot in "${SHOTS[@]}"; do
  IFS='|' read -r name layout width <<< "$shot"
  "$PY" tools/preview.py "$layout" -o "$TMP/$name.png" -w "$width" > /dev/null
  magick "$TMP/$name.png" -strip -define png:exclude-chunk=tIME,date "PNG32:$OUT/$name.png"
done
rm -rf "$TMP"
echo "screenshots: ${#SHOTS[@]} images in $OUT/"
