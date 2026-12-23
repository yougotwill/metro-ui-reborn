#!/usr/bin/env bash
# Build both skins from src/<palette>/:
#   dist/Metro UI Reborn (Dark).fbskin
#   dist/Metro UI Reborn (Light).fbskin
#
#   tools/build.sh             regenerate layouts + skindef, lint, pack
#   tools/build.sh --render    also re-render all PNGs first (needs ImageMagick)
#
# Palettes live in tools/palette.py.
set -euo pipefail
cd "$(dirname "$0")/.."

PALETTES=(dark light)
STAGE=build/pack

python3 tools/palette.py > /dev/null || { python3 tools/palette.py; exit 1; }   # contrast check

for p in "${PALETTES[@]}"; do
  name="Metro UI Reborn ($(tr '[:lower:]' '[:upper:]' <<< "${p:0:1}")${p:1})"
  [[ ${1:-} == --render ]] && tools/render_assets.sh "$p" "src/$p" > /dev/null
  python3 tools/gen_layouts.py --palette "$p" --name "$name" > /dev/null
  python3 tools/lint.py "src/$p" | tail -1

  rm -rf "$STAGE" && mkdir -p "$STAGE"
  cp "src/$p"/*.png "src/$p"/*.txt "$STAGE/"
  out="dist/$name.fbskin"
  python3 tools/pack.py "$STAGE" "$out" > /dev/null
  echo "built $out ($(du -h "$out" | cut -f1 | tr -d ' '), $(unzip -Z1 "$out" | wc -l | tr -d ' ') files)"
done
