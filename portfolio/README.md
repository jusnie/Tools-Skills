# Juanie Cuenca — pixel portfolio (plain HTML)

The Next.js version, ported to static files. No build step, no dependencies:
open `index.html`, or serve the folder.

    python3 -m http.server 8000

- `index.html` — the page, including the room scene (generated, see below)
- `styles.css` — palette, type, cards, panels, reduced motion, print
- `main.js` — the clock, the day/night window, the zoom, the walking pointer
- `assets/svg/` — `scene-room.svg`, `desk-wallpaper.svg`, `word-my-works.svg`, `favicon.svg`
- `tools/` — the two generators and a headless smoke test

## The room

The hero is 300vh tall. A sticky `<svg>` holds one drawing on a 208 × 176 grid,
and `main.js` animates its `viewBox`:

- the first screen height of scrolling zooms from the whole room (`SCENE`) into
  the monitor's picture (`SCREEN`, 72 × 42) — exponential width easing, so it
  decelerates instead of snapping;
- the next ~0.9 of a screen height walks the pointer across the five folders on
  the desktop, one folder per fifth, and lights each one up as it lands;
- the works section then slides up over the scene.

The folders are real links (`WORKS`, `ABOUT`, `CONTACT`, `GITHUB`, `EMAIL`), so
hover and Tab park the arrow on a folder too. The wall clock shows the time in
Asia/Manila and the window flips to a night sky after 6pm.

The scene is **generated**, not hand-written. `tools/build-room.py` draws it —
every coordinate from the original `components/DeskHero.js` — and splices the
result between `<!-- scene:start -->` and `<!-- scene:end -->` in `index.html`,
and writes `assets/svg/scene-room.svg` for reference:

    python3 tools/build-room.py

The wallpaper inside the monitor is generated too, at 144 × 84 (two pixels per
screen unit, so it stays sharp when the zoom lands):

    python3 tools/build-scene.py assets/svg/desk-wallpaper.svg

Both scripts emit flat colour runs, so an eyeball diff is a diff of rectangles.

## Checks

    npm i jsdom && node tools/smoke.mjs

It boots the page in jsdom, runs `main.js`, and fails on a missing section, a
missing asset, a duplicate id, a folder that is not a link, or any runtime error.
`tools/preview.py` rasterises a single SVG with ImageMagick for a quick look.

For a faithful raster of the whole scene, `resvg` is a better renderer than
ImageMagick's built-in SVG support (which drops patterns and clip paths):

    node -e "/* @resvg/resvg-js, fitTo width 1248 */"

## Editing

- Works: the four `<li class="card">` blocks in `index.html`.
- Colours and type: the `:root` block in `styles.css`.
- The desktop folders: `ICONS`, `RAMPS` and `APPS` in `tools/build-room.py`,
  then re-run it.
