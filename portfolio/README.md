# Juanie Cuenca — cartoon portfolio (plain HTML)

The Next.js version, ported to static files and then redrawn as a cel-shaded
cartoon. No build step, no dependencies: open `index.html`, or serve the folder.

    python3 -m http.server 8000

- `index.html` — the page, including the room scene (generated, see below)
- `styles.css` — palette, type, cards, panels, reduced motion, print
- `main.js` — the clock, the day/night window, the zoom, the walking pointer
- `assets/svg/` — `scene-room.svg`, `lane-sky/hills/field.svg`,
  `thumb-*.svg`, `word-my-works.svg`, `favicon.svg`, `cartoon-test.svg`
- `tools/` — the four generators and a headless smoke test

## The room

The hero is 300vh tall. A sticky `<svg>` holds one drawing on a 208 × 176 grid,
and `main.js` animates its `viewBox`:

- the first screen height of scrolling zooms from the whole room (`SCENE`) into
  the monitor's picture (`SCREEN`, 72 × 42) — exponential width easing, so it
  decelerates instead of snapping;
- the next ~0.9 of a screen height walks the pointer 216 units along the road
  inside the monitor, with the hills drifting at 0.45 behind it;
- the pointer then lands on the mailbox, which is the only thing out there you
  can click, and the works section slides up over the scene.

The mailbox is a real `role="button"` with a label, `aria-expanded`, and the
three category letters inside it, so hover and Tab reach it too. The wall clock
shows the time in Asia/Manila and the window flips to a night sky after 6pm.

The scene is **generated**, not hand-written. `tools/build-room.py` draws it —
every coordinate from the original `components/DeskHero.js` — and splices the
result between `<!-- scene:start -->` and `<!-- scene:end -->` in `index.html`,
and writes `assets/svg/scene-room.svg` for reference:

    python3 tools/build-room.py

The three layers behind the glass are generated too: `lane-sky.svg` (72 units
wide, painted on the glass), `lane-hills.svg` (176 units, drifting) and
`lane-field.svg` (288 units of road, moving at 1.0):

    python3 tools/build-scene.py

The four project cards and the wordmark are generated the same way:

    python3 tools/build-thumbs.py
    python3 tools/build-cartoon.py   # the 480 x 280 style sheet

Every generator writes flat fills and curves with one outline colour, so an
eyeball diff is a diff of shapes.

## Checks

    npm i jsdom && node tools/smoke.mjs

It boots the page in jsdom, runs `main.js`, and fails on a missing section, a
missing asset, a duplicate id, a letter that points nowhere, or any runtime
error.

For a faithful raster, `resvg` is the renderer that keeps clip paths and images:

    node -e "/* @resvg/resvg-js, fitTo width 1248 */"

## Editing

- Works: the four `<li class="card">` blocks in `index.html`.
- Colours, type, corners: the `:root` block in `styles.css`, plus the palette at
  the top of whichever `tools/build-*.py` draws the thing.
- The walk inside the monitor: `tools/build-scene.py`, then re-run
  `tools/build-room.py` (it re-splices the page).
