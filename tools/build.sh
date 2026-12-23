#!/usr/bin/env bash
# Build dist/Metro UI Reborn.fbskin from src/.
#
#   tools/build.sh            regenerate layouts, lint, pack
#   tools/build.sh --render   also re-render PNGs from assets/fluent (needs ImageMagick)
#
# A format 2 .fbskin is a zip with STORED (uncompressed) entries and no folders.
set -euo pipefail
cd "$(dirname "$0")/.."

NAME="Metro UI Reborn"
OUT="dist/$NAME.fbskin"

[[ ${1:-} == --render ]] && tools/render_assets.sh
python3 tools/gen_layouts.py
python3 tools/lint.py src

mkdir -p dist build/pack
rm -rf build/pack/* "$OUT"
cp src/* build/pack/
cp LICENSE build/pack/LICENSE.txt
cp THIRD-PARTY-NOTICES.md build/pack/THIRD-PARTY-NOTICES.txt

# -0 store only, -X no extra attributes, -D no directory entries
(cd build/pack && zip -q -0 -X -D "../../$OUT" ./*)

echo "built $OUT ($(du -h "$OUT" | cut -f1 | tr -d ' '), $(unzip -Z1 "$OUT" | wc -l | tr -d ' ') files)"
