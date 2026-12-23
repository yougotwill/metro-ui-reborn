#!/usr/bin/env bash
# Build dist/Metro UI Reborn.fbskin from src/.
#
#   tools/build.sh                 regenerate layouts, lint, pack
#   tools/build.sh --render        re-render PNGs from assets/fluent first (needs ImageMagick)
#   tools/build.sh --tests         build device-test variants into dist/test/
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
    # Device-test variants, each with its own name in the skin list (a skin that
    # fails to load silently falls back to the Black skin).
    # H = no 'skin-format: 2' line: does the app enable tap-to-fullscreen art
    #     only for legacy (format 1) skins like the original Metro UI?
    rm -rf dist/test
    python3 tools/gen_layouts.py > /dev/null
    stage "Metro Reborn TEST H (no skin-format)"
    sed -i.bak '/^skin-format: /d' "$STAGE/skindef.txt" && rm "$STAGE/skindef.txt.bak"
    finish "dist/test/Metro Reborn TEST H.fbskin"
    exit 0 ;;
esac

python3 tools/gen_layouts.py
stage "$NAME"
finish "dist/$NAME.fbskin"
