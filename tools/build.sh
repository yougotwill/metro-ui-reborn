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

# Guessed skindef keys for the placeholder art shown on live streams without
# artwork (the app shows the built-in Black skin's record; no documented key).
STREAM_ART_KEYS=(
  defaultart-radio defaultart-stream defaultart-internetradio defaultart-live
  defaultart-remote defaultart-net defaultart-web defaultart-station
  defaultartradio radioart streamart noart-radio
  iconradio iconstream iconfolder-radio iconfolder-stream
)

case "${1:-}" in
  --render)
    tools/render_assets.sh ;;
  --tests)
    # Device-test variants, each with its own name in the skin list (a skin that
    # fails to load silently falls back to the Black skin).
    # L = full skin plus every key in STREAM_ART_KEYS, each pointing at a tile
    #     labelled with its own key name: play a stream without artwork and
    #     read which key (if any) the app uses.
    rm -rf dist/test
    python3 tools/gen_layouts.py > /dev/null
    stage "Metro Reborn TEST L (stream art keys)"
    font=$(python3 -c "import sys; sys.path.insert(0,'tools'); import preview; print(preview.FONTS[False])")
    printf '\n' >> "$STAGE/skindef.txt"
    for key in "${STREAM_ART_KEYS[@]}"; do
      magick -size 1000x1000 xc:"rgb(64,67,71)" -fill white -font "$font" -pointsize 70 \
        -gravity center -annotate +0-60 "skindef key:" -pointsize 90 -annotate +0+60 "$key" \
        -strip "PNG32:$STAGE/test-$key.png"
      echo "$key: test-$key.png" >> "$STAGE/skindef.txt"
    done
    finish "dist/test/Metro Reborn TEST L.fbskin"
    exit 0 ;;
esac

python3 tools/gen_layouts.py
stage "$NAME"
finish "dist/$NAME.fbskin"
