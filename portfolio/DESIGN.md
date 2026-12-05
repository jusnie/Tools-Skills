# Design notes — the room, and what changed in the port

This is the Juanie Cuenca portfolio from the Next.js build, standing as plain
HTML/CSS/JS. The design decisions below are the ones that survived the port, and
the two that were made on purpose.

The art is 64-bit pixel, portrait, and painted rather than plotted. It has been
through four passes — a port, a pixel-fidelity pass, a cartoon pass, and now the
return to pixels at a much higher standard (see "The 9:16 pixel pass" at the top
of the sections below). The sections are newest-first.

The working rule for the current art: every painting is drawn with
`skills/pixel-art-studio` (Pillow) in a build script, critiqued by looking at it,
and then emitted as SVG by `tools/pixelsvg.py`. The SVG is not hand-written
vector art — it is the pixel grid, losslessly merged into rectangles, so the
hero can zoom from a 180 x 320 painting into a 72 x 42 CRT without going soft.

## The 9:16 pixel pass

The brief was "pixelated 64-bit, more professional, more detailed, 9:16", with a
dusk desk photo as the mood. That is a different painting, not a restyle, so the
room was re-composed for a portrait stage instead of being cropped.

- **The stage is 9:16 for real.** The painting is 180 x 320 art pixels (exactly
  9:16), and `.scene` keeps that ratio at every width: full-bleed on a phone, a
  portrait screen standing on a dark wall on a desktop. The hero zooms into the
  monitor and the walk happens inside it; the picture never letterboxes.
- **Light, not palette.** Two sources: a cool key off the window (upper left)
  and a warm practical from the desk lamp (lower right). Every lit surface is
  the local colour pulled toward its source with `mix()`, so the wood goes cyan
  on the left and amber on the right without a second palette. Dither is kept
  for seams and falloff rims only — earlier drafts filled whole surfaces with
  checkerboard and read as screen-door texture.
- **Ramps, not darkening.** Each material is a 4–5 step hue-shifted ramp from
  `ramp()`: shadows shift cool, highlights warm, saturation peaks in the middle.
- **Drawn in a library, shipped as vectors.** `tools/room_art.py` paints the
  room; `tools/pixelsvg.py` merges the pixels into one `<path>` per colour
  (57,600 pixels ≈ 8,900 rectangles); `tools/build-room.py` assembles the scene
  around it. The lane inside the CRT is painted the same way by
  `tools/build-scene.py`, and the four card covers by `tools/build-thumbs.py`.
- **The page chrome follows.** Square corners, 2px ink borders, shadows that are
  solid offsets instead of blurs, and the room's dusk palette in `:root`. The
  type stays pixel, because that is the site's voice.

Two bugs worth remembering: `pixelstudio.Sprite.circle()` defaults to an
*outline*, not a disc (the cat's head was a hollow ring for three drafts), and a
prop drawn later silently covers one drawn earlier — the "floor" book stack was
sitting on the cat.

## What stayed

- **Palette.** `#2b1a10` ink, `#f6e3c5` cream, `#a9503a` terracotta, `#6f7a45`
  olive, `#c8915f` sand, `#f0c070` gold. Everything in the room is drawn from it.
- **Type.** VT323 for text, and a 5 × 7 bitmap font (the same glyph table as
  `PixelText.js`) for anything painted inside the drawing: `JUANIE CUENCA` on
  the system unit, the wall clock, the section title.
- **Grid.** The room is 208 × 176 units; the monitor's picture is 72 × 42. Units
  are still units: the scene, the ground inside the monitor and the room all
  share one coordinate space, so the camera can zoom without anything resampling.
- **One outline colour, one weight.** `#3a2418` at 2.2 units for the room, 0.78
  for the world inside the glass (it is drawn smaller, so it is inked thinner).
  Shape edges are curves now, not rectangles, but the drawing still reads as one
  hand.
- **Palette.** Same family as the port, warmed a step: `#fbf0d8` cream,
  `#aa7850` floor, `#c05f45` terracotta, `#7f9455` olive, `#6f9a6a` grass,
  `#f3c669` gold, `#3a2418` ink.
- **Motion.** String-light twinkle, the blinking power LED, steam, the cat
  breathing and the tail switching sides, zzz drift, the day cloud drifting.
  The page chrome eases; the drawing keeps its `steps()` timing, because a
  cartoon that moves like a cartoon is the point.

## What changed

- **The screen shows a lane, not falling code.** The monitor's picture is a
  landscape you scroll into: hills, a fence, a road, and a mailbox at the far
  end. The zoom has somewhere to land and the scroll has somewhere to go.
- **The pointer is part of the page.** `#cursor` is drawn in the scene and
  `main.js` walks it along the road, then lands it on the mailbox: once per
  scroll step during the hero, and on hover or Tab at any time. It is inked with
  the same brown outline as the room, not a CSS cursor image on top of the SVG.
- **The zoom ends on the whole screen.** The Next.js build ended at 80% of the
  screen so the bezel framed the picture. The end frame is a contain-fit of the
  screen at every viewport shape, and the walk that follows stops the ground
  layer exactly at the right edge of the glass, so the mailbox always arrives in
  the same place.
- **The only label out there is the mailbox's.** No chips, no icon names: the
  flag is up, the pointer lands on it, and it is a real button for anybody using
  a keyboard.

## The cartoon pass

The pixel era ended when the question came in as "can we transform this to like
shade cartoon drawings?" Everything was redrawn: the room, the walk inside the
monitor, the four project cards, and the page chrome. Nothing is imported art —
`tools/build-*.py` still write every SVG.

- **The grammar, in one paragraph.** Flat fills, smooth curves, one warm brown
  outline round every solid, and shading that is exactly one hard step darker
  laid inside the outline. No gradients, no glow, no blur, no dither: a cartoon
  cel, not a render. `tools/build-cartoon.py` is the reference sheet — a 480 ×
  280 roadside with a cottage, a barn and a windmill — and its `blob()` and
  `through()` helpers are the ones every other builder copies.
- **Shapes are drawn, not re-rounded.** The first attempt simply gave the pixel
  room rounded corners and an outline; it read as melted. The room had to be
  redrawn shape by shape: tapered trunk, rounded monitor bezel, a keyboard with
  keycaps, a cat with ears and a tail that curls in front of its body.
- **Unions, not webs.** Overlapping lobes (clouds, canopies, bushes) are drawn in
  two passes — a dark pass half a stroke larger, then the fill on top — so the
  silhouette gets one outline and no lines inside it. That trick carries the
  sky, the trees and the page's own shadows.
- **The world inside the glass was rebuilt too**, and renamed `lane-sky.svg`,
  `lane-hills.svg`, `lane-field.svg`. New names mean no browser keeps the pixel
  copies. The hills got a farmyard, sheep and a windmill with sails; the lane got
  a telegraph line, a milestone, a bench, hay, birds on the rail, a scarecrow and
  a worn patch where the path turns off to the mailbox.
- **The mailbox got smaller.** It is the end of a lane, not a monument: the box
  is 9.8 units wide instead of 16, and its post stands on the verge.
- **The page followed the drawing.** Panels, cards, chips, the letter list and
  the hint pills are rounded with the same brown ink and a soft shadow; the
  letter seals are circles. Type is still VT323 and the 5 × 7 bitmap font —
  that is the site's voice.
- **What did not change.** The layout, the scroll, the walk distance, the
  mailbox's `role="button"`, the palette's intent, the no-gradients rule, and
  every label and letter.

## Before that: the 64-bit pass

Superseded — the dither described here is gone — but kept because the objects it
added are all still in the room, redrawn.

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
  are authored in screen units, so one unit out there is one unit in the room.
- **The zoom hands over to the walk.** The first screen of scroll zooms the room
  into the monitor; the next 0.9 walks the world from 0 to 216 units, which
  stops the ground layer exactly at the right edge of the glass. `main.js` only
  ever moves two `translate` values and the pointer.
- **The mailbox is the only door.** It stands at world x 263.5, arrives just
  right of centre, and the flag is up. It is a real `role="button"` with a label and
  `aria-expanded`; the pointer walks along with the ground and lands on it.
- **Three letters, not a menu.** Opening it shows projects, about me and
  contact as letters with wax seals. Anything that is not one of those three
  categories does not get a letter, so the list stays honest.

## Drawn detail

Four generators carry the illustration, and none of them imports a picture:
every shape is written to SVG by a small Python file. They share one set of
helpers — `blob()` for a wobbly closed loop, `through()` for a smooth line
through points, `cluster()` for a union silhouette — so the room, the lane and
the cards are drawn by the same hand.

- **`tools/build-room.py`** draws the room: plaster with a grain of boards, a
  window with a day and a night face, curtains on a rod with rings, a desk with
  a drawer and a fold, a monitor with a webcam and a power light, a keyboard with
  keycaps and a spacebar, a mug with steam, a pad and a pencil, a clock showing
  Manila time in the bitmap font, a cat asleep with its tail round its front, a
  system unit with a slot, a grille, a power button and two ports, a rug, books,
  a bin, a box, slippers, a light switch, a note on the wall, and four specks of
  dust in the light.
- **`tools/build-scene.py`** draws the three walk layers. Sky: one flat wash,
  clouds as union lobes with a hard shadow along the belly, a sun with a hot core
  and eight thrown rays, three birds. Hills: a far ridge with worked crop strips,
  a darker middle ridge with hedgerows, conifers, a cottage with a chimney and
  smoke, a barn with a braced door, a windmill with four sails, and three sheep.
  Ground: a fence with posts, caps and two sagging rails, a lane with two wheel
  ruts and grass still growing between them, a puddle, a telegraph line on two
  poles, a milestone, a bench, a scarecrow, hay bales, three broadleaf trees, two
  conifers, bushes, wildflowers in clusters, stones, two butterflies, two birds
  on the rail, a log on the verge, and a worn patch where the path turns off to
  the mailbox. A seeded generator scatters the grass, so every build is
  identical.
- **`tools/build-thumbs.py`** draws the four project cards at 96 × 64: a night
  farm with a lit window and fireflies, a lighthouse with a beam and a radio
  mast, a nine-slice menu kit with a focused row, and an open notebook with a
  sprite study and a palette. Each card keeps its own aspect ratio, and the
  scenes are `slice`-fitted so nothing important is cropped on a narrow card.
- **`tools/build-cartoon.py`** is the style sheet: the 480 × 280 roadside the
  grammar was proved on. It ships as `assets/svg/cartoon-test.svg`.

## Dressing the room

The room is a single composition, so everything had to be added without moving
what was already there. The additions are all in the gaps the original left:
a pot on the window sill, a hanging plant on a chain, a speaker on the shelf,
a framed landscape on the right wall, a note taped between the window and the
clock, a box, a power strip and a bin under the desk, slippers by the rug, and a
rug motif with fringe. The system unit's front panel is plain now — a drive
slot, vents and a badge — instead of the name.

Everything is drawn with the same two rules as the rest of the page: one warm
outline round every solid, and shading that is one hard step, never a gradient.

## Every platform

- The pinned screen is `100dvh` (with `svh`/`vh` fallbacks) and the hero is
  `300dvh`, so a phone's collapsing URL bar cannot leave a gap under the room.
- `main.js` measures the pinned element itself for the scroll maths rather than
  assuming a viewport height, so the zoom and the pointer walk stay in step
  whether the browser reports svh, dvh or px.
- The zoom's end frame is a contain-fit of the monitor's picture at any aspect,
  portrait or ultrawide, so the whole picture and the bezel stay on screen.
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
