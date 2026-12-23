#!/usr/bin/env bash
# Render every PNG used by the skin from the Fluent SVGs in assets/fluent/ plus a
# few simple shapes (seek/volume bars, knobs, no-art tile) drawn here.
#
#   tools/render_assets.sh [palette] [out dir]     defaults: dark src/dark
#
# Colours come from tools/palette.py. State rules follow Metro UI (Dark) 1.6:
#   resting icon  = ICON_REST, pressed (hot) = ICON_HOT and slightly smaller,
#   toggle on     = TILE_ICON on a TILE square. The volume slider uses the same
#   greys as the buttons (knob + level ICON_REST, track TRACK like the seek bar).
#
# Requires ImageMagick 7 (`magick`).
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

SVG=assets/fluent
PALETTE=${1:-dark}
OUT=${2:-src/$PALETTE}
TMP=build/render-tmp          # build/ is git-ignored
mkdir -p "$TMP"
trap 'rm -rf "$TMP"' EXIT

eval "$("$PY" tools/palette.py "$PALETTE" --shell)"
REST=$ICON_REST
HOT=$ICON_HOT
LIST=$LIST_ICON

# icon <fluent-snake-name> <out.png> <canvas px> <glyph px> <R,G,B> [tile R,G,B]
icon() {
  local name=$1 out=$2 canvas=$3 glyph=$4 rgb=$5 tile=${6:-}
  local src="$SVG/ic_fluent_${name}_24_regular.svg"
  [[ -f $src ]] || { echo "missing $src (run tools/fetch_icons.sh)" >&2; exit 1; }
  local hex; hex=$(printf '#%02X%02X%02X' ${rgb//,/ })
  sed "s/#212121/$hex/g" "$src" > "$TMP/icon.svg"
  # 24 SVG units -> glyph px
  local density=$(( 72 * glyph / 24 + 1 ))
  local bg="none"; [[ -n $tile ]] && bg="rgb($tile)"
  magick -background none -density "$density" "$TMP/icon.svg" -resize "${glyph}x${glyph}" \
    -gravity center -background "$bg" -extent "${canvas}x${canvas}" \
    $PNG_OUT "PNG32:$OUT/$out"
}

# Glyph sizes are tuned so Fluent's padded 24px grid matches the visual size of
# Metro's original artwork (compare with tools/preview.py against the old skin).
# button set: <fluent> <base> [rest px] [hot px] -> base.png + base-hot.png
button() {
  icon "$1" "$2.png"     500 "${3:-340}" "$REST"
  icon "$1" "$2-hot.png" 500 "${4:-280}" "$HOT"
}

# toggle set: <fluent> <base> -> base-off.png, base-hot.png, base-on.png
toggle() {
  icon "$1" "$2-off.png" 400 340 "$REST"
  icon "$1" "$2-hot.png" 400 280 "$HOT"
  icon "$1" "$2-on.png"  400 320 "$TILE_ICON" "$TILE"
}

# Every PNG must be 8-bit RGBA (colour type 6) with no ancillary chunks, like
# the skins known to load on Android. ImageMagick otherwise picks 16-bit,
# greyscale or 4-bit formats per image, which the app fails to load.
PNG_OUT="-strip"

mkdir -p "$OUT"
rm -f "$OUT"/*.png

# --- now playing transport -------------------------------------------------
button play             play
button pause            pause
button previous         skipback
button next             skipnext
button more_horizontal  menu   420 360   # small 200-unit buttons need a bigger glyph
toggle arrow_shuffle    shuffle
toggle arrow_repeat_all repeat
button speaker_2        volume 440 380
button speaker_mute     mute   440 380

# --- list / browse icons (skindef) ----------------------------------------
L() { icon "$1" "$2" 250 175 "$LIST"; }
L add                icon-add.png
L subtract           icon-remove.png
L options            icon-sliders.png
L speaker_2          icon-speaker.png
L text_bullet_list   icon-list.png
L more_horizontal    icon-menu.png
L folder             folder.png
L album              folder-album.png
L grid               folder-all.png
L person             folder-artist.png
L data_bar_vertical  folder-bits.png
L people_audience    folder-chorus.png
L collections        folder-compilation.png
L calligraphy_pen    folder-composer.png
L tag                folder-genre.png
L guitar             folder-instrument.png
L people_community   folder-orchestra.png
L hourglass          folder-period.png
L text_bullet_list   folder-playlist.png
L star               folder-rating.png
L shapes             folder-style.png
L text_t             folder-title.png
L document           folder-type.png
L calendar           folder-year.png
L server             folder-upnp.png
L arrow_shuffle      folder-shuffle.png

# --- default album art: glyph on a tile ------------------------------------
icon music_note_2 noart.png 1400 700 "$TILE_ICON" "$TILE"

# --- seek bar (Metro: 20px line, grey track, light progress, ring knob) -----
magick -size 2000x250 xc:none -fill "rgb($TRACK)"    -draw "rectangle 0,115 1999,134" $PNG_OUT "PNG32:$OUT/seek-track.png"
magick -size 2000x250 xc:none -fill "rgb($PROGRESS)" -draw "rectangle 0,115 1999,134" $PNG_OUT "PNG32:$OUT/seek-progress.png"
magick -size 136x250 xc:none -fill "rgb($KNOB_FILL)" -stroke "rgb($KNOB_RING)" -strokewidth 12 \
  -draw "circle 68,125 130,125" $PNG_OUT "PNG32:$OUT/seek-knob.png"

# --- volume slider: same greys as the buttons and the seek track ------------
# (15 px end padding of 600, was 40: keeps the bar close to the mute button)
magick -size 600x250 xc:none -fill "rgb($TRACK)"     -draw "rectangle 15,115 584,134" $PNG_OUT "PNG32:$OUT/volume-track.png"
magick -size 600x250 xc:none -fill "rgb($ICON_REST)" -draw "rectangle 15,115 584,134" $PNG_OUT "PNG32:$OUT/volume-level.png"
magick -size 136x250 xc:none -fill "rgb($ICON_REST)" -draw "rectangle 34,30 101,219"  $PNG_OUT "PNG32:$OUT/volume-knob.png"

echo "rendered $(ls "$OUT"/*.png | wc -l | tr -d ' ') images into $OUT/"
