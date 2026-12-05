# Design notes — the room, and what changed in the port

This is the Juanie Cuenca portfolio from the Next.js build, standing as plain
HTML/CSS/JS. The design decisions below are the ones that survived the port, and
the two that were made on purpose.

## What stayed

- **Palette.** `#2b1a10` ink, `#f6e3c5` cream, `#a9503a` terracotta, `#6f7a45`
  olive, `#c8915f` sand, `#f0c070` gold. Everything in the room is drawn from it.
- **Type.** VT323 for text, and a 5 × 7 bitmap font (the same glyph table as
  `PixelText.js`) for anything painted inside the drawing: `JUANIE CUENCA` on
  the system unit, the wall clock, the section title.
- **Grid.** The room is 208 × 176 units; the monitor's picture is 72 × 42. One
  unit is one pixel, so outlines are always one unit and the art never resamples.
- **Per-object outlines.** Every solid is a rectangle with a 1-unit dark line
  behind it, in the order the original drew them — that is what keeps the desk,
  the monitor and the cat reading as one drawing.
- **Motion.** String-light twinkle, the blinking power LED, steam, the cat
  breathing and the tail switching sides, zzz drift, the day cloud drifting.
  All `steps()` timing, no easing curves outside the zoom.

## What changed

- **The screen shows a desktop, not falling code.** The monitor's picture is a
  grass wallpaper with five icons on it: three folders (works, about, contact)
  and two apps (GitHub, email). It is the same thing a visitor would see on the
  machine if they walked up to it, and it gives the zoom somewhere to land.
- **The pointer is part of the page.** `#cursor` is drawn in the scene and
  `main.js` parks it on a folder: once per scroll step during the hero, and on
  hover or Tab at any time. The arrow is 5 × 7 units — the same outline rule as
  the rest of the room, not a CSS cursor image on top of the SVG.
- **The zoom ends on the whole screen.** The Next.js build ended at 80% of the
  screen so the bezel framed the picture; with five folders on it, the outer two
  were cropped. The end frame is now a contain-fit of the screen, so every
  folder stays in view at every viewport shape (including a phone, where the
  fit is width-wise and the bezel fills the rest).
- **Labels sit on ink chips.** Cream text on a cream sky disappears. Each folder
  label is a chip that turns terracotta when the folder is active, which is also
  the only hover state the icons need.

## The 64-bit pass

Where a surface used to be one flat rectangle it now has two or three tones and
a dithered seam between them — the trick 32- and 64-bit era sprite work used
instead of gradients, and it stays inside the no-gradients rule because it is
made of pixels.

- **Light.** The room is lit from the window: a faint warm dither on the plaster
  beside it, and contact shadows kept to one or two pixels under the shelf, the
  frames, the print, the desk lip, the drawer, the rug and the cat.
- **New objects, all of them quiet.** A photo on the wall above the clock, the
  light switch beside the monitor, a bird passing outside the glass, rings on
  the curtain rod, a pad and a pencil on the desk, a coaster under the mug, two
  notes stuck to the bezel, headphones on a hook on the right wall, a stack of
  books on the floor, and four specks of dust hanging in the light.
- **The house in the hills** got a front door, two lit windows, a chimney with
  smoke, a hedge round the yard, a barn with a braced gable, and the windmill
  was rebuilt so its tower stands on the ground line instead of floating.

## The walk inside the monitor

The screen is not a desktop with icons any more. It is a landscape you walk
through, and the only thing you can click out there is the mailbox.

- **Three layers, one scroll.** `tools/build-scene.py` writes the sky (painted on
  the glass, it never moves), the hills (176 units of ridge, drifting at 0.45)
  and the ground (288 units of road, fence and verge, moving at 1.0). All three
  are authored at two pixels per screen unit, so nothing is ever resampled.
- **The zoom hands over to the walk.** The first screen of scroll zooms the room
  into the monitor; the next 0.9 walks the world from 0 to 216 units, which
  stops the ground layer exactly at the right edge of the glass. `main.js` only
  ever moves two `translate` values and the pointer.
- **The mailbox is the only door.** It stands at world x 258, arrives just right
  of centre, and the flag is up. It is a real `role="button"` with a label and
  `aria-expanded`; the pointer walks along with the ground and lands on it.
- **Three letters, not a menu.** Opening it shows projects, about me and
  contact as letters with wax seals. Anything that is not one of those three
  categories does not get a letter, so the list stays honest.

## Drawn detail

Two generators carry the illustration. Neither imports a picture: everything is
drawn as runs in a small Python canvas and written to SVG.

- **`tools/build-scene.py`** draws the three walk layers. Sky: five bands, nine
  clouds built from discs then lit from the top and shaded underneath, a sun
  with a lit core, a rim and a ring of thrown light, two birds. Hills: a far
  ridge with worked crop strips, a darker middle ridge with hedgerows, seven
  conifers, a farmhouse with a chimney and smoke, and a windmill with four
  sails. Ground: a wooden fence with caps and shadows, a road with two wheel
  ruts, grass down the middle, stones, one puddle, a fork in the track, three
  broadleaf trees, two conifers, five bushes, hay bales, mushrooms, wildflowers
  in five colours, and two butterflies. All of it is deterministic: a seeded
  generator scatters the grass, so every build is identical.
- **`tools/build-thumbs.py`** draws the four project thumbnails at 96 x 64: a
  night farm with a lit window and fireflies, a lighthouse with a beam and a
  radio mast, a nine-slice menu kit with a focused row, and an open notebook
  with a sprite study and a palette. They sit in the cards at their own aspect
  ratio, so nothing is cropped and every edge stays on a pixel.

The room keeps its grain too: the desk has boards and a knot, the floor has
knots and scuffs, the system unit has vents and a badge, and the monitor has a
webcam instead of a brand.

## Dressing the room

The room is a single composition, so everything had to be added without moving
what was already there. The additions are all in the gaps the original left:
a pot on the window sill, a hanging plant on a chain, a speaker on the shelf,
a framed landscape on the right wall, a note taped between the window and the
clock, a box, a power strip and a bin under the desk, slippers by the rug, and a
rug motif with fringe. The system unit's front panel is plain now — a drive
slot, vents and a badge — instead of the name.

Everything is drawn with the same two rules as the original: one unit is one
pixel, and every solid gets a 1-unit ink outline behind it.

## Every platform

- The pinned screen is `100dvh` (with `svh`/`vh` fallbacks) and the hero is
  `300dvh`, so a phone's collapsing URL bar cannot leave a gap under the room.
- `main.js` measures the pinned element itself for the scroll maths rather than
  assuming a viewport height, so the zoom and the pointer walk stay in step
  whether the browser reports svh, dvh or px.
- The zoom's end frame is a contain-fit of the monitor's picture at any aspect,
  portrait or ultrawide, so all five folders stay on screen.
- Hints sit above the home bar (`env(safe-area-inset-bottom)`), cards use
  `minmax(min(260px, 100%), 1fr)` so a 320px phone never scrolls sideways, hover
  effects are behind `@media (hover: hover)`, and long words wrap.

## Accessibility

- Each folder is an `<a>` with an `aria-label` ("Works folder", "GitHub app").
- Focus draws a gold ring around the selection box instead of relying on colour.
- `prefers-reduced-motion` skips the zoom (the scene opens already framed on the
  desktop), stops every looping animation, and reduces the pointer to an instant
  jump.
- The whole hero is skipped in print, and there is a skip link past it.
