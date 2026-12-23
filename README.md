# Metro UI Reborn

A dark, flat **Metro / Windows Phone–inspired skin for foobar2000 mobile**.

Metro UI Reborn is a port of the classic **Metro UI (Dark) 1.6** skin by BkunS to the current
foobar2000 mobile skin format (`skin-format: 2`, app v1.5+). It keeps the original palette and
the portrait and landscape layouts, and adds support for modern screen sizes and better
information for internet radio and live streams.

> **Status:** v1.0 port done (format 2, Metro's original 8 layouts), tested on Android, with a live-stream view. Modern screen sizes are next.

## Goals

- [x] Port Metro UI (Dark) 1.6 from the legacy format 1 (`DGC` container) to format 2 (zip),
      keeping its colours and portrait and landscape layouts, with new Fluent UI icons
- [x] Show useful information for live streams and radio (station, stream title, codec, bitrate)
- [x] Dark and Light skins built from one source
- [ ] Add layouts for modern aspect ratios (19.5:9 – 21:9 phones, tablets)

## Installing (once released)

1. Download `Metro UI Reborn (Dark).fbskin` or `Metro UI Reborn (Light).fbskin`. Install both to
   switch between them on the *Choose skin* page; a skin can't follow the system theme by itself.
2. Load it in foobar2000 mobile:
   - **iOS:** add the file through Finder / iTunes File Sharing, or the Files app, then choose
     it on the *Choose skin* page.
   - **Android:** put the file anywhere on device storage. The *Choose skin* page scans for `.fbskin` files.
   - **Windows:** use *Open* at the bottom of the *Choose skin* page.

## Repository layout

```
src/dark/, src/light/    one skin each: skindef.txt, 8 layout .txt files, PNGs (all generated)
assets/fluent/           Fluent UI System Icons SVGs (MIT) that the PNGs are rendered from
tools/
  fetch_icons.sh         download the Fluent SVGs into assets/fluent/
  palette.py             every colour for the Dark and Light skins, plus a text contrast check
  render_assets.sh       render every PNG for a palette into src/<palette>/ (ImageMagick 7)
  gen_layouts.py         write the 8 layout files and skindef.txt for a palette
  lint.py                check skindef, layouts, image names (case-sensitive), canvas bounds
  preview.py             rough PNG preview of a layout (uses Roboto if installed)
  build.sh               generate, lint and pack both skins into dist/
NOTES.md                 research notes on the .fbskin format
THIRD-PARTY-NOTICES.md   licences of bundled third-party material
tmp/                     reference skins (git-ignored, not redistributed)
```

## Building

Requires Python 3 and `zip`. Re-rendering images also needs ImageMagick 7 (`brew install imagemagick`).

```sh
tools/build.sh            # regenerate layouts + skindef, lint, pack both skins into dist/
tools/build.sh --render   # also re-render all PNGs from assets/fluent/
```

Layout changes go in `tools/gen_layouts.py` and colour changes in `tools/palette.py`, never in the
generated files under `src/`.

Preview a layout without a phone:

```sh
python3 tools/preview.py src/dark/portrait-9-16-2250x4000.txt          # -> build/preview/
python3 tools/preview.py src/light/landscape-16-9-4000x2250.txt --state stopped
python3 tools/preview.py src/dark/landscape-16-9-4000x2250.txt --radio
```

For an accurate render use [fb2km-skin-viewer](https://github.com/JiayuYangX/fb2km-skin-viewer)
(Windows) or a real device. See [NOTES.md](NOTES.md) for the full format reference.

## Special thanks

Metro UI Reborn exists because of the work of these skin designers:

- **BkunS** (*davidsunsbk* on the old foobar2000 mobile forum) designed the original
  **Metro UI** skins: Metro UI (Dark) and (Light) in December 2016, then **Metro UI 2.0**
  inspired by Windows 10 Groove. The layouts and palette of this project come from that work.
  ([original thread, archived](https://web.archive.org/web/2018/http://forum.foobar2000.com/forum/showthread.php?495-Skin-Metro-UI-(Dark-Theme)))
- **rxtx** (credited as *"Claude x rxtx"*) designed **Reformation** and **Reformation Onyx (Dark)**,
  the format 2 skins that showed how to handle radio and live streams well.
- **Lebon14** and **Alidl** on Hydrogenaudio, and **topklc** on GitHub, preserved these skins
  after the original foobar2000 mobile forum went offline.

## Credits

- Icons: [Fluent UI System Icons](https://github.com/microsoft/fluentui-system-icons) by Microsoft
  (MIT). See [THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md).
- Skin format documentation: the Hydrogenaudio wiki and the foobar2000 mobile Skin Designer guide.
  Full list in [NOTES.md](NOTES.md#references).

## Licence

Original work in this repository (layouts, artwork, title formatting and documentation written for
Metro UI Reborn) is licensed under
[Creative Commons Attribution-ShareAlike 4.0 International](LICENSE) (CC BY-SA 4.0).

Metro UI Reborn's design is based on BkunS's Metro UI skins, which were shared without a licence.
This licence covers only our own contributions, not BkunS's original work. See
[NOTES.md](NOTES.md#7-provenance-and-licensing) for details.
