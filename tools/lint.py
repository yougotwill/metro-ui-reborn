#!/usr/bin/env python3
"""Sanity-check a foobar2000 mobile skin folder before packing.

Checks: skindef keys and referenced files, subskin declarations, element line
counts, boxes inside the canvas, balanced *if/*end, font tags that exist, and
images that are shipped but never used.

    python3 tools/lint.py [src]
Exit status is non-zero if any error is found.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

# element -> number of parameter lines after the header
ELEMENTS = {
    "[rectangle]": 2, "[frame]": 2, "[line]": 2, "[image]": 2, "[albumart]": 2,
    "[label]": 3, "[position]": 4, "[volume]": 4, "[button]": 6,
}
BUTTON_ACTIONS = {"playnpause", "play", "pause", "stop", "skipnext", "skipback", "menu",
                  "repeat", "shuffle", "onetrack", "stopaftercurrent", "mute"}
CONDITIONS = {"playing", "paused", "next", "classical", "radio", "seekable"}
BUILTIN_FONTS = {"font-title", "font-artist", "font-album", "font-generic"}  # -> *font fallback
IMG = re.compile(r"\.(png|webp|jpe?g)$", re.I)
# fields that always have a value (title falls back to the file name)
ALWAYS_SET = {"title", "filename", "codec", "__codec", "length", "playback_time"}
GUARDS = ("$if(", "$if2(", "$if3(", "$ifgreater(", "$iflonger(", "$ifequal(")


def unguarded_fields(content: str) -> list[str]:
    """%fields% not inside a $if-style function: these print '?' when the tag is
    missing (seen on device as '?' for album and '?0000' for genre + $year)."""
    out, stack, i = [], [], 0
    while i < len(content):
        if content[i] == "$":
            m = re.match(r"\$\w+\(", content[i:])
            if m:
                stack.append(m.group(0) in GUARDS)
                i += len(m.group(0))
                continue
        if content[i] == "(":
            stack.append(False)
        elif content[i] == ")" and stack:
            stack.pop()
        elif content[i] == "%":
            end = content.find("%", i + 1)
            if end > i:
                field = content[i + 1:end].lower()
                if not any(stack) and field not in ALWAYS_SET:
                    out.append(field)
                i = end
        i += 1
    return out


class Lint:
    def __init__(self, root: Path):
        self.root = root
        self.errors: list[str] = []
        self.warnings: list[str] = []
        self.used_images: set[str] = set()
        # exact names: macOS/Windows file systems ignore case, Android does not
        self.files = {p.name for p in root.iterdir()} if root.is_dir() else set()

    def err(self, where, msg):
        self.errors.append(f"{where}: {msg}")

    def warn(self, where, msg):
        self.warnings.append(f"{where}: {msg}")

    def image(self, where, name):
        self.used_images.add(name)
        if name not in self.files:
            near = [f for f in self.files if f.lower() == name.lower()]
            hint = f" (did you mean '{near[0]}'? names are case-sensitive)" if near else ""
            self.err(where, f"missing image '{name}'{hint}")

    # ── skindef ────────────────────────────────────────────────────────────
    def skindef(self):
        path = self.root / "skindef.txt"
        if not path.is_file():
            self.err("skindef.txt", "not found")
            return [], set()
        layouts, fonts, keys = [], set(), {}
        for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            where = f"skindef.txt:{n}"
            if not line.strip():
                continue
            m = re.fullmatch(r"([\w-]+): (.+)", line.strip())
            if not m:
                self.err(where, f"not 'key: value': {line!r}")
                continue
            key, value = m.groups()
            if key == "skin":
                sm = re.fullmatch(r"(\d+)x(\d+)(-phone|-tablet|-tv)? (\S+)", value)
                if not sm:
                    self.err(where, f"bad subskin declaration {value!r}")
                    continue
                layouts.append((int(sm[1]), int(sm[2]), sm[4]))
                continue
            if key in keys:
                self.warn(where, f"duplicate key '{key}'")
            keys[key] = value
            if key.endswith("font") or key.startswith("font-"):
                if not re.fullmatch(r"\d{1,3},\d{1,3},\d{1,3}(;(bold|italic))?", value):
                    self.err(where, f"bad font value {value!r}")
                fonts.add(key)
            elif key.endswith("col"):
                if not re.fullmatch(r"\d{1,3},\d{1,3},\d{1,3}", value):
                    self.err(where, f"bad colour value {value!r}")
            elif key == "defaultart" or key.startswith("icon"):
                self.image(where, value)
        if keys.get("skin-format") != "2":
            self.warn("skindef.txt", "skin-format is not 2")
        for req in ("name", "author", "version", "backgroundcol"):
            if req not in keys:
                self.err("skindef.txt", f"missing '{req}'")
        if not layouts:
            self.err("skindef.txt", "no 'skin:' declarations")
        return layouts, fonts

    # ── layout ─────────────────────────────────────────────────────────────
    def layout(self, W, H, name, fonts):
        path = self.root / name
        if not path.is_file():
            self.err(name, "declared in skindef.txt but not found")
            return
        lines = path.read_text(encoding="utf-8").splitlines()
        depth, i = 0, 0

        def box(n, text, points=False):
            parts = text.split("//")[0].strip().split(",")
            try:
                a, b, c, d = (int(p) for p in parts)
            except ValueError:
                self.err(f"{name}:{n}", f"expected 4 integers, got {text!r}")
                return
            x2, y2 = (c, d) if points else (a + c, b + d)
            if min(a, b) < 0 or max(a, x2) > W or max(b, y2) > H:
                self.err(f"{name}:{n}", f"{text} is outside the {W}x{H} canvas")

        while i < len(lines):
            n, line = i + 1, lines[i].strip()
            where = f"{name}:{n}"
            if not line or line.startswith("//"):
                i += 1
                continue
            if line.startswith("*"):
                word = line.split()
                if word[0] == "*if" or word[0] == "*elseif":
                    cond = [w for w in word[1:] if w != "not"]
                    if word[0] == "*if":
                        depth += 1
                    if len(cond) != 1 or cond[0] not in CONDITIONS:
                        self.err(where, f"unknown condition {line!r}")
                elif word[0] == "*end":
                    depth -= 1
                    if depth < 0:
                        self.err(where, "*end without *if")
                        depth = 0
                elif word[0] != "*else":
                    self.err(where, f"unknown directive {line!r}")
                i += 1
                continue
            if line not in ELEMENTS:
                self.err(where, f"unexpected line {line!r}")
                i += 1
                continue
            count = ELEMENTS[line]
            params = lines[i + 1:i + 1 + count]
            if len(params) < count or any(not p.strip() for p in params):
                self.err(where, f"{line} needs {count} non-blank parameter lines")
                i += 1 + count
                continue
            p = [s.strip() for s in params]
            if line in ("[rectangle]", "[frame]", "[line]"):
                box(n + 2, p[1], points=line == "[line]")
            elif line == "[image]":
                self.image(where, p[0])
                box(n + 2, p[1])
            elif line == "[albumart]":
                box(n + 1, p[0])
                if p[1] not in ("main", "next"):
                    self.warn(where, f"albumart type '{p[1]}' is not supported by format 2")
            elif line == "[label]":
                box(n + 1, p[0])
                flags = set(p[1].split(","))
                if not flags & {"left", "right", "centered"}:
                    self.err(where, f"label flags {p[1]!r} need left/right/centered")
                for field in unguarded_fields(p[2]):
                    self.warn(where, f"%{field}% outside $if() prints '?' when the tag is "
                                     f"missing; use $if(%{field}%,%{field}%,)")
                for tag in re.findall(r"\[(font-[\w-]+)\]", p[2]):
                    if tag not in fonts and tag not in BUILTIN_FONTS:
                        self.err(where, f"[{tag}] is not defined in skindef.txt")
            elif line in ("[position]", "[volume]"):
                box(n + 1, p[0])
                for img in p[1:]:
                    self.image(where, img)
                if line == "[volume]":
                    self.warn(where, "[volume] is a legacy element; verify on a device")
            elif line == "[button]":
                box(n + 1, p[0])
                if p[1] not in BUTTON_ACTIONS:
                    self.err(where, f"unknown button action '{p[1]}'")
                elif p[1] == "mute":
                    self.warn(where, "'mute' is a legacy action; verify on a device")
                for img in p[2:]:
                    self.image(where, img)
            i += 1 + count
        if depth:
            self.err(name, f"{depth} unclosed *if block(s)")

    def png_format(self, name):
        """Known-working skins only ship 8-bit RGBA PNGs without extra chunks;
        16-bit, greyscale or palette PNGs made the skin fail to load on Android."""
        data = (self.root / name).read_bytes()
        if data[:8] != b"\x89PNG\r\n\x1a\n":
            self.err(name, "not a PNG file")
            return
        depth, ctype = data[24], data[25]
        if (depth, ctype) != (8, 6):
            kind = {0: "greyscale", 2: "RGB", 3: "palette", 4: "greyscale+alpha", 6: "RGBA"}.get(ctype, "?")
            self.err(name, f"PNG is {depth}-bit {kind}; must be 8-bit RGBA (render with PNG32:)")
        i, extra = 8, set()
        while i + 8 <= len(data):
            n = int.from_bytes(data[i:i + 4], "big")
            ctype_name = data[i + 4:i + 8].decode("latin1")
            if ctype_name not in ("IHDR", "IDAT", "IEND"):
                extra.add(ctype_name)
            i += 12 + n
        if extra:
            self.warn(name, f"PNG has extra chunks {sorted(extra)}")

    def run(self):
        layouts, fonts = self.skindef()
        for W, H, name in layouts:
            self.layout(W, H, name, fonts)
        shipped = {p.name for p in self.root.iterdir() if IMG.search(p.name)}
        for name in sorted(n for n in shipped if n.lower().endswith(".png")):
            self.png_format(name)
        for unused in sorted(shipped - self.used_images):
            self.warn(unused, "image is never referenced")
        # collapse repeated warnings so the output stays readable
        seen: dict[str, int] = {}
        for w in self.warnings:
            msg = w.split(": ", 1)[1]
            seen[msg] = seen.get(msg, 0) + 1
        for msg, count in seen.items():
            print(f"warning: {msg}" + (f" (x{count})" if count > 1 else ""))
        for e in self.errors:
            print(f"error:   {e}")
        print(f"{len(layouts)} layouts, {len(self.used_images)} images referenced, "
              f"{len(self.errors)} errors, {len(self.warnings)} warnings")
        return not self.errors


if __name__ == "__main__":
    root = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).parent.parent / "src")
    sys.exit(0 if Lint(root).run() else 1)
