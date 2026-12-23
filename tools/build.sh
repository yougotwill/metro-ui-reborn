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
    # Device-test variants. Each has its own name in the skin list; a skin that
    # fails to load silently falls back to the Black skin.
    # G = full skin plus the legacy [volume] slider and mute button (not in the
    # format 2 spec) to find out whether the app still supports them.
    rm -rf dist/test
    stage "Metro Reborn TEST G (volume)" --with-volume
    finish "dist/test/Metro Reborn TEST G.fbskin"
    exit 0 ;;
esac

python3 tools/gen_layouts.py
stage "$NAME"
finish "dist/$NAME.fbskin"
