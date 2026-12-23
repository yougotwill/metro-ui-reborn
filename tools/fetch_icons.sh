#!/usr/bin/env bash
# Download the Fluent UI System Icons used by Metro UI Reborn into assets/fluent/.
# Source: https://github.com/microsoft/fluentui-system-icons (MIT, (c) Microsoft Corporation)
# All icons use the 24px Regular master so stroke weights match (see NOTES.md section 8).
set -euo pipefail
cd "$(dirname "$0")/.."

REF="${FLUENT_REF:-main}"
BASE="https://raw.githubusercontent.com/microsoft/fluentui-system-icons/$REF/assets"
SIZE=24
OUT=assets/fluent

ICONS=(
  "Play" "Pause" "Previous" "Next" "More Horizontal"
  "Arrow Shuffle" "Arrow Repeat All" "Speaker 2" "Speaker Mute"
  "Add" "Subtract" "Options" "Text Bullet List" "Folder"
  "Album" "Collections" "Grid" "Person" "Data Bar Vertical"
  "People Audience" "People Community" "Calligraphy Pen" "Tag" "Shapes"
  "Document" "Guitar" "Hourglass" "Calendar" "Star" "Text T" "Server"
  "Live" "Music Note 2"
)

mkdir -p "$OUT"
curl -sSL -o "$OUT/LICENSE" "https://raw.githubusercontent.com/microsoft/fluentui-system-icons/$REF/LICENSE"
for name in "${ICONS[@]}"; do
  snake=$(echo "$name" | tr '[:upper:]' '[:lower:]' | tr ' ' '_')
  file="ic_fluent_${snake}_${SIZE}_regular.svg"
  url="$BASE/${name// /%20}/SVG/$file"
  if curl -fsSL -o "$OUT/$file" "$url"; then
    echo "ok   $file"
  else
    echo "MISSING $name ($url)" >&2; exit 1
  fi
done
