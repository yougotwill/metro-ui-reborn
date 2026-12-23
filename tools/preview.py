#!/usr/bin/env python3
"""Rough PNG preview of a foobar2000 mobile layout, drawn with ImageMagick.

Not a faithful renderer (use fb2km-skin-viewer or a device for that). It is
good enough to compare geometry, colours and which *if branches show:

    python3 tools/preview.py src/portrait-9-16-2250x4000.txt -o build/p.png
    python3 tools/preview.py LAYOUT --state stopped
    python3 tools/preview.py LAYOUT --classical --no-next
    python3 tools/preview.py LAYOUT --radio            # live stream state

Labels: first colour/font tag sets the whole label's colour; title formatting
is evaluated only for %field%, $year(), $upper() and $if(); legacy [tags] use
sample values.
"""
from __future__ import annotations

import argparse
import re
import subprocess
from pathlib import Path

import os

FONT_DIRS = [Path.home() / "Library/Fonts", Path("/Library/Fonts"),                    # macOS
             Path("/opt/homebrew/share/fonts"),
             Path(os.environ.get("LOCALAPPDATA", "")) / "Microsoft/Windows/Fonts",     # Windows (per user)
             Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts",                  # Windows
             Path.home() / ".local/share/fonts", Path("/usr/share/fonts/truetype/roboto")]  # Linux
# foobar2000 mobile renders with Roboto on Android; fall back to system sans.
FONT_CANDIDATES = {
    False: ["Roboto[wdth,wght].ttf", "Roboto-Regular.ttf"],
    True: ["Roboto-Italic[wdth,wght].ttf", "Roboto-Italic.ttf"],
}
FALLBACKS = {False: ["/System/Library/Fonts/SFNS.ttf", "C:/Windows/Fonts/segoeui.ttf",
                     "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"],
             True: ["/System/Library/Fonts/SFNSItalic.ttf", "C:/Windows/Fonts/segoeuii.ttf",
                    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Oblique.ttf"]}


def find_font(italic: bool) -> str:
    for d in FONT_DIRS:
        for name in FONT_CANDIDATES[italic]:
            if (d / name).is_file():
                return str(d / name)
    return next((f for f in FALLBACKS[italic] if Path(f).is_file()), FALLBACKS[italic][0])


FONTS = {i: find_font(i) for i in (False, True)}

SAMPLE = {
    "title": "Hounds of Love", "artist": "Kate Bush", "album": "Hounds of Love",
    "album artist": "Kate Bush", "composer": "Kate Bush", "genre": "Art Pop",
    "date": "1985", "year": "1985", "codec": "FLAC", "codeclong": "FLAC",
    "bitrate": "1011 kbps", "__bitrate": "1011", "__codec": "FLAC", "samplerate": "44100",
    "__bitspersample": "16", "channels": "2", "__encoding": "lossless",
    "length": "4:33", "currentposition": "1:52", "remaining": "-2:41",
    "nexttitle": "Running Up That Hill", "nextartist": "Kate Bush", "nextalbum": "Hounds of Love",
    "tracknumber": "02", "system_time": "21:45",
}
# A live stream: the dynamic set follows the song ("Artist - Title" split into
# %artist%/%title%, no genre); the static set holds the stream headers.
RADIO = dict(SAMPLE, title="Running Up That Hill", artist="Kate Bush", album="", composer="",
             genre="", date="", year="", length="", __codec="AAC", codec="AAC",
             codeclong="AAC", __bitrate="320", bitrate="320 kbps", __bitspersample="",
             __encoding="lossy", streamtitle="Radio Paradise - Main Mix")
RADIO_STATIC = dict(RADIO, title="Radio Paradise - Main Mix", artist="", genre="Eclectic")


def read(path: Path) -> str:
    raw = path.read_bytes()
    if raw[:2] in (b"\xff\xfe", b"\xfe\xff"):
        return raw.decode("utf-16")
    return raw.decode("utf-8-sig")


def parse_skindef(folder: Path) -> dict:
    for name in ("skindef.txt", "skindef.skindef"):
        if (folder / name).exists():
            text = read(folder / name)
            return dict(re.findall(r"^([\w-]+): (.+?)\s*$", text, re.M))
    return {}


def font_of(tag: str, sd: dict):
    """[font-x] -> (rgb, bold, italic); falls back to xfont like the app."""
    value = sd.get(tag) or sd.get(tag[5:] + "font")
    if not value:
        return None
    rgb, _, style = value.partition(";")
    return rgb, "bold" in style, "italic" in style


def evaluate(content: str, sd: dict, data: dict):
    """Return (text, rgb, bold, italic) for a label."""
    rgb, bold, italic = sd.get("genericfont", "0,0,0").split(";")[0], False, False
    first = True

    def tag(m):
        nonlocal rgb, bold, italic, first
        t = m.group(1).lower()
        if t in ("b", "i", "-b", "-i"):
            if first:
                bold = bold or t == "b"
                italic = italic or t == "i"
            return ""
        if t.startswith("rgb-"):
            if first:
                rgb = ",".join(re.split(r"[-,]", t[4:]))
            first = False
            return ""
        if t.startswith("font-") or t.startswith("color-"):
            f = font_of(t, sd)
            if f and first:
                rgb, bold, italic = f
            first = False
            return ""
        if t.startswith("infosource-"):
            return ""
        if t in data:
            return data[t]
        return m.group(0)

    text = re.sub(r"\[([\w -]+?)\]", tag, content)
    # Like the app: a missing field prints "?" ($year of it prints "0000"),
    # but counts as false inside $if(). MISSING marks it until the end.
    MISSING = "\x01"
    text = re.sub(r"%([\w ]+)%", lambda m: data.get(m.group(1).lower()) or MISSING, text)
    for _ in range(40):  # innermost-first; collapsing rows nest deeply
        text = re.sub(r"\$year\(([^(),]*)\)",
                      lambda m: "0000" if MISSING in m.group(1) else m.group(1)[:4], text)
        text = re.sub(r"\$upper\(([^(),]*)\)", lambda m: m.group(1).upper(), text)
        text = re.sub(r"\$if\(([^(),]*),([^(),]*)(?:,([^(),]*))?\)",
                      lambda m: m.group(2) if m.group(1).replace(MISSING, "").strip()
                      else (m.group(3) or ""), text)
        text = re.sub(r"\$char\((\d+)\)", lambda m: chr(int(m.group(1))), text)
    text = text.replace(MISSING, "?").replace("'", "")
    return text.strip(), rgb, bold, italic


def elements(lines, env):
    """Yield (kind, params) for elements whose *if branches are true."""
    stack = []          # [draw, taken]
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        if line.startswith("*"):
            word = line.split()
            if word[0] in ("*if", "*elseif"):
                neg = word.count("not") % 2 == 1
                val = env.get(word[-1], False) != neg
                if word[0] == "*if":
                    stack.append([val, val])
                elif stack:
                    stack[-1][0] = not stack[-1][1] and val
                    stack[-1][1] = stack[-1][1] or val
            elif word[0] == "*else" and stack:
                stack[-1][0] = not stack[-1][1]
                stack[-1][1] = True
            elif word[0] == "*end" and stack:
                stack.pop()
            i += 1
            continue
        m = re.fullmatch(r"\[(\w+)\]", line)
        if m:
            kind = m.group(1)
            n = {"rectangle": 2, "frame": 2, "line": 2, "image": 2, "albumart": 2,
                 "label": 3, "position": 4, "volume": 4, "button": 6}.get(kind, 0)
            params = [p.strip() for p in lines[i + 1:i + 1 + n]]
            if all(s[0] for s in stack):
                yield kind, params
            i += 1 + n
            continue
        i += 1


def colour(value: str, sd: dict) -> str:
    value = value.split("//")[0].strip()
    for key in (value, value + "col"):
        if key in sd and re.fullmatch(r"\d+,\d+,\d+", sd[key]):
            value = sd[key]
    return f"rgb({value})"


def render(layout: Path, out: Path, width: int, env: dict):
    folder = layout.parent
    sd = parse_skindef(folder)
    m = re.search(r"(\d+)x(\d+)", layout.name)
    W, H = int(m[1]), int(m[2])
    s = width / W
    height = round(H * s)
    data = RADIO if env.get("radio") else SAMPLE
    tmp = out.parent / (out.stem + "-parts")
    tmp.mkdir(parents=True, exist_ok=True)

    art = tmp / "art.png"
    subprocess.run(["magick", "-size", "600x600", "gradient:rgb(170,60,90)-rgb(40,40,120)", str(art)], check=True)

    cmd = ["magick", "-size", f"{width}x{height}", f"xc:{colour('backgroundcol', sd)}"]
    def S(*v):
        return [round(x * s) for x in v]

    def place(img, x, y, w, h):
        X, Y, Wd, Ht = S(x, y, w, h)
        cmd.extend(["(", str(img), "-resize", f"{max(Wd,1)}x{max(Ht,1)}!", ")",
                    "-geometry", f"+{X}+{Y}", "-composite"])

    labels = 0
    for kind, p in elements(read(layout).splitlines(), env):
        box = [int(v) for v in p[-1 if kind in ("rectangle", "frame", "line", "image") else 0]
               .split("//")[0].split(",")] if p else None
        if kind == "rectangle":
            x, y, w, h = box
            X, Y, X2, Y2 = S(x, y, x + w, y + h)
            cmd += ["-fill", colour(p[0], sd), "-draw", f"rectangle {X},{Y},{X2 - 1},{Y2 - 1}"]
        elif kind == "image":
            place(folder / p[0], *box)
        elif kind == "albumart":
            show_art = env.get("playing") and not env.get("radio")
            img = art if show_art else folder / sd.get("defaultart", "noart.png")
            if p[1] == "next" or img.exists():
                place(art if p[1] == "next" else img, *box)
        elif kind in ("position", "volume"):
            x, y, w, h = box
            frac = 0.7 if kind == "volume" else 0.41
            place(folder / p[2], x, y, w, h)
            if len(p) > 3 and (folder / p[3]).exists():
                X, Y, Wd, Ht = S(x, y, w * frac, h)
                cmd.extend(["(", str(folder / p[3]), "-resize", f"{round(w*s)}x{Ht}!",
                            "-crop", f"{max(Wd,1)}x{Ht}+0+0", "+repage", ")",
                            "-geometry", f"+{X}+{Y}", "-composite"])
            kw = h * 136 / 250
            place(folder / p[1], x + w * frac - kw / 2, y, kw, h)
        elif kind == "button":
            playing = env.get("playing") and not env.get("paused")
            alt = (p[1] == "playnpause" and playing) or (p[1] in env.get("on", ()))
            place(folder / (p[4] if alt else p[2]), *box)
        elif kind == "label":
            src = data
            if env.get("radio") and "[infosource-nowplaying-static]" in p[2]:
                src = RADIO_STATIC
            text, rgb, bold, italic = evaluate(p[2], sd, src)
            if not text:
                continue
            x, y, w, h = box
            X, Y, Wd, Ht = S(x, y, w, h)
            pt = 0.81 * Ht * 0.75                      # px -> pt at 72 dpi
            grav = {"left": "West", "right": "East"}.get(p[1].split(",")[0], "Center")
            img = tmp / f"label{labels}.png"
            labels += 1
            font = FONTS[italic]
            # variable fonts render at their default (Regular) weight: fake the
            # app's medium-weight [b] with a hairline stroke in the text colour
            weight = ["-stroke", f"rgb({rgb})", "-strokewidth", f"{max(pt / 40, 0.6):.2f}"] if bold else []
            # shrink to fit width down to ~64%, like the app, then let it clip
            for _ in range(0 if "noreducesize" in p[1] else 6):
                r = subprocess.run(["magick", "-font", font, "-pointsize", f"{pt:.1f}", *weight,
                                    f"label:{text}", "-format", "%w", "info:"],
                                   capture_output=True, text=True)
                tw = int(r.stdout or 0)
                if tw <= Wd or pt <= 0.81 * Ht * 0.75 * 0.64:
                    break
                pt = max(pt * Wd / tw * 0.98, 0.81 * Ht * 0.75 * 0.64)
            subprocess.run(["magick", "-background", "none", "-fill", f"rgb({rgb})",
                            "-font", font, "-pointsize", f"{pt:.1f}", *weight,
                            f"label:{text}", "-gravity", grav, "-extent", f"{max(Wd,1)}x{max(Ht,1)}", str(img)],
                           check=True)
            cmd += [str(img), "-geometry", f"+{X}+{Y}", "-composite"]
    cmd.append(str(out))
    subprocess.run(cmd, check=True)
    print(f"wrote {out} ({width}x{height})")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("layout", type=Path)
    ap.add_argument("-o", "--out", type=Path)
    ap.add_argument("-w", "--width", type=int, default=540)
    ap.add_argument("--state", choices=["playing", "paused", "stopped"], default="playing")
    ap.add_argument("--classical", action="store_true")
    ap.add_argument("--no-next", action="store_true")
    ap.add_argument("--radio", action="store_true")
    a = ap.parse_args()
    playing = a.state != "stopped"
    env = {"playing": playing, "paused": a.state == "paused", "classical": a.classical and playing,
           "next": playing and not a.no_next and not a.radio, "radio": a.radio and playing,
           "seekable": playing and not a.radio, "on": ("repeat",)}
    out = a.out or Path("build/preview") / (a.layout.stem + ".png")
    out.parent.mkdir(parents=True, exist_ok=True)
    render(a.layout, out, a.width, env)


if __name__ == "__main__":
    main()
