# AGENTS.md

Guidance for AI agents (and humans) working on **Metro UI Reborn**, a foobar2000 mobile skin built in
Dark and Light from one generated source. Read this first; [NOTES.md](NOTES.md) holds the detailed
format reference, device findings and support matrix.

Owner: William Grant ([yougotwill](https://github.com/yougotwill)). Repo:
https://github.com/yougotwill/metro-ui-reborn (public). Licence: CC BY-SA 4.0.

## Golden rules

1. **Never edit generated files.** Everything under `src/dark/` and `src/light/` (layouts, `skindef.txt`,
   PNGs) is generated. Change the generators instead:
   - geometry, rows, layouts, skindef keys → `tools/gen_layouts.py`
   - colours (both themes) → `tools/palette.py`
   - icons and drawn shapes → `tools/render_assets.sh` (icon SVGs in `assets/fluent/`)
2. **Build after every change** with `tools/build.sh` (or `tools/build.sh --render` after colour or icon
   changes). It must finish with `0 errors` from the linter. Don't commit a change that fails the build.
3. **UI changes ship with new screenshots.** The build regenerates `docs/screenshots/*.png`. They are
   byte-stable, so if they changed, the UI changed: commit them with the change.
4. **Only the owner can test on a device** (Android phone, Android TV, iPhone). You can't verify device
   behaviour. Say "checked in the previewer only" until the owner confirms, and end each UI change with
   a short checklist of what to look at on the device.
5. **Record what you learn** in NOTES.md with its evidence: `[wiki]`, `[legacy]`, `[viewer]`,
   `[observed]` or `[device]`. Update the section 9 support matrix (✅ / ⚠️ / ❓ / ❌) when a device test
   settles something. Keep README features in step with the UI.
6. **Implement directly.** The owner prefers finished, built changes to test over exercises or long
   option lists. Ask only for genuine design decisions or device results, and measure (add up the
   heights, compare files) before proposing a trade-off.

## Repository map

```
src/dark/, src/light/   generated skins: skindef.txt, 16 layouts, 53 PNGs each
assets/fluent/          Fluent UI System Icons SVGs (MIT) + their LICENSE
tools/palette.py        both palettes + WCAG contrast check (build fails on low contrast)
tools/render_assets.sh  PNGs for a palette (ImageMagick 7)
tools/gen_layouts.py    all layouts + skindef.txt; VERSION and AUTHOR live here
tools/lint.py           structural checks (see below)
tools/preview.py        approximate PNG render of a layout (Roboto if installed)
tools/screenshots.sh    README screenshots (run by build.sh)
tools/pack.py           folder -> .fbskin (stored zip)
tools/build.sh          palette check -> generate -> lint -> pack both skins -> screenshots
tools/fetch_icons.sh    (re)download the Fluent SVGs
dist/                   build output (git-ignored)
```

Requirements: Python 3.9+, bash; ImageMagick 7 (`magick`) for `--render`, previews and screenshots.
On Windows use Git Bash (see README). The repo is LF-only (`.gitattributes`); keep it that way.

## Commands

```sh
tools/build.sh                     # generate, lint, pack dist/*.fbskin, refresh screenshots
tools/build.sh --render            # also re-render every PNG
python3 tools/lint.py src/dark     # lint one skin folder
python3 tools/palette.py           # contrast report for both palettes
python3 tools/preview.py src/dark/landscape-16-9-4000x2250.txt [--state stopped] [--radio] [--classical] [--no-next]
```

`preview.py` models `*if` branches, label shrinking, missing tags printing `?`, and the static/dynamic
stream info sets. It does not reproduce exact device text metrics, art scaling or focus/touch. Use it
for geometry and colour, and rely on the owner's devices for the rest.

## How the skin is built

- **Layouts.** 8 landscape (16:9, 16:10, 3:2, 4:3, 19.5:9, 20:9, 21:9, and a `-tv` 16:9) and 8 portrait
  (9:16, 10:16, 2:3, 3:4, 9:17.3 iPhone app area, 19.5:9, 20:9, 21:9). Landscape base tables are
  hand-measured; wide landscapes are derived (`derive_landscape()`). Every portrait comes from
  `plan_portrait()`, which stacks blocks to fit and shares spare height by `MIN_GAPS`/`GAP_WEIGHTS`.
  If the stack doesn't fit, it shrinks buttons (to 80%) to keep "Next:", then drops "Next:" (buttons to
  70%).
- **Spacing rules are assertions** in `gen_layouts.py` (times below the seek box, controls ≥80 below the
  times, rows clear of "Next:", nothing off-canvas, the iPhone home-bar margin on canvases with
  H/W ≥ 2). If a tweak trips one, fix the layout; don't delete the assertion.
- **Track rows** collapse when tags are missing: each row is title formatting that prints the k-th
  present item (`nth_present()`). Radio rows don't collapse, because they mix info sets.
- **Two themes** come from `palette.py`. The Dark output must stay stable unless a colour change is
  intended.
- When generalising the generator, default new parameters to the old constants so existing layouts stay
  **byte-identical**. Prove it by diffing the generated files before and after.

## Skin-format gotchas (learned the hard way)

Details and evidence are in NOTES.md (sections 3, 4.1 and 9). The ones that bite:

- **A skin that fails to load gives no error.** The app silently shows the built-in Black skin. Make
  sure you know which skin the owner is actually looking at.
- **PNGs must be 8-bit RGBA with no extra chunks.** 16-bit, greyscale or palette PNGs made the whole
  skin fall back to Black. Always write `PNG32:` with `-strip`, plus
  `-define png:exclude-chunk=tIME,date` when re-saving PNGs. Lint enforces the format.
- **Image names are case-sensitive on Android**, while macOS hides case bugs. Lint compares exact names.
- **A missing tag prints `?`** (and `$year()` of a missing date prints `0000`). Wrap optional fields:
  `$if(%album%,%album%,)`. Lint warns on unguarded fields. `[...]` sections don't work, because the
  skin parser treats brackets as skin tags.
- **Skin tags (`[font-*]`, `[infosource-*]`) can't go inside `$if`.** One label has one style.
- **Live streams have two info sets.** Use `[infosource-nowplaying-static]` for the station and genre.
- **`seekable` is false when stopped**, so test it inside `*if playing`.
- **The app fits the closest canvas to its drawing area, unevenly.** On iOS that area excludes the
  status and home bars. Squashed square icons mean the canvas is being stretched: add a canvas with the
  right ratio rather than resizing elements.
- **Android TV uses `-tv` subskins and navigates by remote.** The focus ring outlines each element's full
  box, so keep labels outside button and seek boxes. Size changes must be large enough to see from a
  sofa.
- **Undocumented but confirmed working:** `[volume]`, the `mute` action, `noreducesize`, `//` comments
  in layouts. Don't put comments in `skindef.txt`.
- **Image padding counts as spacing.** Transparent margins inside PNGs change how far apart things look.

## Testing on devices

- Give every test build a distinct `name:` so the owner can tell skins apart in the list.
- Bisect with several variants in one device session. Make the thing under test unmistakable (for
  example, a "TV LAYOUT" label), and label guesses with their own names so the screen shows which one
  worked.
- Put temporary test variants behind `tools/build.sh --tests` and remove them once answered (they're
  in git history).
- Turn every device finding into a lint rule, a generator assertion or a NOTES entry.

## Licensing and provenance

- Include **no artwork from the original Metro UI or from Reformation**. Both were shared without a
  licence and are references only. Credit BkunS (original Metro UI) and rxtx (Reformation) as in the
  README.
- Fluent icons are MIT: keep `THIRD-PARTY-NOTICES.md` and `assets/fluent/LICENSE`.
- Don't edit `LICENSE` (the official CC BY-SA text). Attribution lives in the README and in the skindef
  `author:` line.

## Continuous integration

Two GitHub Actions run on every pull request and on every merge into `main`. `main` is protected, so
merged PRs are the only commits it receives, and the push trigger re-checks the merged result (and
any edited squash-merge message). *Commit messages* is a required check; make *Build* required too
in the branch protection settings.

- **Commit messages** (`.github/workflows/commit-messages.yml`): runs `.githooks/commit-msg` over the new
  commits.
- **Build** (`.github/workflows/build.yml`): runs `tools/build.sh` (contrast check, generator spacing
  assertions, lint, packing), then fails if `src/` differs from the commit (hand-edited or
  un-regenerated files). It uploads the two `.fbskin` files as the `metro-ui-reborn-skins` artifact
  (kept 14 days) for device testing. Ubuntu only has ImageMagick 6, so PNG rendering and screenshots
  aren't checked in CI: render locally and commit the results.

Both workflows use read-only permissions, a timeout (5 and 10 minutes), and cancel superseded runs.
Standard runners are free for public repos.

## Git and releases

- **Conventional Commits are required** (https://www.conventionalcommits.org), enforced by
  `.githooks/commit-msg` locally (enable it once per clone with `git config core.hooksPath .githooks`)
  and by the *Commit messages* GitHub Action (`.github/workflows/commit-messages.yml`), which runs the
  same script on every pull request and on commits merged into `main`.
  - Subject: `<type>[(scope)][!]: <description>`, at most 72 characters, imperative and lower-case
    after the colon. The body explains the why.
  - Types: `feat` (new UI or behaviour), `fix`, `docs`, `style`, `refactor`, `perf`, `test`, `build`
    (build scripts, packaging), `ci`, `chore`, `revert`. Use `!` (e.g. `feat(tv)!:`) for changes that
    break existing installs.
  - Scopes (optional): `layout`, `portrait`, `landscape`, `tv`, `palette`, `icons`, `render`, `lint`,
    `preview`, `screenshots`, `build`, `release`, `readme`, `notes`, `agents`.
  - Examples: `feat(portrait): add volume row above the transport`,
    `fix(lint): compare image names case-sensitively`, `docs(notes): record iOS drawing-area findings`.
  - Commits before this rule (up to and including v1.2) use plain summaries; don't rewrite history.
- **`main` is protected: never push to it directly** (GitHub declines the push). Work on a branch
  named `<type>/<short-description>` (e.g. `ci/build-check`, `feat/tablet-layouts`), push the branch,
  open a pull request with `gh pr create`, and merge once the required checks pass.
  - **PR titles must be Conventional Commits too.** A squash merge uses the title as the commit message
    on `main`.
  - Push branches and open PRs only when the owner asks; the owner merges or approves merging.
- Keep commits small and focused. Don't commit `dist/` or built `.fbskin` files.
- **Release** (owner's go-ahead required):
  1. On a `release/vX.Y` branch, bump `VERSION` in `tools/gen_layouts.py` and the README status line.
     Open a PR (`chore(release): vX.Y`) and merge it once the checks pass.
  2. On the updated `main`: `rm -rf dist build && tools/build.sh --render`, then confirm `git status` is
     clean (the build must reproduce the committed source).
  3. Copy the skins to `Metro-UI-Reborn-Dark-vX.Y.fbskin` / `Metro-UI-Reborn-Light-vX.Y.fbskin`
     (GitHub mangles spaces and brackets) and write `SHA256SUMS.txt`.
  4. Tag the merged commit and push only the tag (`git tag -a vX.Y && git push origin vX.Y`), then
     `gh release create vX.Y --verify-tag --notes-file … <both skins> SHA256SUMS.txt`.
  5. Download the assets and check them against the checksums.
- Never replace assets in an existing release; publish a new version instead.
- Pending for the next release: the skindef `author:` line now credits "William Grant (yougotwill)"
  (not in v1.2). Mention it in the release notes.
