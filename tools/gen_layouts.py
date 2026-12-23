#!/usr/bin/env python3
"""Generate the Metro UI Reborn subskin layouts (src/*.txt).

The geometry reproduces Metro UI (Dark) 1.6 by BkunS: each orientation is one
design that the original author re-measured per aspect ratio. The per-canvas
numbers live in PORTRAIT / LANDSCAPE below; the element structure lives in
portrait() / landscape().

Also writes skindef.txt from the chosen palette (tools/palette.py).

Output is foobar2000 mobile skin format 2 (UTF-8, LF). Run from anywhere:
    python3 tools/gen_layouts.py [--palette dark|light] [--out DIR] [--name NAME]
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from palette import PALETTES  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
AUTHOR = "William Grant (yougotwill), based on Metro UI by BkunS"
VERSION = "1.2"   # shown in the app's skin list; keep in step with the README status
SRC = ROOT / "src" / "dark"
PALETTE = PALETTES["dark"]

# [volume] and the 'mute' button come from the legacy format 1 designer and are
# not in the format 2 wiki spec, but both work in format 2 skins (device-tested
# on Android, Dec 2026). On by default, as in Metro; --no-volume leaves them out.
WITH_VOLUME = True

# ── Surface colours (set from the palette in main()) ─────────────────────────
ART_BG = PALETTE["art_bg"]        # behind album art
PANEL_BG = PALETTE["panel_bg"]    # control panel
TRACK_GREY = PALETTE["track"]     # seek-track.png colour, for the static live-stream line

# ── Label content (format 2: skin tags + title formatting) ──────────────────
# A bare %field% whose tag is missing prints "?" (and $year() of a missing date
# prints "0000"), so optional fields are wrapped in $if(%x%,%x%,). %title% is
# left bare: foobar2000 falls back to the file name when there is no title tag.
def opt(field: str) -> str:
    return f"$if(%{field}%,%{field}%,)"


DOT = "  $char(183)  "     # " · " separator, via $char like Reformation's $char(9679)

# Track rows are left-aligned (Metro UI 2.0 style). The title keeps its colour;
# every other row uses the greyer font-np-detail.
TITLE = "[font-np-title]%title%"
DETAIL = "[font-np-detail]"
NOT_PLAYING = "[font-np-muted]Not Playing"
NEXT = "Next: [font-np-next][nexttitle][font-np-muted] - [nextartist]"
ELAPSED = "[font-np-time][currentposition]"
LENGTH = "[length]"


# ── Collapsing rows ─────────────────────────────────────────────────────────
# Rows are fixed boxes and *if can't test tags, so empty rows are collapsed in
# title formatting instead: row k shows the k-th item whose fields exist. In
# $if(), a condition made of fields is true when any of them exists.
# Skin tags ([font-*]) can't sit inside $if branches, so collapsing rows share
# one style (no italic album).
class Item:
    def __init__(self, cond: str, value: str):
        self.cond, self.value = cond, value


def nth_present(items: list[Item], k: int) -> str:
    """Title formatting that prints the k-th (0-based) item whose cond is true."""
    if not items:
        return ""
    head, rest = items[0], items[1:]
    present = head.value if k == 0 else nth_present(rest, k - 1)
    absent = nth_present(rest, k)
    if present == absent:                 # both outcomes equal: no test needed
        return present
    return f"$if({head.cond},{present},{absent})"


ARTIST = Item("%artist%", "%artist%")
ALBUM = Item("%album%", "%album%")
GENRE_YEAR = Item("%genre%%date%",
                  "$if(%genre%,%genre%$if(%date%," + DOT + ",),)$if(%date%,$year(%date%),)")
ARTIST_COMPOSER = Item("%artist%%composer%",
                       "$if(%artist%,%artist%$if(%composer%," + DOT + ",),)$if(%composer%,%composer%,)")
# file details, like the Black skin's "[codeclong] [bitrate]" row
FORMAT = Item("%__codec%%__bitrate%",
              "$if(%__codec%,$upper(%__codec%),)$if(%__bitrate%,$if(%__codec%," + DOT + ",)%__bitrate% kbps,)")

# ── Live streams (*if radio) ────────────────────────────────────────────────
# A stream has two info sets: the static one from the stream headers (station
# name as %title%, genre) and the dynamic one that changes with every song
# (%title%/%artist% split from "Artist - Title"). Labels read the dynamic set
# unless they say [infosource-nowplaying-static] (device-verified Dec 2026).
# One label can't switch info set inside $if, so radio rows don't collapse.
STATION = "[infosource-nowplaying-static]%title%"
STATION_GENRE = "[infosource-nowplaying-static]$if(%genre%,%genre%,)"
LIVE = "[font-np-time]$char(9679)  LIVE"

# Track rows as (y offset, height) from each layout's rows_y. The title row is
# as tall as a detail row used to be; the rest share one height.
#   music:     title | artist          | album   | genre·year | codec·bitrate
#   radio:     title | artist          | station | genre      | codec·bitrate
#   classical: title | artist·composer | album   | codec·bitrate
PORTRAIT_ROWS = [(0, 148), (178, 113), (321, 113), (464, 113), (607, 113)]
LANDSCAPE_ROWS = [(0, 150), (210, 110), (380, 110), (550, 110), (720, 110)]


# ── Shared blocks ───────────────────────────────────────────────────────────
SEEK_H = 250        # seek bar box: tall enough to touch, but on a TV the focus
TIMES_GAP = 15      # ring covers the whole box, so the times sit just below it


def seek_area(L, x, y, w, seek_h=SEEK_H, times_gap=TIMES_GAP, times_w=300, times_h=100):
    """Seek bar with elapsed/length. A playing stream that can't seek gets a
    static line, the elapsed (listening) time and a LIVE marker instead.
    'seekable' is false when stopped too, so it's only tested while playing."""
    times_y = y + seek_h + times_gap
    def bar():
        L.position(x, y, w, seek_h)
        L.label(x, times_y, times_w, times_h, "left", ELAPSED)
        L.label(x + w - times_w, times_y, times_w, times_h, "right", LENGTH)
    L.raw("*if playing", "*if seekable", "")
    bar()
    L.raw("*else", "")
    # same band as seek-track.png: 20/250 of the box, 115/250 from its top
    L.rect(TRACK_GREY, x, y + round(seek_h * 115 / 250), w, round(seek_h * 20 / 250))
    L.label(x, times_y, times_w, times_h, "left", ELAPSED)
    L.label(x + w - times_w, times_y, times_w, times_h, "right", LIVE)
    L.raw("*end", "*else", "")
    bar()
    L.raw("*end", "")


def rows_bottom(y0, rows):
    dy, h = rows[-1]
    return y0 + dy + h


def check_clear(name, what, y0, rows, limit, gap=40):
    """Fail the build if the track rows would run into the element below."""
    bottom = rows_bottom(y0, rows)
    assert bottom + gap <= limit, f"{name}: track rows end at {bottom}, too close to {what} at {limit}"


def track_info(L, x, w, y0, rows, idle_y, idle_h=200, align="left"):
    """Track rows: the title, then detail rows filled top-down."""
    def row(i, content):
        dy, h = rows[i]
        L.label(x, y0 + dy, w, h, align, content)

    def collapsing(items):
        row(0, TITLE)
        for k in range(len(items)):
            row(k + 1, DETAIL + nth_present(items, k))

    L.raw("*if playing", "*if radio", "")
    row(0, TITLE)
    row(1, DETAIL + nth_present([ARTIST], 0))
    row(2, DETAIL + STATION)
    row(3, DETAIL + STATION_GENRE)
    row(4, DETAIL + FORMAT.value)
    L.raw("*elseif classical", "")
    collapsing([ARTIST_COMPOSER, ALBUM, FORMAT])
    L.raw("*else", "")
    collapsing([ARTIST, ALBUM, GENRE_YEAR, FORMAT])
    L.raw("*end", "*else", "")
    L.label(x, idle_y, w, idle_h, align, NOT_PLAYING)
    L.raw("*end", "")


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
        with open(SRC / name, "w", encoding="utf-8", newline="\n") as f:     # LF on Windows too
            f.write("\n".join(self.lines).rstrip() + "\n")


# ── Portrait ────────────────────────────────────────────────────────────────
# Portrait is a vertical stack below a square album art, laid out to fit:
#   seek bar + times | track rows (centred) | Next: (if room) | mute + volume |
#   skip back / play / skip next | shuffle / repeat / menu (same columns)
# Spare height is spread evenly between the blocks. If the stack doesn't fit,
# "Next:" is dropped first, then the buttons shrink (not below 70%).
# Screens: (W, H, art size, art x, side margin, content width).
PORTRAIT_SCREENS = {
    "portrait-9-16-2250x4000.txt": (2250, 4000, 2250, 0, 50, 2150),
    "portrait-10-16-2500x4000.txt": (2500, 4000, 2250, 125, 125, 2250),
    "portrait-2-3-2666x4000.txt": (2666, 4000, 2250, 208, 208, 2250),
    "portrait-3-4-3000x4000.txt": (3000, 4000, 2250, 375, 250, 2500),
    # the app's drawing area on an iPhone without the status and home-indicator
    # bars (Reformation's "notHSB" 1125x2166): avoids stretching 19.5:9 into it
    "portrait-9-17.3-2250x4332.txt": (2250, 4332, 2250, 0, 50, 2150),
    "portrait-9-19.5-2250x4875.txt": (2250, 4875, 2250, 0, 50, 2150),
    "portrait-9-20-2250x5000.txt": (2250, 5000, 2250, 0, 50, 2150),
    "portrait-9-21-2250x5250.txt": (2250, 5250, 2250, 0, 50, 2150),
}
PORTRAIT = PORTRAIT_SCREENS         # names used for the skindef's skin: lines

BASE_PANEL = 1750                   # panel height of the 9:16 layout, sizes scale from it
P_VOL, P_SKIP, P_PLAY, P_NEXT = 200, 250, 300, 200
P_TOGGLE = P_SKIP                   # shuffle / repeat / menu match the skip buttons
P_COLUMN = 500                      # centre-to-centre spacing of the button columns
P_IDLE = 235                        # "Not Playing", in step with the row text
P_VOL_SIDE = 150                    # extra side padding for the mute + volume row
P_VOL_GAP = 20                      # mute button to slider box


# Full-screen tall phones (about 9:19 and taller) have a home-indicator bar
# (iPhone: ~34 of 844 pt, about 4% of the height); keep the bottom row clear.
# Shorter canvases such as the "notHSB" one already exclude it.
HOME_BAR = 0.041
HOME_BAR_FROM = 2.0                 # H / W at which the home-bar margin applies

# How spare height is shared between the gaps (rows -> Next stays at the
# minimum). Next -> volume gets the most so the volume row isn't on top of
# "Next:"; volume -> transport the least so the buttons sit with the slider.
GAP_WEIGHTS = {"times_rows": 1.0, "rows_next": 0.0, "next_vol": 2.0,
               "vol_play": 0.5, "play_toggles": 1.0}
# Minimum per gap (spare height is added on top by GAP_WEIGHTS)
MIN_GAPS = {"times_rows": 25, "rows_next": 25, "next_vol": 60, "vol_play": 10, "play_toggles": 25}
KEEP_NEXT_MIN = 0.80                # shrink buttons to this before dropping "Next:"


def plan_portrait(H, art, W=2250):
    """Fit the stack into the panel; returns sizes, y positions and flags.

    Order of preference: everything at the screen's size scale; keep "Next:"
    with buttons down to 85%; the same at the base size scale; drop "Next:"
    (buttons down to 70%)."""
    panel = H - art
    margin_home = round(H * HOME_BAR) if H / W >= HOME_BAR_FROM else None

    def attempt(k, with_next):
        z = lambda v: round(v * k)                  # noqa: E731
        rows = [(z(dy), z(h)) for dy, h in PORTRAIT_ROWS]
        rows_h = rows[-1][0] + rows[-1][1]
        seek_h, times_gap, times_h = z(SEEK_H), z(TIMES_GAP), z(100)
        margin = margin_home if margin_home is not None else z(50)
        names = ["times_rows", "rows_next", "next_vol", "vol_play", "play_toggles"] if with_next \
            else ["times_rows", "next_vol", "vol_play", "play_toggles"]   # next_vol = rows -> volume
        # the 60 above the volume row keeps it off "Next:"; without Next, 25 will do
        mins = dict(MIN_GAPS, next_vol=MIN_GAPS["next_vol"] if with_next else 25)
        fixed = seek_h + times_gap + times_h + rows_h + (z(P_NEXT) if with_next else 0) \
            + margin + sum(mins[n] for n in names)
        buttons = z(P_VOL) + z(P_PLAY) + z(P_TOGGLE)
        kb = min(1.0, int((panel - fixed) / buttons * 100) / 100)   # floor to 1%: rounding headroom
        return dict(k=k, z=z, rows=rows, rows_h=rows_h, seek_h=seek_h, times_gap=times_gap,
                    times_h=times_h, margin=margin, names=names, fixed=fixed, mins=mins,
                    buttons=buttons, kb=kb, with_next=with_next)

    k_screen = max(1.0, panel / BASE_PANEL) ** 0.35
    for k, with_next, kb_min in ((k_screen, True, KEEP_NEXT_MIN), (1.0, True, KEEP_NEXT_MIN),
                                 (k_screen, False, 0.7), (1.0, False, 0.7)):
        a = attempt(k, with_next)
        if a["kb"] >= kb_min:
            break
    else:
        raise AssertionError(f"portrait {H}: stack does not fit")

    z, kb, k = a["z"], a["kb"], a["k"]
    b = lambda v: round(v * k * kb)                 # noqa: E731
    vol, play, toggle = b(P_VOL), b(P_PLAY), b(P_TOGGLE)
    spare = panel - a["fixed"] - (vol + play + toggle)
    total_w = sum(GAP_WEIGHTS[n] for n in a["names"])
    gap = {n: a["mins"][n] + int(spare * GAP_WEIGHTS[n] / total_w) for n in a["names"]}

    y = art + a["seek_h"] + a["times_gap"] + a["times_h"] + gap["times_rows"]
    plan = dict(k=k, kb=kb, rows=a["rows"], seek_h=a["seek_h"], times_gap=a["times_gap"],
                times_h=a["times_h"], rows_y=y, with_next=a["with_next"], next_size=z(P_NEXT),
                margin=a["margin"], vol=vol, skip=b(P_SKIP), play=play, toggle=toggle, gaps=gap)
    y += a["rows_h"]
    if a["with_next"]:
        y += gap["rows_next"]
        plan["next_y"] = y
        y += z(P_NEXT)
    y += gap["next_vol"]
    plan["vol_y"] = y
    y += vol + gap["vol_play"]
    plan["play_y"] = y
    y += play + gap["play_toggles"]
    plan["toggle_y"] = y
    assert y + toggle + a["margin"] <= H, f"portrait {H}: stack overflows its bottom margin"
    return plan


def portrait(name, s):
    W, H, art, ax, m, cw = s
    q = plan_portrait(H, art, W)
    z = lambda v: round(v * q["k"])                 # noqa: E731
    L = Layout(W, H, name.removesuffix(".txt"))

    L.comment("album art")
    L.rect(ART_BG, 0, 0, W, art)
    L.art("main", ax, 0, art, art)

    L.comment("control panel + seek bar")
    L.rect(PANEL_BG, 0, art, W, H - art)
    seek_area(L, m, art, cw, q["seek_h"], q["times_gap"], z(300), q["times_h"])

    L.comment("track info (centred)")
    rows_h = q["rows"][-1][0] + q["rows"][-1][1]
    idle_h = z(P_IDLE)
    track_info(L, m, cw, q["rows_y"], q["rows"], q["rows_y"] + (rows_h - idle_h) // 2,
               idle_h, align="centered")

    if q["with_next"]:
        n, ny = q["next_size"], q["next_y"]
        L.comment("next track")
        L.raw("*if next", "")
        L.art("next", m, ny, n, n)
        L.label(m + n + z(50), ny + (n - z(100)) // 2, cw - n - z(50), z(100), "left", NEXT)
        L.raw("*end", "")

    if WITH_VOLUME:
        v = q["vol"]
        L.comment("volume: mute + slider across the width (legacy elements, see WITH_VOLUME)")
        vx = m + z(P_VOL_SIDE)
        L.button("mute", vx, q["vol_y"], v, "volume", on="mute")
        sx = vx + v + z(P_VOL_GAP)
        L.volume(sx, q["vol_y"], m + cw - z(P_VOL_SIDE) - sx, v)

    # three button columns centred on the canvas
    cx = W // 2
    cols = [cx - z(P_COLUMN), cx, cx + z(P_COLUMN)]
    py, pz, sk, tg = q["play_y"], q["play"], q["skip"], q["toggle"]
    L.comment("transport")
    L.button("skipback", cols[0] - sk // 2, py + (pz - sk) // 2, sk, "skipback")
    L.button("playnpause", cols[1] - pz // 2, py, pz, "play", on="pause")
    L.button("skipnext", cols[2] - sk // 2, py + (pz - sk) // 2, sk, "skipnext")
    L.comment("shuffle / repeat / menu under the transport")
    ty = q["toggle_y"]
    L.toggle("shuffle", cols[0] - tg // 2, ty, tg, "shuffle")
    L.toggle("repeat", cols[1] - tg // 2, ty, tg, "repeat")
    L.button("menu", cols[2] - tg // 2, ty, tg, "menu")
    L.write(name)


# ── Landscape ───────────────────────────────────────────────────────────────
# top = height of the art/info area; art = (x, y, size); col/cw = info column;
# rows_y = top of the five track rows (see LANDSCAPE_ROWS).
LANDSCAPE = {
    "landscape-16-9-4000x2250.txt": dict(
        H=2250, top=1450, art=(200, 100, 1250), col=1650, cw=2150, rows_y=225,
        idle_y=475, next_y=1150, next_w=1900,
        bar=(200, 3600), ctl_y=1900, vol_w=550,
        skipback=1350, play=1825, skipnext=2350),
    "landscape-16-10-4000x2500.txt": dict(
        H=2500, top=1700, art=(75, 75, 1550), col=1700, cw=2225, rows_y=225,
        idle_y=400, next_y=1350, next_w=1975,
        bar=(75, 3850), ctl_y=2175, vol_w=600,
        skipback=1300, play=1825, skipnext=2400),
    "landscape-3-2-4000x2666.txt": dict(
        H=2666, top=1800, art=(75, 75, 1650), col=1800, cw=2125, rows_y=265,
        idle_y=490, next_y=1450, next_w=1875,
        bar=(75, 3850), ctl_y=2300, vol_w=600,
        skipback=1300, play=1825, skipnext=2400),
    "landscape-4-3-4000x3000.txt": dict(
        H=3000, top=2000, art=(75, 125, 1750), col=1900, cw=2025, rows_y=375,
        idle_y=525, next_y=1525, next_w=1775,
        bar=(75, 3850), ctl_y=2575, vol_w=600,
        skipback=1350, play=1825, skipnext=2350),
}


def landscape(name, p):
    W, H, top, col, cw = p.get("W", 4000), p["H"], p["top"], p["col"], p["cw"]
    kt = p.get("k", 1.0)                      # text scale (TV layout)
    tz = lambda v: round(v * kt)              # noqa: E731
    rows = p.get("rows", LANDSCAPE_ROWS)
    L = Layout(W, H, name.removesuffix(".txt"))
    bx, bw = p["bar"]
    cy = p["ctl_y"]
    nxt = tz(200)

    L.comment("album art + track info")
    L.rect(ART_BG, 0, 0, W, top)
    ax, ay, asz = p["art"]
    L.art("main", ax, ay, asz, asz)

    check_clear(name, "the next row", p["rows_y"], rows, p["next_y"])
    assert p["next_y"] + nxt <= top, f"{name}: next row overflows the art area"
    track_info(L, col, cw, p["rows_y"], rows, p["idle_y"], tz(200))

    L.comment("next track")
    L.raw("*if next", "")
    L.art("next", col, p["next_y"], nxt, nxt)
    L.label(col + nxt + tz(50), p["next_y"] + tz(50), p["next_w"], tz(100), "left", NEXT)
    L.raw("*end", "")

    L.comment("control panel + seek bar")
    L.rect(PANEL_BG, 0, top, W, H - top)
    kt_times = p.get("k_times", kt)          # times / LIVE may scale separately (TV)
    t_w, t_h = round(300 * kt_times), round(100 * kt_times)
    seek_area(L, bx, top, bw, SEEK_H, TIMES_GAP, t_w, t_h)
    times_bottom = top + SEEK_H + TIMES_GAP + t_h
    assert cy - times_bottom >= 80, f"{name}: controls too close to the times ({cy - times_bottom})"
    assert cy + 275 <= H, f"{name}: play button runs off the bottom"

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


# ── Derived layouts: modern aspect ratios and Android TV ────────────────────
# New canvases are computed from an existing layout so its proportions carry over
# and every later change applies to them too.

def derive_landscape(base: str, ratio: float) -> tuple[str, dict]:
    """Wider screen (ratio:9) from a landscape layout of the same height.

    Horizontal positions and stretchable widths (track rows, seek bar, volume
    slider) scale with the width; the art and buttons keep their size, centred
    where the base layout would put them."""
    b = LANDSCAPE[base]
    H = b["H"]
    W = round(H * ratio / 9)
    fx = W / 4000
    X = lambda x: round(x * fx)                                     # noqa: E731
    cx = lambda x, s: X(x + s / 2) - s // 2                         # noqa: E731
    (ax, ay, asz), (bx, bw) = b["art"], b["bar"]
    p = dict(b, W=W, art=(X(ax), ay, asz), col=X(b["col"]), cw=round(b["cw"] * fx),
             next_w=round(b["next_w"] * fx), bar=(X(bx), round(bw * fx)),
             vol_w=round(b["vol_w"] * fx),
             skipback=cx(b["skipback"], 300), play=cx(b["play"], 350),
             skipnext=cx(b["skipnext"], 300))
    label = f"{ratio:g}"
    return f"landscape-{label}-9-{W}x{H}.txt", p


for _r in (19.5, 20, 21):
    _n, _p = derive_landscape("landscape-16-9-4000x2250.txt", _r)
    LANDSCAPE[_n] = _p

# Android TV (-tv). Device-tested Dec 2026: foobar2000 on Android TV does pick
# -tv subskins. Track rows and "Next:" are 1.2x (1.4x looked too big on the
# TV); the times and "LIVE" are 1.4x, which read well from a distance. Row
# spacing is 1.1x; the controls move down to clear the larger times.
TV_TEXT, TV_SPACING, TV_TIMES = 1.2, 1.1, 1.4


def tv_layout() -> dict:
    b = LANDSCAPE["landscape-16-9-4000x2250.txt"]
    rows = [(round(dy * TV_SPACING), round(h * TV_TEXT)) for dy, h in LANDSCAPE_ROWS]
    nxt = round(200 * TV_TEXT)
    times_bottom = b["top"] + SEEK_H + TIMES_GAP + round(100 * TV_TIMES)
    return dict(b, k=TV_TEXT, k_times=TV_TIMES, rows=rows, rows_y=175, idle_y=425,
                next_y=1160, next_w=b["cw"] - nxt - round(50 * TV_TEXT),
                ctl_y=times_bottom + 90)


LANDSCAPE["landscape-16-9-tv-4000x2250.txt"] = tv_layout()


# ── skindef.txt ─────────────────────────────────────────────────────────────
# Browse-page icons (rendered by tools/render_assets.sh)
SKINDEF_IMAGES = """\
defaultart: noart.png
iconplay: play.png
iconpause: pause.png
iconmenu: icon-menu.png
iconlist: icon-list.png
iconspeaker: icon-speaker.png
iconsliders: icon-sliders.png
iconadd: icon-add.png
iconremove: icon-remove.png
iconfolder: folder.png
""" + "".join(f"iconfolder-{k}: folder-{k}.png\n" for k in (
    "album all artist bits chorus compilation composer genre instrument orchestra "
    "period playlist rating style title type year upnp shuffle").split())


def write_skindef(name: str):
    """No comments: no known skin puts them in skindef.txt, so we don't either."""
    p = PALETTE
    def size(f):    # "landscape-16-9-tv-4000x2250.txt" -> "4000x2250-tv"
        dims = f.removesuffix(".txt").rsplit("-", 1)[1]
        return dims + ("-tv" if "-tv-" in f else "")
    lines = [
        "skin-format: 2", f"name: {name}", f"author: {AUTHOR}",
        f"version: {VERSION}", f"match-system-theme: {p['theme']}", "",
        SKINDEF_IMAGES.rstrip("\n"), "",
        f"backgroundcol: {p['background']}", f"highlightcol: {p['highlight']}", "",
        f"genericfont: {p['genericfont']}", f"artistfont: {p['artistfont']}",
        f"titlefont: {p['titlefont']}", f"albumfont: {p['albumfont']}", "",
        f"font-np-title: {p['np_title']}", f"font-np-detail: {p['np_detail']}",
        f"font-np-muted: {p['np_muted']}", f"font-np-next: {p['np_next']}",
        f"font-np-time: {p['np_time']}", "",
        *(f"skin: {size(f)} {f}" for f in LANDSCAPE), "",
        *(f"skin: {size(f)} {f}" for f in PORTRAIT),
    ]
    with open(SRC / "skindef.txt", "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines) + "\n")


def main():
    import argparse
    global SRC, WITH_VOLUME, PALETTE, ART_BG, PANEL_BG, TRACK_GREY
    ap = argparse.ArgumentParser(description="Generate Metro UI Reborn layouts + skindef")
    ap.add_argument("--palette", choices=sorted(PALETTES), default="dark")
    ap.add_argument("--out", type=Path, help="output folder (default: src/<palette>)")
    ap.add_argument("--name", help="skin name (default: 'Metro UI Reborn (<Palette>)')")
    ap.add_argument("--no-volume", action="store_true",
                    help="leave out the legacy [volume] slider and mute button")
    a = ap.parse_args()
    PALETTE = PALETTES[a.palette]
    ART_BG, PANEL_BG, TRACK_GREY = PALETTE["art_bg"], PALETTE["panel_bg"], PALETTE["track"]
    SRC = (a.out or ROOT / "src" / a.palette).resolve()
    WITH_VOLUME = not a.no_volume
    SRC.mkdir(parents=True, exist_ok=True)
    for name, p in PORTRAIT.items():
        portrait(name, p)
    for name, p in LANDSCAPE.items():
        landscape(name, p)
    write_skindef(a.name or f"Metro UI Reborn ({a.palette.capitalize()})")
    print(f"wrote {len(PORTRAIT) + len(LANDSCAPE)} layouts + skindef ({a.palette}) to {SRC}")


if __name__ == "__main__":
    main()
