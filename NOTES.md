# foobar2000 mobile skins — research notes

Everything learned while building **Metro UI Reborn**: how `.fbskin` files are structured, the skin
definition, the layout language, how the original Metro UI (Dark) skin is built, and what was learned
by testing on real devices (an Android phone, an Android TV and an iPhone, Dec 2026).

> Legend: **[wiki]** = official Hydrogenaudio wiki (current format 2 spec),
> **[legacy]** = old Skin Designer docs (format 1), **[viewer]** = behaviour that the
> fb2km-skin-viewer author calibrated against real devices, **[observed]** = seen in
> real skin files (the original Metro UI, Reformation, and the official 2023 skins), **[device]** = seen on a real device
> while testing Metro UI Reborn. Section 9 tracks the support status of undocumented features.

---

## 1. Two container formats

| | Format 1 (legacy) | Format 2 (current) |
|---|---|---|
| Produced by | `Foobar2000MobileSkinDesigner.exe` (Windows) | Any zip tool |
| Container | Concatenated `DGC` records (proprietary) | **Renamed `.zip`**, entries *stored* (no compression) |
| Skin definition | `skindef.skindef` | `skindef.txt` (with `skin-format: 2`) |
| App support | All foobar2000 mobile versions | foobar2000 mobile **v1.5+** (late 2023) |
| Extras | — | Title formatting in labels, named fonts/colours, `-phone`/`-tablet`/`-tv` subskins, more `*if` conditions, `[infosource-*]` |

The original Metro UI (Dark) 1.6 is format 1. Reformation and Metro UI Reborn are format 2,
which every current app version supports.

### 1.1 Legacy `DGC` container layout [observed]

I reverse-engineered this from `Metro UI (Dark).fbskin`. The parse lands exactly on EOF with 249 entries.
It matches the viewer's description of format 1 as "a run of `DGC` records".

```
repeat until EOF:
  char[3]  "DGC"
  uint8    version         (0x08 in every record seen)
  uint32le name_length
  uint32le data_length
  char[name_length] file name   (ASCII, e.g. "skindef.skindef")
  byte[data_length] file data   (raw file bytes; PNGs as-is)
```

Quirks seen in Metro 1.6:
- Text files (`skindef.skindef`, layout `.txt`) are **UTF-16LE with BOM, CRLF** line endings.
- The designer writes each image referenced by **each** layout, so the same PNG appears up to
  8× (that's why the file is 1.9 MB). The last write wins on extract, and the copies are identical.
- `iconremove.png` is a zero-length entry. It was missing in the source folder.

Minimal extractor (Python, stdlib only):

```python
import struct, sys, os
data = open(sys.argv[1], 'rb').read(); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
pos = 0
while pos < len(data):
    assert data[pos:pos+3] == b'DGC'
    nlen, dlen = struct.unpack_from('<II', data, pos + 4)
    name = data[pos+12:pos+12+nlen].decode('latin1')
    open(os.path.join(out, os.path.basename(name)), 'wb').write(data[pos+12+nlen:pos+12+nlen+dlen])
    pos += 12 + nlen + dlen
```

(fb2km-skin-viewer's `fbsv --extract skin.fbskin [dir]` handles both formats too.)

### 1.2 Format 2 packaging [wiki][viewer][observed]

- A `.fbskin` is a zip renamed. Use **store mode (no compression)**; images are already compressed.
  The viewer *requires* stored entries. Both Reformation Dark and the official Black Skin 2023 are 100% `Stored`.
- One wrapper folder inside the zip is tolerated by the viewer. Flat is safest.
- Filenames are **case-sensitive**.
- Text encoding: the official 2023 skins use **UTF-16LE + BOM + CRLF**. Reformation uses
  **plain UTF-8 / ASCII**, and that works too. UTF-8 is easier to diff, and Metro UI Reborn uses it.
- We pack with `tools/pack.py` (Python `zipfile`, stored, zip version 2.0 headers, flat, `skindef.txt`
  first), which matches Reformation byte-for-byte in structure. Plain `zip -0 -X` should also work, but
  it was never tested on its own: our early `zip` builds failed for an unrelated reason (section 4.1).

---

## 2. Skin definition (`skindef.txt`)

Each line is `key: value`. Blank lines are ignored. [wiki]

### 2.1 General

```
skin-format: 2
name: Metro UI Reborn (Dark)
author: ...
version: 1.0
match-system-theme: black     # white | black | none — colours for non-skinned UI
```

### 2.2 Images (non-now-playing screens) [wiki][observed]

PNG or lossless WebP is preferred. JPEG/lossy WebP works but is discouraged. A missing image falls back
to the built-in Black/White skin.

| Key | Used for |
|---|---|
| `defaultart` | Placeholder art when stopped / no art |
| `iconplay`, `iconpause` | Track-list now-playing indicator |
| `iconmenu`, `iconlist`, `iconspeaker`, `iconsliders`, `iconadd`, `iconremove` | Toolbar icons |
| `iconfolder` | Generic folder in browser |
| `iconfolder-<kind>` | `album all artist bits chorus compilation composer genre instrument orchestra period playlist rating style title type year upnp shuffle` |

Legacy docs say track-list icons should be ≥400×400 with alpha. Metro 1.6 uses 500×500 transport
icons and 235×235 folder icons.

### 2.3 Colours and fonts [wiki][viewer]

- Colour: `R,G,B` (0–255). Font: `R,G,B` optionally `;bold` or `;italic`.
- The face and size are not configurable. Size comes from label height, and the app renders Roboto-like system type.

| Key | Meaning |
|---|---|
| `backgroundcol` | Background of browse/playlist pages (and default canvas colour) |
| `highlightcol` | Accent/selection colour (format 2) |
| `genericfont` | Default text colour, also the fallback for labels with no font tag |
| `artistfont`, `titlefont`, `albumfont` | List/browse text styles |
| `font-<name>` | Any number of custom named fonts, used in labels as `[font-<name>]` |
| `color-<name>` | Named colour, used as `[color-<name>]` in labels or a bare `<name>` in element colour lines [viewer] |

Name resolution [viewer]: `[font-artist]` finds `font-artist` first, then falls back to
`artistfont`. In element colour lines a bare name resolves as `name`, then `namecol`, then `namefont`,
so `background` → `backgroundcol` (the official skins use `[rectangle]` + `background`). An **unknown
name silently becomes `backgroundcol`**, so be careful.

### 2.4 Subskin declarations [wiki]

```
skin: WWWxHHH[-phone|-tablet|-tv] filename.txt
```

- `WWWxHHH` is the **virtual canvas** for that layout. Every coordinate in the file must lie within
  `(0,0)–(WWW,HHH)`. The whole canvas is scaled to the screen.
- The class suffix defaults to `phone`.
- Selection: the app first looks at subskins of the device's class and picks the closest **aspect
  ratio**. If none match, it tries other classes (TV → tablet → phone).
- Orientation is implied by W>H vs H>W. Provide both if the app can rotate.
- **The app matches its drawing area, not the whole screen, and stretches to fit.** On an iPhone the
  area seems to exclude the status bar and the home-indicator bar (390×763 pt ≈ 0.511 instead of
  390×844 ≈ 0.462). The closest canvas is then scaled to that area, apparently unevenly. Our 19.5:9
  canvas came out squashed about 10% vertically: square shuffle/repeat tiles looked flattened in
  portrait [device, iOS Dec 2026: confirmed, since adding a matching canvas fixed it]. Reformation's "notHSB" canvases
  (1125×1930, 1125×2166) exist for exactly this. Metro UI Reborn adds 2250×4332 (= 1125×2166).
- Canvas sizes are free: only the **ratio** matters for selection, and the size sets the coordinate
  units. Keeping one dimension fixed across related layouts (portrait width 2250, landscape height
  2250) means element sizes stay the same, and only the extra space needs distributing.
- The class suffix goes on the size, not the file name: `skin: 4000x2250-tv landscape-16-9-tv-4000x2250.txt`.
  A phone layout and a TV layout can share a ratio.

Two declaration strategies seen:

| Skin | Canvas strategy |
|---|---|
| Metro 1.6 / Black Skin 2023 (legacy) | 8 layouts, long side fixed at **4000**: 16:9, 16:10, 3:2, 4:3 in each orientation |
| Reformation (format 2) | Short side fixed at **1125** (iPhone pt×3), many modern ratios 9:16 to 9:23, plus 12:16/12:18 `-tablet`, plus "notHSB" variants (`1125x1930`, `1125x2166`) that seem to target screens where the home/status bar area is excluded |

Metro UI Reborn uses the legacy set plus derived 19.5:9, 20:9 and 21:9 canvases and a `-tv` 16:9
layout (section 5.1).

---

## 3. Layout language (subskin `.txt` files)

### 3.1 General syntax

- Each element starts with a header line like `[label]`, followed by a **fixed number of
  parameter lines** (the parser reads by line count, so do not insert blank lines inside an element).
- Blank lines between elements are fine.
- `//` starts a comment line, and trailing `// ...` on parameter lines is tolerated [viewer][observed].
- Elements paint in file order, so later elements draw on top (painter's algorithm).
- Box is always `left,top,width,height` in virtual canvas units. The exception is `[line]`, which takes two points.
- If the layout doesn't cover the canvas, `backgroundcol` shows through [viewer].

### 3.2 Elements

#### `[rectangle]` — filled box
```
[rectangle]
<colour: R,G,B | named colour e.g. background>
x,y,w,h
```

#### `[image]` — static picture (PNG with alpha / JPEG / WebP)
```
[image]
file.png
x,y,w,h
```
The image is scaled to the box. Design images at the canvas resolution.

#### `[albumart]`
```
[albumart]
x,y,w,h
main | next
```
- `main` = current track and `next` = next track [wiki].
- Legacy also had `mainback` (zoomed, desaturated, dimmed backdrop) and `mainmirrored` (fading
  reflection, ~⅓ height of main). **According to the viewer, the 2.x app drops these.** Don't rely on them.
- The viewer says art fills the box width at its own aspect ratio and is squeezed only if too tall.
- With nothing playing, an unconditional `[albumart] main` shows the skin's `defaultart` [device].
  Reformation instead draws an `[image]` in the `*else` branch; either works.
- A live stream can send its **own artwork**, which the app shows in the `main` box. Seen as a black
  "record" image that looked like a built-in placeholder but came from the stream [device].
- **Selecting the art opens the app's cover menu** ("Show front cover full-size", plus a choice of
  cover such as "Front Cover"): tap on a phone, or remote OK on Android TV [device]. Works in format 2
  skins; nothing in the layout is needed for it.

#### `[label]` — text
```
[label]
x,y,w,h
<flags>            left | centered | right  [,noreducesize]
<content>          one line: literal text, tags, title formatting
```
- **Font size is derived from box height.** The viewer calibrates the glyph size to about 0.81 × h.
- If the text is too wide, it shrinks down to ~50% (legacy docs) / ~0.52 × h (viewer). After that it's
  truncated with `..`. `noreducesize` disables shrinking: the text keeps one size and is cut with `..`
  [device].
- **Shrinking makes sizes jump.** When a label's text changes length (a stream's long station name
  replaced by a short song title), the font visibly grows [device]. A shorter box keeps the starting
  size small, so the jump is smaller. `noreducesize` removes it, at the cost of truncation.
- Default colour: `genericfont` (format 2), black (legacy).
- Labels are always one line.

#### `[button]`
```
[button]
x,y,w,h
<action>
<image>          state 1, resting
<image-hot>      state 1, pressed
<image2>         state 2 ("alternate"), resting
<image2-hot>     state 2, pressed
```
- Actions [wiki]: `playnpause play pause stop skipnext skipback menu repeat shuffle onetrack stopaftercurrent`.
  Legacy also had `mute`. It isn't in the format 2 wiki but **works** in format 2 skins
  (device-tested on Android, Dec 2026). See 4.1.
- State 2 is the alternate image. For `playnpause` it is the *pause* glyph shown while playing.
  For toggles (`shuffle`, `repeat`), **off** goes in images 1–2 and **on** in images 3–4 [device:
  Metro UI Reborn's slate "on" tile shows when shuffle/repeat is enabled]. Reformation's file names
  (`-dis` then `-off`) are just its naming.
- `-hot` is shown while the finger is down, and the action fires on release. Long-pressing `playnpause` (0.6 s) stops [viewer].
- Only the first image is required. The others fall back to it [viewer].
- **Invisible hit zones:** a button with a fully transparent PNG works as a tap target.
  Reformation puts a transparent `menu` button over the whole metadata block.
- Legacy `mute` accepted `img;img2bar;img1bar` for volume-level variants.

#### `[position]` — seek bar
```
[position]
x,y,w,h
knob.png           marker
inactive.png       track to the RIGHT of the knob (required)
active.png         progress to the LEFT of the knob (optional)
```
Keep the box finger-height and use transparent padding in the PNGs to make the bar look thin
(legacy tip). Metro uses a 136×250 knob and a 2150×250 bar.
On Android TV the **focus ring outlines the whole box**, so anything drawn inside the box's transparent
padding (Metro put the times there) looks part of the control. Keep labels outside it [device].

#### `[volume]` (legacy) — volume slider
Same 3 images as `[position]`. Metro 1.6 uses it in landscape. It isn't in the format 2 wiki, but
**it works in format 2 skins on Android** (device-tested Dec 2026: the slider renders and changes
the volume). The fb2km-skin-viewer also renders it.

#### `[frame]`, `[line]` (legacy)
```
[frame]            [line]
R,G,B              R,G,B
x,y,w,h            x1,y1,x2,y2
```
A 1-pixel outline / 1-pixel line. "1 pixel" is device pixels, so it's very thin on high-DPI screens.
A thin `[rectangle]` is more predictable.

### 3.3 Conditionals

```
*if <cond>
...
*elseif <cond>
...
*else
...
*end
```
- Conditions [wiki]: `playing` (true when paused too), `paused`, `next` (a next track exists; seen
  when playing a track that isn't the last in its playlist [device]),
  `classical` (track looks classical, i.e. has a composer, so it gets the composer-first layout), `radio`, `seekable`.
- Negate with `not`: `*if not radio`.
- Conditionals nest. Reformation nests `*if playing` → `*if radio` / `*if seekable`.
- `seekable` is false when stopped, too. Test it inside `*if playing`, or a stopped screen takes the
  "live stream" branch.
- There is **no condition for tags** (album present, etc.) and **none for the system theme**.

### 3.4 Label content

**Style tags** (in-line, apply to the text after them):

| Tag | Effect |
|---|---|
| `[b]` … `[-b]` | bold on/off (viewer: medium weight) |
| `[i]` … `[-i]` | italic on/off |
| `[rgb-R-G-B]` | colour. Legacy/observed syntax uses **dashes**; the wiki writes `[rgb-R,G,B]` |
| `[color-name]` | named colour from skindef |
| `[font-name]` | named font (colour + bold/italic). It **replaces** the current b/i state |

**Info source** (format 2) changes which track later fields read:
`[infosource-nowplaying]`, `[infosource-nextplaying]`, `[infosource-nowplaying-static]`
(radio: `%title%` = station name instead of the dynamic stream title).

**Legacy value tags** (still work) [legacy][viewer][observed]:
`[title] [artist] [album] [album artist] [albumartist] [artistmulti] [album artist multi]
[composer] [conductor] [genre] [year] [date] [tracknumber] [codec] [codeclong] [bitrate]
[channels] [samplerate] [filesize] [length] [currentposition] [remaining] [volumelbl]
[nexttitle] [nextartist] [nextalbum] [streamtitle]`.
- `[bitrate]` includes " kbps", but `%bitrate%` is a bare number [viewer].
- `[title]` shows `< not playing >` when nothing is loaded [viewer].
- `[system_time]`, `[system_time_seconds]` were added in app v2.25 [wiki].

**Title formatting** (format 2): desktop foobar2000 syntax, `%field%` and `$func()`, `[...]`
conditional sections, `'quoting'`, `$puts/$get`. Examples from Reformation:
`$upper(%__codec%)`, `%__bitrate%`, `%__bitspersample%`, `%samplerate%`, `%channels%`,
`%__encoding%`, `$if3(...)`, `$strchr`, `$iflonger`, `$char(9679)`. That's enough to strip
"(feat. …)" from titles, build "24/96 kHz" strings, and so on. Avoid `[`…`]` conditional sections that look
like tags.
- In `$if(cond,then,else)` a condition made of several fields (`$if(%genre%%date%,…)`) is true when
  **any** of them exists (desktop rule). Metro UI Reborn's collapsing rows rely on it.
- Skin tags (`[font-*]`, `[infosource-*]`) are split out before title formatting, so they can't sit
  inside a `$if` branch. One label has one style and (probably) one info source, decided by its
  leading tags.

---

## 4. Rendering and design gotchas

- **Coordinates are virtual.** The canvas is scaled uniformly to the screen, so pick canvas sizes that
  match real aspect ratios or the layout gets letterboxed or stretched.
- **Alpha edge bleeding** [legacy]: downscaled PNGs with soft alpha edges can fringe. Prefer hard
  edges, or design on the actual background colour. Metro's flat style suits hard edges.
- **Image resolution:** design at canvas scale. A 500×500 icon drawn in a 250-unit box on a 4000-unit
  canvas is plenty. A 1125-wide canvas maps roughly 1:1 to iPhone pixels.
- **Status bar / home indicator:** on iOS the app draws in the area *between* the status bar and the
  home-indicator bar, and picks and stretches the closest canvas to that area (section 2.4). Provide
  a canvas for that area (Reformation's "notHSB", our 2250×4332). On full-screen tall canvases, keep
  about 4% clear at the bottom anyway.
- Label boxes set font size, so **give metadata labels consistent heights** for typographic rhythm.
- An unknown colour name falls back to `backgroundcol`, so text drawn with it is invisible on the background.
- An element with a malformed box is dropped entirely [viewer].
- Only the Now Playing screen is fully skinnable. Browse/playlist/settings get only colours, icons, and fonts.
- **Android TV** [device]: with no `-tv` subskins, the TV uses the closest landscape layout (16:9).
  Navigation is by remote: a focus ring (square) moves between buttons, sliders and the album art, and
  OK activates the focused element. The ring is drawn around each element's full box.
- **Colours can't follow the system theme.** PNG colours are fixed, the skindef has one set of colours,
  and `*if` can't test the theme. Ship separate Dark/Light skins (section 5.4).

---

### 4.1 Learned on a real device (Android phone, Android TV and iPhone, Dec 2026)

v1.2 was checked on all three and works as designed.

- **PNGs must be 8-bit RGBA (colour type 6).** Our first builds had a mix of 16-bit RGBA,
  16-bit grey+alpha and 4-bit greyscale PNGs, which ImageMagick picks automatically. The app listed
  the skin but **silently fell back to the Black skin** when it was selected. Re-rendering everything
  as `PNG32:` with `-strip` (only `IHDR/IDAT/IEND`, like Reformation and the official skins) fixed it.
  `tools/lint.py` now rejects any other PNG format.
- **A skin that fails to load gives no error.** The app just shows the built-in Black skin, so
  feedback can be about the wrong skin. Give test builds distinct `name:` values and bisect with
  several packages per device session. `tools/build.sh` had a `--tests` target for this; see its git
  history.
- **Missing tags print `?`.** A bare `%album%` shows `?` when the tag is missing, and `$year()` of a
  missing `%date%` shows `0000` (seen as `?0000` for `%genre%$year(%date%)`). Wrap optional
  fields: `$if(%album%,%album%,)`. `[...]` sections aren't an option because the skin reads
  brackets as its own tags. `%title%` falls back to the file name. `tools/lint.py` warns on
  unguarded fields.
- **The legacy `[volume]` slider works** in format 2 even though the wiki doesn't document it
  (test build G loaded, and the slider rendered and worked).
- **The legacy `mute` button also works** in the same test: the speaker icon left of the slider
  toggles mute, with image 3/4 (muted speaker) as its second state.
- Extra non-skin files such as `LICENSE.txt` were never isolated, because the PNG problem masked every
  test. The release package leaves them out.
- **Live streams have two info sets.** The static set (stream headers: station name as `%title%`, genre,
  codec, bitrate) shows first. When the stream sends a now-playing `Artist - Title`, the dynamic set
  takes over: `%title%`/`%artist%` become the song and `%genre%` goes empty. Labels that read
  `[infosource-nowplaying-static]` keep showing the station and genre (verified on device). Until the
  first song title arrives, both sets show the station name, so title and station briefly duplicate.
  That's expected and short-lived.
- **Squashed square icons mean the canvas is being stretched.** On iOS, portrait shuffle/repeat tiles
  looked flattened although they're square in the layout: the app had fitted our 19.5:9 canvas into
  its shorter drawing area. Adding a canvas with that area's ratio (2250×4332) fixed it. Square and
  round elements are the giveaway; text and rectangles hide it.
- **Android TV does use `-tv` subskins**, so a TV layout can differ from the phone 16:9 one. A
  marker label proved it after a 1.2× text change was too subtle to notice.
- **Size changes must suit the viewing distance.** +20% text was invisible on a TV across a room. +40%
  rows looked too big, while +40% times and LIVE looked right: different elements need different
  scales.
- **Image padding is part of the spacing.** The volume bar looked far from its mute button mostly
  because of transparent end padding inside the PNG (40 px of 600), not the layout gap.

## 5. Metro UI Reborn design

Dark and Light skins built from one source. Generated by `tools/gen_layouts.py` (geometry and rows)
and `tools/palette.py` (colours); never edit `src/` by hand.

### 5.1 Layout

Sixteen layouts:
- **Base (hand-measured, from Metro UI):** landscape and portrait 16:9, 16:10, 3:2 and 4:3, with the long
  side at 4000 units.
- **Tall phones:** portrait 9:19.5 / 9:20 / 9:21 (2250 × 4875 / 5000 / 5250), the **iPhone app area**
  9:17.3 (2250 × 4332, Reformation's notHSB 1125 × 2166), and landscape 19.5:9 / 20:9 / 21:9
  (4875 / 5000 / 5250 × 2250) derived from landscape 16:9 (`derive_landscape()`).
  - Portrait keeps the width, so the art stays a full-width square. All portraits share
    `plan_portrait()` (section 5.3). (An earlier version derived tall portraits from 9:16 with
    gaps × f and sizes × √f.)
  - Landscape keeps the height. Horizontal positions and stretchable widths (rows, seek bar, volume
    slider) scale with the width. The art and buttons keep their size, centred where 16:9 puts them.
- **Android TV:** `landscape-16-9-tv-4000x2250.txt`, declared `4000x2250-tv`. Track rows and "Next:"
  are 1.2× larger, with 1.1× row spacing. The times and "● LIVE" are 1.4×, and the controls sit lower to
  clear them. **Android TV does pick `-tv` subskins** (device-tested with a marker). 1.4× rows were
  tried and looked too big; 1.4× times and LIVE read well.

- **Landscape:** album art on the left. Track rows and the "Next:" row on the right. A full-width
  control bar along the bottom: the seek bar, elapsed/length below it, then mute + volume slider (left),
  skip back / play-pause / skip next (centre), and shuffle, repeat and menu as one evenly spaced
  group (right, ending flush with the seek bar).
- **Portrait** (redesigned after testing on iOS, Dec 2026): album art on top, then a stack laid out by
  `plan_portrait()`: seek bar and times · track rows (**centred**, larger than landscape: title 148,
  detail 113) · "Next:" · mute + volume slider (inset 150 from each side) · skip back / play-pause /
  skip next · shuffle / repeat / menu in the same three columns, the same size as the skip buttons.

  | Portrait | "Next:" | Skip / toggles / play |
  |---|---|---|
  | 9:17.3 (iPhone app area) | ✅ | 200 / 200 / 240 |
  | 19.5:9 | ✅ | 265 / 265 / 318 |
  | 20:9 | ✅ | 293 / 293 / 351 |
  | 21:9 | ✅ | 302 / 302 / 362 |
  | 9:16, 10:16, 2:3, 3:4 | — | 175 / 175 / 210 |

  The two button rows, not the text size, decide whether "Next:" fits: the short portraits are about
  340 units short either way.
- **Live streams** (`*if playing` → `*if not seekable`): the seek bar becomes a static line, with the
  elapsed listening time on the left and **● LIVE** on the right.

### 5.2 Track rows

Left-aligned rows, defined by `PORTRAIT_ROWS` / `LANDSCAPE_ROWS`:

| | Row 1 | Row 2 | Row 3 | Row 4 | Row 5 |
|---|---|---|---|---|---|
| Music | title | artist | album | genre · year | codec · bitrate |
| Classical | title | artist · composer | album | codec · bitrate | |
| Live stream | song title | artist | station | genre | codec · bitrate |

- The title uses the title colour; every other row uses one detail grey at one height. The title row
  is only a little taller, so text rarely needs to shrink. A `noreducesize` title was tried and
  dropped, because a fixed size cut long titles off with `..`.
- **Empty rows close up** for music and classical. `*if` can't test tags, so each row is title
  formatting that prints the k-th item whose fields exist (`nth_present()`). Style tags can't sit
  inside `$if`, so these rows share one plain style.
- **Stream rows don't close up**, because they mix info sets: station and genre come from
  `[infosource-nowplaying-static]` (so they stay put), while song, artist and codec are dynamic. One
  label can't switch info set inside `$if`.
- The "Live stream" text was left out of the codec row, since ● LIVE already shows by the seek bar.

### 5.3 Spacing rules

Each rule is enforced by an assertion in `gen_layouts.py`, so a spacing tweak that breaks it fails
the build. The rules apply to derived and TV layouts too.

- **Times sit below the seek bar's box** (`SEEK_H` + `TIMES_GAP`), outside the TV focus ring.
- **Controls sit at least 80 units below the times**, and the play button stays on screen.
- **Track rows end at least 40 units above "Next:"** (landscape) or above "Next:" / the transport row
  (portrait).
- The landscape top padding above the rows is 1.5× Metro's original. On 16:9, "Next:" sits about
  halfway between the last row and the control bar.
- **Portrait home-indicator margin:** on full-screen tall canvases (H/W ≥ 2, i.e. 19.5:9 and up), the
  bottom button row ends at least 4.1% of the height above the edge (200 units on 19.5:9). The
  notHSB canvas (2250×4332) already excludes the bar and keeps the normal margin.
- **Portrait gaps** (`MIN_GAPS` + `GAP_WEIGHTS`): at least 60 between "Next:" and the volume row (so it
  doesn't crowd "Next:"), 10 between the volume row and the transport (the buttons sit with the
  slider), 25 elsewhere. Spare height is shared by weight, mostly to "Next:" → volume.
- **Fitting order:** full size → keep "Next:" with buttons down to 80% → the same at base size → drop
  "Next:" with buttons down to 70%. Without "Next:", the gap above the volume row drops to 25 (its 60
  minimum only exists to keep it off "Next:").
- **Portrait buttons:** shuffle, repeat and menu are the same size as skip back / skip next (play is
  larger). Their icons fill more of their box than the transport icons, a tuning made for landscape.
- The volume bar images have 15 px of end padding (of 600), and the mute button sits 20 units from the
  slider box, so the bar visibly starts right after the speaker icon.

### 5.4 Colours and themes

A skin can't switch themes by itself: `*if` has no theme condition, the skindef holds one set of
colours, and PNGs have fixed colours. `match-system-theme` only affects the parts of the app the skin
doesn't draw. So there are **two skins from one source**. `tools/palette.py` holds both palettes and
checks WCAG contrast (4.5:1 for text, 3:1 for icons and large text) before every build.

| | Dark | Light |
|---|---|---|
| Background / art area / control bar | 23 / 15 / 25 | 243 / 250 / 232 |
| Title / detail text | 235 / 150 | 20 / 100 |
| Buttons at rest / pressed | 204 / 255 | 70 / 0 |
| Toggle-on and no-art tile | 64,67,71 with a white icon | 120,126,133 with a white icon |
| `match-system-theme` | black | white |

The buttons and both sliders share one set of greys: the volume knob and level use the resting
button grey, and the volume track uses the seek track grey. Dark keeps Metro UI's original dark
greys.

## 6. Tooling and development workflow

### 6.1 Pipeline (see README for commands)

`tools/palette.py` (colours + contrast check) → `tools/render_assets.sh` (PNGs from Fluent SVGs) →
`tools/gen_layouts.py` (8 layouts + skindef.txt, with build-time spacing guards) → `tools/lint.py` →
`tools/pack.py`. `tools/build.sh` runs it all for both palettes, then `tools/screenshots.sh` refreshes the
README screenshots (skipped without ImageMagick). Never edit files under `src/` by hand.
Commit the screenshots along with any UI change: they only change when the rendered UI does.

`tools/lint.py` checks: skindef syntax and referenced images (exact, case-sensitive names), element
line counts, boxes inside the canvas, balanced `*if`/`*end`, known conditions and button actions,
defined `[font-*]` tags, unguarded `%fields%` (which print `?`), and that every PNG is 8-bit RGBA.

`tools/preview.py` draws a layout to PNG with ImageMagick and Roboto. It models `*if` branches, label
shrinking, `noreducesize`, missing fields printing `?`, and the static/dynamic stream info sets. It
does **not** reproduce exact device text metrics, art scaling, or focus/touch behaviour. Use it for
geometry and colours, and use a device (or fb2km-skin-viewer on Windows) for the rest.

### 6.2 Testing on a device

- A broken skin silently becomes the Black skin, so **give every test build a distinct `name:`** and
  check which skin is actually on screen before judging a layout.
- **Bisect in one session:** build several variants that each remove one suspect, and install them all.
- **Label guesses:** when testing unknown skindef keys, point each one at an image showing its own key
  name, so the screen tells you which key worked.
- **Mark the thing you're testing.** To check which of two similar layouts a device uses, add an
  unmistakable label (e.g. "TV LAYOUT") to one of them. "It looked the same" can mean "not used" or
  "too subtle to notice".
- **Measure before trading something away.** Add up the heights before offering a trade-off (for
  example, a smaller font for "Next:"). Here it showed the font was about a tenth of the problem.
- **Prove refactors are neutral:** save the old output and compare layouts and PNGs file by file
  (`magick compare -metric AE`) before and after. When generalising the generator (for example, making
  sizes parameters), default every new parameter to the old constant, so existing layouts stay
  byte-identical and only new layouts use the new knobs.
- **Derive layouts, don't hand-measure them.** New shapes are computed from a tested base layout. The
  "gaps × f, sizes × √f" rule (section 5.1) guarantees no new overlaps, and the build-time spacing
  checks catch anything else.
- Turn every device finding into a lint rule or a generator assertion so it can't regress.

### 6.3 Tool gotchas

- **ImageMagick picks PNG formats per image** (16-bit for SVGs, greyscale or 4-bit for flat shapes).
  Always write `PNG32:out.png` with `-strip`. `-define png:exclude-chunks=all` together with `PNG32:`
  prints "Cannot write image with defined png:bit-depth" warnings; `-strip` alone is enough.
- **`-strip` doesn't remove `tIME` from a modified PNG.** Re-saving a PNG adds a timestamp chunk, so
  identical images differ byte-for-byte on every run. Add `-define png:exclude-chunk=tIME,date` for
  reproducible output (as `tools/screenshots.sh` does). Unlike `exclude-chunks=all`, it gives no
  warning with `PNG32:`.
- **SVG rasterising:** set `-density` from the target size (72 × px / 24 for a 24-unit icon) so
  small SVGs aren't upscaled blurry.
- **Fluent icon sizes vary per icon.** Check that the size you want exists (e.g. `CD` is 16 px only).
  GitHub's anonymous API allows 60 requests/hour; probe raw file URLs instead when it runs out.
- **macOS ignores filename case**, so `Menu.png` "exists" when the file is `menu.png`, but Android is
  case-sensitive. Compare against exact directory listings (lint does).
- **BSD `sed` on macOS** lacks GNU extensions like `0,/re/`. Use Python for non-trivial edits.
- **Windows (Git Bash):** written for, but not yet tested on a Windows machine.
  - `python3` often isn't a real command (or is a Microsoft Store placeholder), so the scripts probe
    `python3` then `python` (or use `$PYTHON`).
  - Python writes `\r\n` to stdout and text files on Windows. `palette.py --shell` forces `\n`
    (otherwise bash `eval` gets colour values ending in `\r`), and `gen_layouts.py` writes LF.
  - Git for Windows may convert checkouts to CRLF, which breaks bash scripts (`$'\r': command not
    found`). `.gitattributes` forces LF and marks PNG/fbskin as binary.
  - Ubuntu/WSL's `imagemagick` is version 6 (no `magick`); use Git Bash with the Windows ImageMagick 7
    installer instead.
- **Integer coordinates only.** Python's `//` on floats returns a float (`2640.0`), which isn't a valid
  coordinate; lint caught it. When a scale factor is solved to fit exactly, floor it (to 1%) so
  rounding each element up can't overflow the space.

---

## 7. Provenance and licensing

### Metro UI — BkunS / davidsunsbk
- `skindef` author is **BkunS**. The original threads on the (now offline) foobar2000 mobile
  forum were posted by **davidsunsbk**:
  - #495 "Skin: Metro UI (Dark Theme)", 4 Dec 2016: "the first skin I've ever made". The author says
    the icons were replaced "with the ones designed for Windows 10". It was later updated for app v1.0.55.
  - #501 "Skin: Metro UI (Light Theme)", 14 Dec 2016.
  - #595 "Skins: Metro UI 2.0 (both light and dark themes)", 26 Dec 2016: "to look more like
    Windows 10 Groove".
- **No licence was ever stated.** The closest thing is post #10 in thread #495 (20 Aug 2017), where the
  author shared the 1.0 raw files on request and wrote: *"Feel free to share your modification
  version as well."* That is informal permission to modify and share. It is **not** a licence, and it
  doesn't let us relicense their work.
- GitHub has a user `BkunS` (created 2015, 19 repos, all web/dev projects, no skins). **It is not
  confirmed to be the same person.**
- Later re-uploads (Hydrogenaudio topics 120083 and 120199, topklc/fbksin, lexterror/AlienCat) are
  preservation mirrors with no licence. Their uploaders say they aren't the author.
- **Icon caveat:** the icons are described as Windows 10 designs, likely traced from Microsoft's
  Segoe MDL2 Assets glyphs. Microsoft's font licence doesn't allow redistributing those as artwork,
  so we don't ship them. **Done:** Metro UI Reborn uses Microsoft Fluent UI System Icons (MIT) and
  redrawn shapes; no artwork from the original skin is included.

### Reformation / Reformation Onyx — "Claude x rxtx"
- `skindef` author: `Claude x rxtx`, v1.0, format 2. The name suggests rxtx made it with
  Claude. The only public copy found is `topklc/fbksin`, uploaded 3 Aug 2026.
- No forum thread, repo or licence found. The GitHub user `rxtx` belongs to the RXTX Java
  serial-port library and is almost certainly unrelated.
- We use Reformation **only as a reference** for what radio/live-stream information to show. We'll
  rewrite any title-formatting we take from it ourselves rather than copy it.

### Licence for this project
- Copyright © 2026 **William Grant** (GitHub: yougotwill). The skindef `author:` line reads
  "William Grant (yougotwill), based on Metro UI by BkunS".
- **CC BY-SA 4.0** (`LICENSE`) for everything created for Metro UI Reborn: layouts, title
  formatting, rendered artwork and docs. Bundled Fluent icons stay MIT (`THIRD-PARTY-NOTICES.md`).
- Metro UI Reborn began as a port of BkunS's unlicensed Metro UI and keeps its dark palette. That
  origin is credited in the README and THIRD-PARTY-NOTICES, and the licence covers only our own work.
  No artwork from the original is included: the Microsoft-derived icons were replaced with Fluent icons.

### Origins: Metro UI (Dark) 1.6 by BkunS

Metro UI Reborn started as a format 2 port of this skin. Format 1, 8 layouts (4000-unit long side).

**Palette**

| Role | RGB |
|---|---|
| `backgroundcol` | 23,23,23 |
| Art area / top block | 15,15,15 |
| Control panel block | 25,25,25 |
| Title text | 235,235,235 |
| Artist text | 204,204,204 (skindef `artistfont` 200) |
| Album / meta (italic) | 153,153,153 |
| Composer / "Not Playing" | 128,128,128 |
| `genericfont` | 165,165,165 |
| `titlefont` | 225,225,225 |

**Portrait 9:16 (2250×4000) structure:**
1. Square full-width album art at the top (0,0,2250,2250).
2. Panel rectangle below (25,25,25).
3. Full-width seek bar just under the art, with elapsed time left and length right.
4. Centred title / artist / album stack. `*if classical` adds an italic composer line on top.
5. `*if next`: small 200×200 next-track art + "Next: title - artist" label.
6. Transport row: skipback, playnpause (larger), skipnext, menu.

**Landscape 16:9 (4000×2250):** art on the left (1250²), metadata on the right, and a bottom
control strip with mute button, `[volume]` slider, transport, shuffle, repeat, and menu.

**Assets:** 500×500 transport icons with `-h` pressed variants. Folder icons are 235×235.
`noart.png` is 1397². Position images are named by size (`position-2150-250.png`,
`position-3850-250.png`), with matching volume images.

**Community "Metro UI (Dark) - 2.0"** (in the topklc/fbksin mirror, still format 1) changes:
- A black header band with a bold "NOW PLAYING" / "NOT PLAYING" label.
- **Left-aligned** metadata, with artist and album merged: `[artist] · [i][album]`.
- The seek bar moved down next to the controls, with times flanking it.
- New icon set (`*New.png`), and shuffle/repeat added to the portrait transport row.

Metro UI Reborn's left-aligned rows follow the same idea, closer to the Windows Phone "Metro" look.

## 8. Icons: Fluent UI System Icons

Source: https://github.com/microsoft/fluentui-system-icons (MIT, © Microsoft). Icons ship as SVG in
`assets/<Name>/SVG/ic_fluent_<name>_<size>_<regular|filled>.svg`.
- **Don't confuse it with the *Segoe Fluent Icons* font.** That font ships with Windows 11 and has a
  restrictive licence. Only the GitHub icon repo is MIT.
- **Licence obligation:** MIT requires keeping Microsoft's copyright and permission notice. Ship a
  `THIRD-PARTY-NOTICES` file (in the repo and inside the `.fbskin`). MIT content inside a CC BY-SA
  work is fine.
- **Style vs. Metro (Segoe MDL2):** same subjects and the same outline look, but Fluent has round caps
  and joins, curved shuffle and repeat arrows, and fills more of its box. Metro is angular, with mitred
  corners and thinner strokes. Fluent reads as "Windows 11 Metro", which suits a "Reborn".
- **Pick one size for every icon.** Fluent stroke weight is designed per size, so mixing a 48 px
  and a 24 px source gives uneven line weights. **24** is the only size every candidate below has.
  Render with `magick -background none -density N in.svg -resize 500x500 out.png` after replacing
  `fill="#212121"` with the colour we want.
- **State rules:** every state uses the **Regular** glyph. Resting = the button grey, pressed = the
  pressed colour and slightly smaller, toggle on = an icon on a tile; the no-art tile uses the same
  tile colour (section 5.4). The volume slider uses the button greys
  (knob and level = resting icon grey, track = seek track grey). All colours live in
  `tools/palette.py` (Dark and Light). Glyph sizes are tuned in `tools/render_assets.sh` to match Metro's visual size. (`CD` only exists
  at 16 px, so no-art uses `Music Note 2`.)

| Skin image (original Metro UI name) | Fluent icon (24 regular) |
|---|---|
| play / pause | `Play` / `Pause` |
| skipprev / skipnext | `Previous` / `Next` |
| shuffle (off / on) | `Arrow Shuffle` (grey when off, on a tile when on) |
| repeat (off / on) | `Arrow Repeat All` (same). A button has only two states, so "repeat one" can't be shown |
| menu | `More Horizontal` |
| vol_high / vol_mute, iconspeaker | `Speaker 2` / `Speaker Mute` |
| iconadd / iconremove | `Add` / `Subtract` |
| iconsliders | `Options` |
| iconlist, Folder-Playlist | `Text Bullet List` |
| iconfolder | `Folder` |
| Folder-Album / -Compilation | `Album` / `Collections` |
| Folder-All | `Grid` |
| Folder-Artist | `Person` |
| Folder-Bits | `Data Bar Vertical` |
| Folder-Chorus / -Orchestra | `People Audience` / `People Community` |
| Folder-Composer | `Calligraphy Pen` |
| Folder-Genre / -Style / -Type | `Tag` / `Shapes` / `Document` (to be confirmed) |
| Folder-Instrument | `Guitar` |
| Folder-Period / -Year | `Hourglass` / `Calendar` |
| Folder-Rating | `Star` |
| Folder-Title | `Text T` |
| Folder-UPnP | `Server` |
| Folder-Shuffle | `Arrow Shuffle` |
| defaultart (no art) | `Music Note 2` on a flat tile |
| live-stream marker | not an icon: the text `$char(9679)  LIVE` (● LIVE) |

## 9. Undocumented features: support status in format 2

These come from the legacy format 1 Skin Designer docs or from real skins, and aren't in the
format 2 wiki page. Update the status as we test them on a device.

**Status:** ✅ Supported = seen working on a device · ⚠️ Loads = a skin using it loads, but we
haven't seen it render or act · ❓ Untested · ❌ Unsupported = seen failing or ignored.
**Evidence** should say what was seen, on which device, and when.

### Elements and element options

| Feature | Status | Evidence / notes |
|---|---|---|
| `[volume]` slider | ✅ | Metro UI Reborn test G, Android, Dec 2026: renders, changes volume |
| `[button]` action `mute` | ✅ | Same test: speaker icon toggles mute and shows the muted image |
| `[image]` | ⚠️ | Reformation uses it (stopped-state artwork) and loads on Android |
| `[frame]` (1 px outline) | ❓ | Legacy docs only |
| `[line]` (1 px line) | ❓ | Legacy docs only |
| `[albumart]` `mainback` (dimmed backdrop) | ❓ | Legacy docs. fb2km-skin-viewer says the 2.x app drops it |
| `[albumart]` `mainmirrored` (reflection) | ❓ | As above |
| `mute` 3-image volume levels (`img;img2bar;img1bar`) | ❓ | Legacy docs only |
| Label flag `noreducesize` | ✅ | Android TV, Dec 2026: title kept one size, long text cut with `..` |
| Selecting `[albumart] main` opens the cover menu | ✅ | Android TV remote OK, Black skin and Metro UI Reborn (format 2) |
| `defaultart` when stopped (unconditional `[albumart]`) | ✅ | Metro UI Reborn stopped screen shows its no-art tile |
| Toggle images: off = 1–2, on = 3–4 | ✅ | Metro UI Reborn shuffle/repeat on Android TV |

### Label tags

| Feature | Status | Evidence / notes |
|---|---|---|
| `[currentposition]`, `[length]` | ✅ | Seen in Metro UI Reborn on Android; also in the official Black Skin 2023 |
| `[title] [artist] [album] [composer]` | ✅ | Official Black Skin 2023 (the app's built-in default, seen on device) |
| `[codeclong] [bitrate]` | ✅ | Official Black Skin 2023 info line |
| `[nexttitle] [nextartist]` (with `*if next`) | ✅ | Metro UI Reborn "Next:" row on Android TV |
| `[remaining]` | ❓ | Legacy docs only |
| `[volumelbl]` | ❓ | Legacy docs only |
| `[genre] [year] [conductor]` | ❓ | Legacy docs. We use `%genre%`/`%date%` title formatting instead |
| `[album artist] [artistmulti] [album artist multi]` | ❓ | Legacy docs only |
| `[nextalbum]` | ❓ | Legacy docs only |
| `[rgb-R-G-B]` (dashes, legacy) vs `[rgb-R,G,B]` (wiki) | ❓ | Metro 1.6 used dashes. We use `[font-*]` instead |

### skindef keys and file conventions

| Feature | Status | Evidence / notes |
|---|---|---|
| `iconmenu iconlist iconspeaker iconsliders iconadd iconremove` | ⚠️ | In Reformation, Black Skin 2023 and ours; all load. Not yet checked on the browse screens |
| `color-<name>` declarations | ❓ | Only the fb2km-skin-viewer documents it. We use literal `R,G,B` |
| Short colour names in elements (`background` → `backgroundcol`) | ⚠️ | Official Black Skin 2023 uses `background` |
| `//` comment lines in layouts | ✅ | Ours, Reformation and Black Skin 2023 all use them and load |
| `//` comments in `skindef.txt` | ❓ | No known skin uses them. We avoid them |
| UTF-8 text files | ✅ | Ours and Reformation (UTF-8) load. The official skins use UTF-16LE + BOM, also fine |
| Canvas sizes other than 4000 on the long side | ✅ | iPhone, Dec 2026: Metro UI Reborn's 2250×4332 portrait is picked and fixes stretching; Reformation uses 1125-wide canvases |
| Canvas picked by the app's drawing area (not the full screen) | ✅ | iPhone: the area excludes the status and home-indicator bars; the closest canvas is stretched into it |
| `-tv` subskin chosen on Android TV | ✅ | Android TV, Dec 2026: TEST TV's `-tv` layout showed its "TV LAYOUT" marker |
| PNG formats other than 8-bit RGBA | ❌ | 16-bit / greyscale / 4-bit PNGs made the whole skin fall back to Black (section 4.1) |
| Extra non-skin files in the zip (`LICENSE.txt`) | ❓ | Never isolated (masked by the PNG problem) |

### Title formatting

| Feature | Status | Evidence / notes |
|---|---|---|
| Missing `%field%` prints `?` | ✅ (behaviour) | `?` for album, `?0000` for `%genre%$year(%date%)` on Android |
| `$if()`, `$year()` | ✅ | Metro UI Reborn genre/year line after the fix |
| `[...]` conditional sections | ❌ (by design) | The skin reads square brackets as its own tags. Use `$if()` |
| `[infosource-nowplaying-static]` | ✅ | Metro UI Reborn radio view, Android, Dec 2026: station name stays when song titles arrive |
| Static set includes `%genre%` | ✅ | Same test: "Station · Genre" shows and stays |
| `%__codec%`, `%__bitrate%` on streams | ✅ | Same test: "Live stream · AAC · 320 kbps" fills in |
| `$char()`, `$upper()` | ✅ | Same test: `$char(183)` (·) and `$char(9679)` (●) render |
| `*if seekable` / `*else` for live streams | ✅ | Same test: static line + "● LIVE" replaces the seek bar |
| Nested `$if` with multi-field conditions (collapsing rows) | ✅ | iOS, Dec 2026: with no artist or album, codec · bitrate moves up to the row under the title |
| Skin tags inside `$if` branches | ❓ | Assumed impossible (tags are parsed first); never tested |
| Switching `[infosource-*]` mid-label | ❓ | Never tested. We use one info source per label |
| `match-system-theme: white` restyles browse pages | ❓ | Light skin loads and works; browse pages not checked (Android TV has no light system theme) |

## References

- Hydrogenaudio wiki — foobar2000 Mobile: Skin file format (official format 2 spec, last edited 27 June 2026):
  https://wiki.hydrogenaudio.org/index.php?title=Foobar2000_Mobile:Skin_file_format
- Hydrogenaudio wiki — Example skins section:
  https://wiki.hydrogenaudio.org/index.php?title=Foobar2000_Mobile:Skin_file_format#Example_skins
- Official example skin — Black Skin 2023: https://www.foobar2000.org/downloads/Black%20Skin%202023.fbskin
- Official example skin — White Skin 2023: https://www.foobar2000.org/downloads/White%20Skin%202023.fbskin
- fb2km-skin-viewer (previewer; device-calibrated renderer, format 1 + 2 parser):
  https://github.com/JiayuYangX/fb2km-skin-viewer
  - README: https://raw.githubusercontent.com/JiayuYangX/fb2km-skin-viewer/master/README.md
  - Renderer/parser source: https://raw.githubusercontent.com/JiayuYangX/fb2km-skin-viewer/master/web/app.js
  - Title formatting subset: https://raw.githubusercontent.com/JiayuYangX/fb2km-skin-viewer/master/web/tf.js
  - Reference used for TF: https://github.com/ystreet/titleformat-rs
- anonyfoxp/Foobar2000_Skinning (mirror of the legacy Skin Designer guide; elements, labels, buttons, `[volume]`, `mainback`):
  https://github.com/anonyfoxp/Foobar2000_Skinning
  - README: https://raw.githubusercontent.com/anonyfoxp/Foobar2000_Skinning/master/README.md
  - Original forum thread (dead): http://forum.foobar2000.com/forum/showthread.php?114-Skinning/
  - Legacy Skin Designer (dead links, historical): http://mobile.foobar2000.com/install/Foobar2000MobileSkinDesigner.exe,
    http://mobile.foobar2000.com/install/SpoonTestSkin.zip, http://mobile.foobar2000.com/install/BlankSkin.zip
- topklc/fbksin (collection of community `.fbskin` files, incl. Metro UI (Dark) - 2.0, Reformation, Material, Apple, NewMoon):
  https://github.com/topklc/fbksin
  - Metro UI (Dark) - 2.0: https://raw.githubusercontent.com/topklc/fbksin/main/Metro%20UI%20(Dark)%20-%202.0.fbskin
- Original Metro UI threads by davidsunsbk (old foobar2000 mobile forum, Wayback Machine):
  - Dark Theme (#495): https://web.archive.org/web/2018/http://forum.foobar2000.com/forum/showthread.php?495-Skin-Metro-UI-(Dark-Theme)
  - Dark Theme page 2: https://web.archive.org/web/2020/http://forum.foobar2000.com/forum/showthread.php?495-Skin-Metro-UI-(Dark-Theme)/page2
  - Light Theme (#501): https://web.archive.org/web/2019/http://forum.foobar2000.com/forum/showthread.php?501-Skin-Metro-UI-(Light-Theme)
  - Metro UI 2.0 (#595): https://web.archive.org/web/2019/http://forum.foobar2000.com/forum/showthread.php?595-Skins-Metro-UI-2-0-(both-light-and-dark-themes)
- Hydrogenaudio re-uploads (preservation, author unknown to uploaders):
  - Metro UI 2.0 (Dark and Light): https://hydrogenaudio.org/index.php/topic,120083.0.html
  - Metro UI 1.0 and others: https://hydrogenaudio.org/index.php?topic=120199.0
- Nightowl 2.0 thread (credits "Metro UI 2.0 created by BkunS"): https://hydrogenaudio.org/index.php/topic,123804.0.html
- Metro UI 2.0 mirror in AlienCat repo: https://github.com/lexterror/Foobar2000-MobileSkinAlienCat
- audio-file.org themes list (links the original Metro threads): https://audio-file.org/foobar2000-cui-dui-themes/
- Public skins list for v1.5+: https://hydrogenaudio.org/index.php/topic,126458.0.html
- Microsoft Fluent UI System Icons (MIT, possible icon source): https://github.com/microsoft/fluentui-system-icons
- foobar2000 title formatting reference (desktop syntax used by format 2 labels):
  https://wiki.hydrogenaudio.org/index.php?title=Foobar2000:Title_Formatting_Reference
- Skin files analysed: `Metro UI (Dark).fbskin` (v1.6, format 1) and `Reformation Dark.fbskin`
  ("Reformation Onyx" 1.0, format 2). Both are in the topklc/fbksin mirror above; they were used as
  references only and are not part of this repository.
