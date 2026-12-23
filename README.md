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

## Special thanks

Metro UI Reborn exists because of the work of these skin designers:

- **BkunS** (*davidsunsbk* on the old foobar2000 mobile forum) designed the original
  **Metro UI** skins: Metro UI (Dark) and (Light) in December 2016, then **Metro UI 2.0**
  inspired by Windows 10 Groove. The layouts, palette and iconography of this project come from that work.
  ([original thread, archived](https://web.archive.org/web/2018/http://forum.foobar2000.com/forum/showthread.php?495-Skin-Metro-UI-(Dark-Theme)))
- **rxtx** (credited as *"Claude x rxtx"*) designed **Reformation** and **Reformation Onyx (Dark)**,
  the format 2 skins that showed how to handle radio and live streams well.
- **Lebon14** and **Alidl** on Hydrogenaudio, and **topklc** on GitHub, preserved these skins
  after the original foobar2000 mobile forum went offline.

## Credits

- Skin format documentation: the Hydrogenaudio wiki and the foobar2000 mobile Skin Designer guide.
  Full list in [NOTES.md](NOTES.md#references).

## Licence

Original work in this repository (layouts, artwork, title formatting and documentation written for
Metro UI Reborn) is licensed under
[Creative Commons Attribution-ShareAlike 4.0 International](LICENSE) (CC BY-SA 4.0).

Metro UI Reborn's design is based on BkunS's Metro UI skins, which were shared without a licence.
This licence covers only our own contributions, not BkunS's original work. See
[NOTES.md](NOTES.md#7-provenance-and-licensing) for details.
