#!/usr/bin/env bash
# Build dist/Metro UI Reborn.fbskin from src/.
#
#   tools/build.sh                 regenerate layouts, lint, pack
#   tools/build.sh --render        re-render PNGs from assets/fluent first (needs ImageMagick)
#   tools/build.sh --tests         build device-test variants into dist/test/ (see below)
set -euo pipefail
cd "$(dirname "$0")/.."

NAME="Metro UI Reborn"
STAGE=build/pack

# stage <skin name> [gen_layouts args...]  -> full skin in $STAGE
stage() {
  local name=$1; shift
  rm -rf "$STAGE" && mkdir -p "$STAGE"
  cp src/*.png src/skindef.txt "$STAGE/"
  python3 tools/gen_layouts.py --out "$STAGE" "$@" > /dev/null
  set_name "$name"
}

set_name() {
  sed -i.bak "s/^name: .*/name: $1/" "$STAGE/skindef.txt" && rm "$STAGE/skindef.txt.bak"
}

# replace every layout with one rectangle + one label (isolates layout problems)
minimal_layouts() {
  local label=$1
  grep '^skin: ' "$STAGE/skindef.txt" | while read -r _ size file; do
    local w=${size%%x*} h=${size#*x}; h=${h%%-*}
    printf '[rectangle]\nbackgroundcol\n0,0,%s,%s\n\n[label]\n0,%s,%s,%s\ncentered\n%s\n' \
      "$w" "$h" $((h / 2 - 100)) "$w" 200 "$label" > "$STAGE/$file"
  done
}

# keep only the skindef keys every known-working skin has
minimal_skindef() {
  grep -E '^(skin-format|name|author|version|defaultart|backgroundcol|genericfont|artistfont|titlefont|albumfont|skin): ' \
    "$STAGE/skindef.txt" | sed 's/^author: .*/author: yougotwill/' > "$STAGE/skindef.min"
  mv "$STAGE/skindef.min" "$STAGE/skindef.txt"
}

finish() {
  local out=$1
  python3 tools/lint.py "$STAGE" | tail -1
  python3 tools/pack.py "$STAGE" "$out" > /dev/null
  echo "built $out ($(du -h "$out" | cut -f1 | tr -d ' '), $(unzip -Z1 "$out" | wc -l | tr -d ' ') files)"
}

case "${1:-}" in
  --render)
    tools/render_assets.sh ;;
  --tests)
    # Bisect why the skin falls back to the Black skin on a device. Each variant
    # has its own name in the skin list. D = full skin; E = our skindef + trivial
    # layouts; F = minimal skindef + trivial layouts.
    rm -rf dist/test
    stage "Metro Reborn TEST D (full)"
    finish "dist/test/Metro Reborn TEST D.fbskin"
    stage "Metro Reborn TEST E (simple layout)"
    minimal_layouts "Metro Reborn TEST E loaded"
    finish "dist/test/Metro Reborn TEST E.fbskin"
    stage "Metro Reborn TEST F (minimal)"
    minimal_layouts "Metro Reborn TEST F loaded"
    minimal_skindef
    finish "dist/test/Metro Reborn TEST F.fbskin"
    exit 0 ;;
esac

python3 tools/gen_layouts.py
stage "$NAME"
finish "dist/$NAME.fbskin"
