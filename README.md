# Metro UI Reborn

A clean, flat **Metro-style skin for foobar2000 mobile**, in **Dark** and **Light**.

Large album art, clear track information and simple controls, drawn with
Microsoft's Fluent UI icons. Built for the current foobar2000 mobile skin format (`skin-format: 2`,
app v1.5+) and tested on Android phones, Android TV (with the remote) and iPhone.

> **Status:** v1.2, tested on Android phones, Android TV and iPhone. New: a redesigned portrait layout, an iPhone-shaped
> layout, and a TV layout with larger text.

<p align="center">
  <img src="docs/screenshots/portrait-dark.png" alt="Metro UI Reborn (Dark), portrait" height="420">
  &nbsp;
  <img src="docs/screenshots/landscape-dark.png" alt="Metro UI Reborn (Dark), landscape" height="236">
</p>
<p align="center"><sub>Dark skin, portrait (19.5:9) and landscape (16:9). Rendered with
<code>tools/preview.py</code> using placeholder album art; the app's text and art scaling may differ
slightly.</sub></p>

## Features

- **Dark and Light skins**: install either or both and switch on the *Choose skin* page
- **Fits your screen**: 16 layouts covering phones (including tall 19.5:9 – 21:9 models and the
  iPhone's app area), tablets and Android TV, in portrait and landscape. foobar2000 picks the closest
  match automatically (see [Supported screens](#supported-screens)).
- **Track information that adapts to your tags**: title, artist, album, genre · year and
  codec · bitrate in rows. Empty rows close up, so a track without an album has no gaps.
- **Classical tracks** show *Artist · Composer*
- **Live streams and internet radio**: the current song and artist, the station name and genre (which
  stay visible when song titles arrive), codec · bitrate, and a **● LIVE** marker in place of the seek bar
- **Next track** preview with its cover art (on screens with room for it)
- **Volume slider and mute** in both orientations
- **Portrait made for phones**: centred track info, a volume row across the screen, and shuffle / repeat / menu
  lined up under skip back / play / skip next, all sized to fit your screen and clear of the iPhone
  home bar
- Select the album art (tap, or OK on a TV remote) for foobar2000's full-size cover view

## Supported screens

| Device | Layouts | Notes |
|---|---|---|
| Phones | portrait 9:16, iPhone app area (9:17.3), 19.5:9, 20:9, 21:9; landscape 16:9, 19.5:9, 20:9, 21:9 | Portrait fits its controls to each screen; landscape spreads across wide screens |
| Tablets | portrait and landscape 16:10, 3:2, 4:3 | Picked by closest shape (no tablet-specific layouts yet) |
| Android TV | landscape 16:9 TV layout | Larger track text (1.2×) and times (1.4×) for viewing from across the room; works with the remote |

foobar2000 mobile chooses the layout whose shape is closest to your screen, preferring layouts made
for your device type. You don't need to set anything.

## Installing

1. Download `Metro-UI-Reborn-Dark-<version>.fbskin` and/or `Metro-UI-Reborn-Light-<version>.fbskin` from the
   [latest release](https://github.com/yougotwill/metro-ui-reborn/releases/latest). In the app they
   appear as *Metro UI Reborn (Dark)* and *(Light)*.
2. Load it in foobar2000 mobile:
   - **Android / Android TV:** put the file anywhere on device storage. The *Choose skin* page scans
     for `.fbskin` files.
   - **iOS:** add the file through Finder / iTunes File Sharing, or the Files app, then choose it on
     the *Choose skin* page.
   - **Windows:** use *Open* at the bottom of the *Choose skin* page.

A skin can't follow the system's light/dark setting by itself, so pick the one you want in the app.

## Roadmap

- [x] Format 2 skin with Fluent UI icons
- [x] Live-stream and radio view
- [x] Dark and Light skins built from one source
- [x] Layouts for modern phone aspect ratios (19.5:9, 20:9, 21:9)
- [x] Dedicated Android TV layout (`-tv`) with larger text
- [ ] Dedicated tablet layouts (`-tablet`): future task; tablets currently use the closest phone shape

## Repository layout

```
src/dark/, src/light/    one skin each: skindef.txt, 16 layout .txt files, PNGs (all generated)
assets/fluent/           Fluent UI System Icons SVGs (MIT) that the PNGs are rendered from
tools/
  fetch_icons.sh         download the Fluent SVGs into assets/fluent/
  palette.py             every colour for the Dark and Light skins, plus a text contrast check
  render_assets.sh       render every PNG for a palette into src/<palette>/ (ImageMagick 7)
  gen_layouts.py         write the 16 layout files and skindef.txt for a palette
  lint.py                check skindef, layouts, image names and formats, canvas bounds, tags
  preview.py             rough PNG preview of a layout (uses Roboto if installed)
  pack.py                pack a folder into a .fbskin (stored zip)
  screenshots.sh         render the README screenshots into docs/screenshots/
  build.sh               generate, lint and pack both skins into dist/, refresh screenshots
docs/screenshots/        README screenshots (regenerated by every build)
AGENTS.md                guide for AI agents and contributors: rules, gotchas, testing, releases
CLAUDE.md                points Claude Code at AGENTS.md
NOTES.md                 everything learned about the skin format, the app and devices
THIRD-PARTY-NOTICES.md   licences of bundled third-party material
```

## Building

You need **Python 3.9+** and a **bash** shell. Re-rendering the images (only needed after changing
colours or icons) also needs **ImageMagick 7** (the `magick` command). The preview tool looks best with
the [Roboto](https://fonts.google.com/specimen/Roboto) font installed, the font foobar2000 uses on
Android.

| | macOS | Windows | Linux |
|---|---|---|---|
| Shell | Terminal (bash/zsh) | **Git Bash** from [Git for Windows](https://git-scm.com/download/win) | any terminal |
| Python | preinstalled, or `brew install python` | `winget install Python.Python.3.12` | `sudo apt install python3` (or your distro's package) |
| ImageMagick 7 | `brew install imagemagick` | `winget install ImageMagick.ImageMagick` | your distro's `imagemagick` if it is version 7 (`magick -version`), otherwise the AppImage from [imagemagick.org](https://imagemagick.org/script/download.php) |
| Roboto (optional) | `brew install --cask font-roboto` | download from Google Fonts, then *Install* | `sudo apt install fonts-roboto` |

Then, from the repository folder (on Windows, inside Git Bash):

```sh
tools/build.sh            # regenerate layouts + skindef, lint, pack both skins into dist/
tools/build.sh --render   # also re-render all PNGs from assets/fluent/
```

Every build also refreshes the README screenshots in `docs/screenshots/` (via `tools/screenshots.sh`,
when ImageMagick is installed), so commit them along with any UI change.

Windows notes:
- Use **Git Bash**, not PowerShell or cmd: the build scripts are bash. WSL also works, but Ubuntu's
  `imagemagick` package is version 6, which has no `magick` command.
- The scripts find Python as `python3` or `python`. If neither works (for example, the Microsoft Store
  placeholder), set it explicitly: `PYTHON=py tools/build.sh`.
- Open a new Git Bash window after installing Python or ImageMagick, so they are on the `PATH`.
- The repository keeps LF line endings (see `.gitattributes`). Clone with Git for Windows' default
  settings and the scripts run as-is.

Layout changes go in `tools/gen_layouts.py` and colour changes in `tools/palette.py`, never in the
generated files under `src/`.

Preview a layout without a device:

```sh
python3 tools/preview.py src/dark/portrait-9-16-2250x4000.txt          # -> build/preview/
python3 tools/preview.py src/light/landscape-16-9-4000x2250.txt --state stopped
python3 tools/preview.py src/dark/landscape-16-9-4000x2250.txt --radio
```

(On Windows, use `python` instead of `python3`.)

Commits follow [Conventional Commits](https://www.conventionalcommits.org) (for example
`feat(portrait): …` or `fix(lint): …`). Enable the checking hook once per clone with
`git config core.hooksPath .githooks`; a GitHub Action checks pull requests and pushes to `main` too.
See [AGENTS.md](AGENTS.md) for types and scopes.

A second Action builds and lints both skins on every pull request, checks that the generated files in
`src/` are up to date, and attaches the built `.fbskin` files to the run for testing.

For an accurate render use [fb2km-skin-viewer](https://github.com/JiayuYangX/fb2km-skin-viewer)
(Windows) or a real device. See [NOTES.md](NOTES.md) for the full format reference and testing notes.

## Credits

- **BkunS** (*davidsunsbk* on the old foobar2000 mobile forum) for the original **Metro UI** skins
  (2016). Metro UI Reborn started as a port of Metro UI (Dark) and keeps its spirit and dark palette.
  ([original thread, archived](https://web.archive.org/web/2018/http://forum.foobar2000.com/forum/showthread.php?495-Skin-Metro-UI-(Dark-Theme)))
- **rxtx** (credited as *"Claude x rxtx"*) for **Reformation**, which showed how to handle live
  streams well in format 2.
- **Lebon14** and **Alidl** on Hydrogenaudio, and **topklc** on GitHub, for preserving these skins
  after the original foobar2000 mobile forum went offline.
- Icons: [Fluent UI System Icons](https://github.com/microsoft/fluentui-system-icons) by Microsoft
  (MIT). See [THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md).
- Skin format documentation: the Hydrogenaudio wiki and the foobar2000 mobile Skin Designer guide.
  Full list in [NOTES.md](NOTES.md#references).

## Licence

Copyright © 2026 William Grant.

Metro UI Reborn is licensed under
[Creative Commons Attribution-ShareAlike 4.0 International](LICENSE) (CC BY-SA 4.0).

It began as a port of BkunS's Metro UI, which was shared without a licence. No artwork from that skin
is included, and this licence covers only work created for Metro UI Reborn. See
[NOTES.md](NOTES.md#7-provenance-and-licensing) for details.
