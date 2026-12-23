#!/usr/bin/env bash
# Build both skins from src/<palette>/:
#   dist/Metro UI Reborn (Dark).fbskin
#   dist/Metro UI Reborn (Light).fbskin
#
#   tools/build.sh             regenerate layouts + skindef, lint, pack
#   tools/build.sh --render    also re-render all PNGs first (needs ImageMagick)
#   tools/build.sh --tests     build device-test variants into dist/test/
#
# Palettes live in tools/palette.py.
set -euo pipefail
cd "$(dirname "$0")/.."

PALETTES=(dark light)
STAGE=build/pack

python3 tools/palette.py > /dev/null || { python3 tools/palette.py; exit 1; }   # contrast check

if [[ ${1:-} == --tests ]]; then
  # Device-test variants, each with its own name in the skin list.
  # TV = Dark skin whose -tv layout shows a large "TV LAYOUT" label, to see
  #      whether foobar2000 on Android TV ever picks -tv subskins.
  rm -rf dist/test && mkdir -p dist/test
  python3 tools/gen_layouts.py --palette dark --name "Metro Reborn TEST TV" > /dev/null
  rm -rf "$STAGE" && mkdir -p "$STAGE" && cp src/dark/*.png src/dark/*.txt "$STAGE/"
  printf '\n[label]\n100,20,3800,200\ncentered\n[font-np-title]TV LAYOUT\n' \
    >> "$STAGE/landscape-16-9-tv-4000x2250.txt"
  python3 tools/lint.py "$STAGE" | tail -1
  python3 tools/pack.py "$STAGE" "dist/test/Metro Reborn TEST TV.fbskin" > /dev/null
  python3 tools/gen_layouts.py --palette dark > /dev/null          # restore src/dark
  echo "built dist/test/Metro Reborn TEST TV.fbskin"
  exit 0
fi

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
