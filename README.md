# Metro UI Reborn

A dark, flat **Metro / Windows Phone–inspired skin for foobar2000 mobile**.

Metro UI Reborn is a port of the classic **Metro UI (Dark) 1.6** skin by BkunS to the current
foobar2000 mobile skin format (`skin-format: 2`, app v1.5+). It keeps the original palette and
the portrait and landscape layouts, and adds support for modern screen sizes and better
information for internet radio and live streams.

> **Status:** work in progress. Nothing to install yet.

## Goals

- [ ] Port Metro UI (Dark) 1.6 from the legacy format 1 (`DGC` container) to format 2 (zip),
      keeping its colours, portrait and landscape layouts, and assets
- [ ] Show useful information for live streams and radio (station, stream title, codec, bitrate)
- [ ] Add layouts for modern aspect ratios (19.5:9 – 21:9 phones, tablets)

## Installing (once released)

1. Download `Metro UI Reborn.fbskin`.
2. Load it in foobar2000 mobile:
   - **iOS:** add the file through Finder / iTunes File Sharing, or the Files app, then choose
     it on the *Choose skin* page.
   - **Android:** put the file anywhere on device storage. The *Choose skin* page scans for `.fbskin` files.
   - **Windows:** use *Open* at the bottom of the *Choose skin* page.

## Repository layout

```
README.md     this file
NOTES.md      research notes: how .fbskin files, skindef.txt and layout files work
tmp/          source skins used for reference (git-ignored, not redistributed)
```

## Building

A format 2 `.fbskin` is a zip with **stored (uncompressed)** entries:

```sh
cd src && zip -0 -X -r "../Metro UI Reborn.fbskin" . -x '.*'
```

See [NOTES.md](NOTES.md) for the full format reference.

## Credits

- **Metro UI (Dark)**: original skin and artwork by **BkunS**.
- **Reformation Dark**: used as a reference for format 2 and live stream handling.
- Skin format documentation: Hydrogenaudio wiki and the foobar2000 mobile Skin Designer guide.
  Full list in [NOTES.md](NOTES.md#references).
