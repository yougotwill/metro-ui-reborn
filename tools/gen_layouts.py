#!/usr/bin/env python3
"""Generate the Metro UI Reborn subskin layouts (src/*.txt).

The geometry reproduces Metro UI (Dark) 1.6 by BkunS: each orientation is one
design that the original author re-measured per aspect ratio. The per-canvas
numbers live in PORTRAIT / LANDSCAPE below; the element structure lives in
portrait() / landscape().

Output is foobar2000 mobile skin format 2 (UTF-8, LF). Run from anywhere:
    python3 tools/gen_layouts.py
"""
from __future__ import annotations

from pathlib import Path

SRC = Path(__file__).resolve().parent.parent / "src"

# [volume] and the 'mute' button come from the legacy format 1 designer and are
# not in the format 2 wiki spec, but both work in format 2 skins (device-tested
# on Android, Dec 2026). On by default, as in Metro; --no-volume leaves them out.
WITH_VOLUME = True

# ── Palette (Metro UI Dark) ─────────────────────────────────────────────────
ART_BG = "15,15,15"      # behind album art
PANEL_BG = "25,25,25"    # control panel

# ── Label content (format 2: skin tags + title formatting) ──────────────────
# A bare %field% whose tag is missing prints "?" (and $year() of a missing date
# prints "0000"), so optional fields are wrapped in $if(%x%,%x%,). %title% is
# left bare: foobar2000 falls back to the file name when there is no title tag.
def opt(field: str) -> str:
    return f"$if(%{field}%,%{field}%,)"


TITLE = "[font-np-title]%title%"
ARTIST = "[font-np-artist]" + opt("artist")
ALBUM = "[font-np-album]" + opt("album")
COMPOSER = "[font-np-composer]" + opt("composer")
NOT_PLAYING = "[font-np-muted]Not Playing"
NEXT = "Next: [font-np-next][nexttitle][font-np-muted] - [nextartist]"
ELAPSED = "[font-np-time][currentposition]"
LENGTH = "[length]"


def meta_line() -> str:
    """Landscape 'genre  year' line under the album (Metro: [genre]  [year])."""
    # The two-space separator is only emitted when both tags exist, so a missing
    # genre or date never leaves stray spaces (which would push a centred label
    # off-centre). With neither tag the label is empty and draws nothing.
    # Nested $if rather than [..] sections: the skin parser treats square
    # brackets as skin tags.
    return ("[font-np-album]$if(%genre%,%genre%$if(%date%,  ,),)"
            "$if(%date%,$year(%date%),)")


# ── Element writers ─────────────────────────────────────────────────────────
class Layout:
    def __init__(self, w: int, h: int, title: str):
        self.w, self.h = w, h
        self.lines: list[str] = [f"// Metro UI Reborn - {title} ({w}x{h})", ""]

    def _box(self, x, y, w, h):
        assert x >= 0 and y >= 0 and x + w <= self.w and y + h <= self.h, \
            f"box {x},{y},{w},{h} outside {self.w}x{self.h}"
        return f"{x},{y},{w},{h}"

    def comment(self, text):
        self.lines += [f"// ── {text} ──"]

    def raw(self, *lines):
        self.lines += list(lines)

    def rect(self, color, x, y, w, h):
        self.lines += ["[rectangle]", color, self._box(x, y, w, h), ""]

    def art(self, which, x, y, w, h):
        self.lines += ["[albumart]", self._box(x, y, w, h), which, ""]

    def label(self, x, y, w, h, align, content):
        self.lines += ["[label]", self._box(x, y, w, h), align, content, ""]

    def button(self, action, x, y, size, base, on=None):
        """Metro button images: rest, pressed, state-2 rest, state-2 pressed."""
        if on is None:                       # plain button
            imgs = [f"{base}.png", f"{base}-hot.png", f"{base}.png", f"{base}-hot.png"]
        else:                                # two-state button (play/pause, mute)
            imgs = [f"{base}.png", f"{base}-hot.png", f"{on}.png", f"{on}-hot.png"]
        self.lines += ["[button]", self._box(x, y, size, size), action, *imgs, ""]

    def toggle(self, action, x, y, size, base):
        """shuffle / repeat: off, pressed, on (slate tile), on pressed."""
        imgs = [f"{base}-off.png", f"{base}-hot.png", f"{base}-on.png", f"{base}-hot.png"]
        self.lines += ["[button]", self._box(x, y, size, size), action, *imgs, ""]

    def position(self, x, y, w, h):
        self.lines += ["[position]", self._box(x, y, w, h),
                       "seek-knob.png", "seek-track.png", "seek-progress.png", ""]

    def volume(self, x, y, w, h):
        self.lines += ["[volume]", self._box(x, y, w, h),
                       "volume-knob.png", "volume-track.png", "volume-level.png", ""]

    def write(self, name):
        SRC.mkdir(parents=True, exist_ok=True)
        (SRC / name).write_text("\n".join(self.lines).rstrip() + "\n", encoding="utf-8")


# ── Portrait ────────────────────────────────────────────────────────────────
# m = side margin, cw = content width, art = album art square, ax = art x,
# rows: y/h of each text row. Values transcribed from Metro UI (Dark) 1.6.
PORTRAIT = {
    "portrait-9-16-2250x4000.txt": dict(
        W=2250, art=2250, ax=0, m=50, cw=2150, times_y=2450,
        cl=dict(composer=(2590, 100), title=(2690, 250), artist=(2965, 125), album=(3125, 100)),
        np=dict(title=(2575, 200), artist=(2875, 150), album=(3075, 125)),
        idle_y=2725, next_y=3275, next_w=1900,
        btn_y=3575, skipback=500, play=975, skipnext=1500, menu=1975),
    "portrait-10-16-2500x4000.txt": dict(
        W=2500, art=2250, ax=125, m=125, cw=2250, times_y=2440,
        cl=dict(composer=(2575, 100), title=(2675, 250), artist=(2950, 150), album=(3125, 125)),
        np=dict(title=(2575, 200), artist=(2875, 150), album=(3075, 125)),
        idle_y=2725, next_y=3275, next_w=2000,
        btn_y=3575, skipback=600, play=1100, skipnext=1650, menu=2175),
    "portrait-2-3-2666x4000.txt": dict(
        W=2666, art=2250, ax=208, m=208, cw=2250, times_y=2450,
        cl=dict(composer=(2575, 100), title=(2675, 250), artist=(2950, 150), album=(3125, 125)),
        np=dict(title=(2575, 200), artist=(2875, 175), album=(3100, 125)),
        idle_y=2725, next_y=3300, next_w=2000,
        btn_y=3575, skipback=683, play=1183, skipnext=1733, menu=2258),
    "portrait-3-4-3000x4000.txt": dict(
        W=3000, art=2500, ax=250, m=250, cw=2500, times_y=2700,
        cl=dict(composer=(2850, 100), title=(2950, 200), artist=(3175, 125), album=(3325, 100)),
        np=dict(title=(2800, 200), artist=(3075, 150), album=(3275, 125)),
        idle_y=2725, next_y=None, next_w=None,          # 3:4 has no room for "next"
        btn_y=3550, skipback=800, play=1350, skipnext=1950, menu=2550),
}


def portrait(name, p):
    W, H, art, m, cw = p["W"], 4000, p["art"], p["m"], p["cw"]
    L = Layout(W, H, name.removesuffix(".txt"))
    by = p["btn_y"]

    L.comment("album art")
    L.rect(ART_BG, 0, 0, W, art)
    L.art("main", p["ax"], 0, art, art)

    L.comment("control panel + seek bar")
    L.rect(PANEL_BG, 0, art, W, H - art)
    L.position(m, art, cw, 250)
    L.label(m, p["times_y"], 300, 100, "left", ELAPSED)
    L.label(m + cw - 300, p["times_y"], 300, 100, "right", LENGTH)

    L.comment("track info")
    L.raw("*if playing", "*if classical", "")
    cl = p["cl"]
    L.label(m, cl["composer"][0], cw, cl["composer"][1], "left", COMPOSER)
    L.label(m, cl["title"][0], cw, cl["title"][1], "centered", TITLE)
    L.label(m, cl["artist"][0], cw, cl["artist"][1], "centered", ARTIST)
    L.label(m, cl["album"][0], cw, cl["album"][1], "centered", ALBUM)
    L.raw("*else", "")
    n = p["np"]
    L.label(m, n["title"][0], cw, n["title"][1], "centered", TITLE)
    L.label(m, n["artist"][0], cw, n["artist"][1], "centered", ARTIST)
    L.label(m, n["album"][0], cw, n["album"][1], "centered", ALBUM)
    L.raw("*end", "*else", "")
    L.label(m, p["idle_y"], cw, 200, "centered", NOT_PLAYING)
    L.raw("*end", "")

    if p["next_y"] is not None:
        L.comment("next track")
        L.raw("*if next", "")
        L.art("next", m, p["next_y"], 200, 200)
        L.label(m + 250, p["next_y"] + 50, p["next_w"], 100, "left", NEXT)
        L.raw("*end", "")

    L.comment("transport")
    L.button("skipback", p["skipback"], by, 250, "skipback")
    L.button("playnpause", p["play"], by - 25, 300, "play", on="pause")
    L.button("skipnext", p["skipnext"], by, 250, "skipnext")
    L.button("menu", p["menu"], by + 25, 200, "menu")   # centred on the skip buttons
    L.write(name)


# ── Landscape ───────────────────────────────────────────────────────────────
# top = height of the art/info area; art = (x, y, size); col/cw = info column;
# meta = whether the classical branch also shows genre/year (not on 16:9).
LANDSCAPE = {
    "landscape-16-9-4000x2250.txt": dict(
        H=2250, top=1450, art=(200, 100, 1250), col=1650, cw=2150, meta_cl=None,
        cl=dict(composer=(150, 100), title=(250, 300), artist=(600, 150), album=(775, 125)),
        np=dict(title=(150, 250), artist=(450, 175), album=(725, 125), meta=(900, 100)),
        idle_y=400, next_y=1100, next_w=1900,
        bar=(200, 3600), ctl_y=1850, vol_w=550,
        skipback=1350, play=1825, skipnext=2350),
    "landscape-16-10-4000x2500.txt": dict(
        H=2500, top=1700, art=(75, 75, 1550), col=1700, cw=2225, meta_cl=(1075, 100),
        cl=dict(composer=(125, 100), title=(225, 300), artist=(575, 150), album=(900, 125)),
        np=dict(title=(150, 250), artist=(500, 175), album=(850, 125), meta=(1075, 100)),
        idle_y=325, next_y=1350, next_w=1975,
        bar=(75, 3850), ctl_y=2125, vol_w=600,
        skipback=1300, play=1825, skipnext=2400),
    "landscape-3-2-4000x2666.txt": dict(
        H=2666, top=1800, art=(75, 75, 1650), col=1800, cw=2125, meta_cl=(1175, 100),
        cl=dict(composer=(150, 100), title=(250, 300), artist=(625, 150), album=(975, 125)),
        np=dict(title=(175, 250), artist=(550, 175), album=(950, 125), meta=(1150, 100)),
        idle_y=400, next_y=1450, next_w=1875,
        bar=(75, 3850), ctl_y=2250, vol_w=600,
        skipback=1300, play=1825, skipnext=2400),
    "landscape-4-3-4000x3000.txt": dict(
        H=3000, top=2000, art=(75, 125, 1750), col=1900, cw=2025, meta_cl=(1225, 100),
        cl=dict(composer=(250, 100), title=(350, 300), artist=(700, 150), album=(1025, 125)),
        np=dict(title=(250, 250), artist=(600, 175), album=(900, 125), meta=(1100, 100)),
        idle_y=400, next_y=1525, next_w=1775,
        bar=(75, 3850), ctl_y=2525, vol_w=600,
        skipback=1350, play=1825, skipnext=2350),
}


def landscape(name, p):
    W, H, top, col, cw = 4000, p["H"], p["top"], p["col"], p["cw"]
    L = Layout(W, H, name.removesuffix(".txt"))
    bx, bw = p["bar"]
    cy = p["ctl_y"]

    L.comment("album art + track info")
    L.rect(ART_BG, 0, 0, W, top)
    ax, ay, asz = p["art"]
    L.art("main", ax, ay, asz, asz)

    L.raw("*if playing", "*if classical", "")
    cl = p["cl"]
    L.label(col, cl["composer"][0], cw, cl["composer"][1], "left", COMPOSER)
    L.label(col, cl["title"][0], cw, cl["title"][1], "centered", TITLE)
    L.label(col, cl["artist"][0], cw, cl["artist"][1], "centered", ARTIST)
    L.label(col, cl["album"][0], cw, cl["album"][1], "centered", ALBUM)
    if p["meta_cl"]:
        L.label(col, p["meta_cl"][0], cw, p["meta_cl"][1], "centered", meta_line())
    L.raw("*else", "")
    n = p["np"]
    L.label(col, n["title"][0], cw, n["title"][1], "centered", TITLE)
    L.label(col, n["artist"][0], cw, n["artist"][1], "centered", ARTIST)
    L.label(col, n["album"][0], cw, n["album"][1], "centered", ALBUM)
    L.label(col, n["meta"][0], cw, n["meta"][1], "centered", meta_line())
    L.raw("*end", "*else", "")
    L.label(col, p["idle_y"], cw, 200, "centered", NOT_PLAYING)
    L.raw("*end", "")

    L.comment("next track")
    L.raw("*if next", "")
    L.art("next", col, p["next_y"], 200, 200)
    L.label(col + 250, p["next_y"] + 50, p["next_w"], 100, "left", NEXT)
    L.raw("*end", "")

    L.comment("control panel + seek bar")
    L.rect(PANEL_BG, 0, top, W, H - top)
    L.position(bx, top, bw, 250)
    L.label(bx, top + 200, 300, 100, "left", ELAPSED)
    L.label(bx + bw - 300, top + 200, 300, 100, "right", LENGTH)

    if WITH_VOLUME:
        L.comment("volume: legacy elements, see WITH_VOLUME")
        L.button("mute", bx, cy, 200, "volume", on="mute")
        L.volume(bx + 275, cy, p["vol_w"], 200)

    L.comment("transport")
    L.button("skipback", p["skipback"], cy - 50, 300, "skipback")
    L.button("playnpause", p["play"], cy - 75, 350, "play", on="pause")
    L.button("skipnext", p["skipnext"], cy - 50, 300, "skipnext")
    # shuffle, repeat, menu: one row of 200-unit buttons, 275 apart, ending
    # flush with the right end of the seek bar
    menu_x = bx + bw - 200
    L.toggle("shuffle", menu_x - 550, cy, 200, "shuffle")
    L.toggle("repeat", menu_x - 275, cy, 200, "repeat")
    L.button("menu", menu_x, cy, 200, "menu")
    L.write(name)


def main():
    import argparse
    global SRC, WITH_VOLUME
    ap = argparse.ArgumentParser(description="Generate Metro UI Reborn layouts")
    ap.add_argument("--out", type=Path, default=SRC, help="output folder (default: src/)")
    ap.add_argument("--no-volume", action="store_true",
                    help="leave out the legacy [volume] slider and mute button")
    a = ap.parse_args()
    SRC, WITH_VOLUME = a.out.resolve(), not a.no_volume
    for name, p in PORTRAIT.items():
        portrait(name, p)
    for name, p in LANDSCAPE.items():
        landscape(name, p)
    print(f"wrote {len(PORTRAIT) + len(LANDSCAPE)} layouts to {SRC}")


if __name__ == "__main__":
    main()
