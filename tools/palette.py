#!/usr/bin/env python3
"""Colour palettes for Metro UI Reborn's Dark and Light skins.

Every colour the skin uses lives here; tools/render_assets.sh, gen_layouts.py
and the generated skindef.txt all read from it.

    python3 tools/palette.py                 check text contrast for every palette
    python3 tools/palette.py dark --shell    print KEY=R,G,B lines for bash `eval`
"""
from __future__ import annotations

import sys

PALETTES: dict[str, dict[str, str]] = {
    # Metro UI (Dark) 1.6 by BkunS, with Metro UI Reborn's tweaks
    "dark": {
        "theme": "black",                  # match-system-theme
        # surfaces
        "background": "23,23,23",          # backgroundcol (canvas, browse pages)
        "art_bg": "15,15,15",              # behind album art + landscape track info
        "panel_bg": "25,25,25",            # control panel
        # buttons and sliders share one set of greys
        "icon_rest": "204,204,204",        # buttons at rest, volume knob + level
        "icon_hot": "255,255,255",         # pressed buttons
        "track": "153,153,153",            # unfilled seek + volume track, live line
        "progress": "237,237,237",         # filled seek track
        "knob_fill": "33,33,33",           # seek knob centre
        "knob_ring": "255,255,255",        # seek knob ring
        # tiles (no-art, toggle on)
        "tile": "64,67,71",
        "tile_icon": "255,255,255",
        # browse-page icons
        "list_icon": "255,255,255",
        "highlight": "146,152,158",        # highlightcol (list selection)
        # browse-page fonts
        "genericfont": "165,165,165",
        "artistfont": "200,200,200",
        "titlefont": "225,225,225",
        "albumfont": "153,153,153",
        # now playing fonts
        "np_title": "235,235,235",
        "np_detail": "150,150,150",
        "np_muted": "128,128,128",
        "np_next": "192,192,192",
        "np_time": "235,235,235",
    },
    # Windows 10 light Metro: light greys, dark text and icons
    "light": {
        "theme": "white",
        "background": "243,243,243",
        "art_bg": "250,250,250",
        "panel_bg": "232,232,232",
        "icon_rest": "70,70,70",
        "icon_hot": "0,0,0",
        "track": "170,170,170",
        "progress": "40,40,40",
        "knob_fill": "232,232,232",
        "knob_ring": "40,40,40",
        "tile": "120,126,133",
        "tile_icon": "255,255,255",
        "list_icon": "40,40,40",
        "highlight": "120,126,133",
        "genericfont": "90,90,90",
        "artistfont": "70,70,70",
        "titlefont": "30,30,30",
        "albumfont": "110,110,110",
        "np_title": "20,20,20",
        "np_detail": "100,100,100",
        "np_muted": "130,130,130",
        "np_next": "60,60,60",
        "np_time": "20,20,20",
    },
}

# (foreground, background, minimum WCAG contrast). Track text sits on art_bg in
# landscape and on panel_bg in portrait; times sit on panel_bg.
CONTRAST_RULES = [
    ("np_title", "art_bg", 4.5), ("np_title", "panel_bg", 4.5),
    ("np_detail", "art_bg", 4.5), ("np_detail", "panel_bg", 4.5),
    ("np_time", "panel_bg", 4.5), ("np_next", "art_bg", 4.5), ("np_next", "panel_bg", 4.5),
    ("np_muted", "art_bg", 3.0), ("np_muted", "panel_bg", 3.0),     # "Not Playing", large text
    ("icon_rest", "panel_bg", 3.0), ("tile_icon", "tile", 3.0),    # non-text: 3:1
    ("titlefont", "background", 4.5), ("genericfont", "background", 4.5),
    ("albumfont", "background", 4.5), ("list_icon", "background", 3.0),
]


def rgb(value: str) -> tuple[int, int, int]:
    r, g, b = (int(v) for v in value.split(","))
    return r, g, b


def luminance(value: str) -> float:
    def channel(c: int) -> float:
        c = c / 255
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (channel(c) for c in rgb(value))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a: str, b: str) -> float:
    la, lb = sorted((luminance(a), luminance(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def check(name: str) -> list[str]:
    p = PALETTES[name]
    return [f"{name}: {fg} on {bg} is {contrast(p[fg], p[bg]):.1f}:1, needs {need}:1"
            for fg, bg, need in CONTRAST_RULES if contrast(p[fg], p[bg]) < need]


if __name__ == "__main__":
    if len(sys.argv) >= 3 and sys.argv[2] == "--shell":
        sys.stdout.reconfigure(newline="\n")          # bash eval: no \r on Windows
        for key, value in PALETTES[sys.argv[1]].items():
            print(f"{key.upper()}={value}")
        sys.exit(0)
    problems = [msg for name in PALETTES for msg in check(name)]
    for name in PALETTES:
        p = PALETTES[name]
        print(f"{name:5}  title {contrast(p['np_title'], p['art_bg']):4.1f}  "
              f"detail {contrast(p['np_detail'], p['art_bg']):4.1f}/{contrast(p['np_detail'], p['panel_bg']):4.1f}  "
              f"muted {contrast(p['np_muted'], p['art_bg']):4.1f}  icons {contrast(p['icon_rest'], p['panel_bg']):4.1f}")
    for msg in problems:
        print("FAIL", msg)
    sys.exit(1 if problems else 0)
