#!/usr/bin/env bash
# Build dist/Metro UI Reborn.fbskin from src/.
#
#   tools/build.sh                 regenerate layouts, lint, pack
#   tools/build.sh --render        also re-render PNGs from assets/fluent (needs ImageMagick)
#   tools/build.sh --tests         build device-test variants into dist/test/ (see below)
#
# A format 2 .fbskin is a zip with STORED (uncompressed) entries and no folders.
set -euo pipefail
cd "$(dirname "$0")/.."

NAME="Metro UI Reborn"

# pack <out.fbskin> <skin name> <notices yes|no> [gen_layouts args...]
pack() {
  local out=$1 name=$2 notices=$3; shift 3
  local stage=build/pack
  rm -rf "$stage" && mkdir -p "$stage" "$(dirname "$out")"
  cp src/*.png src/skindef.txt "$stage/"
  python3 tools/gen_layouts.py --out "$stage" "$@" > /dev/null
  sed -i.bak "s/^name: .*/name: $name/" "$stage/skindef.txt" && rm "$stage/skindef.txt.bak"
  python3 tools/lint.py "$stage" | tail -1
  if [[ $notices == yes ]]; then
    cp LICENSE "$stage/LICENSE.txt"
    cp THIRD-PARTY-NOTICES.md "$stage/THIRD-PARTY-NOTICES.txt"
  fi
  rm -f "$out"
  # -0 store only, -X no extra attributes, -D no directory entries
  (cd "$stage" && zip -q -0 -X -D "$OLDPWD/$out" ./*)
  echo "built $out ($(du -h "$out" | cut -f1 | tr -d ' '), $(unzip -Z1 "$out" | wc -l | tr -d ' ') files)"
}

case "${1:-}" in
  --render)
    tools/render_assets.sh ;;
  --tests)
    # Bisect why a skin fails to load on a device: install all three, see which
    # names appear AND actually load (a failed skin falls back to the Black skin).
    rm -rf dist/test
    pack "dist/test/Metro Reborn TEST A.fbskin" "Metro Reborn TEST A (base)" no
    pack "dist/test/Metro Reborn TEST B.fbskin" "Metro Reborn TEST B (notices)" yes
    pack "dist/test/Metro Reborn TEST C.fbskin" "Metro Reborn TEST C (volume)" no --with-volume
    exit 0 ;;
esac

python3 tools/gen_layouts.py
pack "dist/$NAME.fbskin" "$NAME" no
