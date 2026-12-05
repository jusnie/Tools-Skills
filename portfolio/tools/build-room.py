#!/usr/bin/env python3
"""Builds the room as a cel-shaded cartoon, and splices it into index.html.

Same room, same furniture, same coordinates as the pixel version -- but the
grammar is cartoon: rounded shapes, one warm outline round everything, and
shading that is one hard step darker instead of a dithered ramp. The screen is
still a hole with three moving layers behind it, the clock still shows Manila
time, and the mailbox is still the only thing out there you can click.

Run:  python3 tools/build-room.py
"""
import math
import pathlib

OUT = '#3a2418'          # the one outline colour, warm brown rather than black
SW = 2.2                 # one stroke weight for the whole room
NIGHT = '#2a2340'

WALL, WALL_SH = '#f0dcbc', '#e4cba6'
FLOOR, FLOOR_SH, FLOOR_L = '#aa7850', '#8a5a3b', '#c08b60'
WOOD, WOOD_D, WOOD_L = '#8a5a3b', '#6b4226', '#a9744f'
CREAM, CREAM_SH = '#fbf0d8', '#efdcbc'
TERRA, TERRA_SH = '#c05f45', '#9c4633'
OLIVE, OLIVE_SH = '#7f9455', '#657a42'
LEAF, LEAF_SH, LEAF_L = '#4e8b5f', '#3a6f49', '#6ba97a'
GOLD, GOLD_SH = '#f3c669', '#d9a548'
SAND, SAND_SH = '#f6e3c5', '#dcc09a'
FUR, FUR_SH = '#d9a06a', '#bb8451'
DARK = '#241a14'
SKY_D, SKY_N = '#f7ead2', '#2f2a4a'

SCENE = (6, 6, 208, 176)          # what the hero frames when it is zoomed out
SCREEN = (74, 50, 72, 42)         # the monitor's picture, and where the zoom ends
UI = 'font-family="VT323, Courier New, monospace" '

out = []


# ------------------------------------------------------------------ primitives
def rr(x, y, w, h, r, fill, stroke=OUT, sw=SW, opacity=None):
    o = f' opacity="{opacity}"' if opacity is not None else ''
    out.append(f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{r:g}" ry="{r:g}" '
               f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"{o}/>')


def flat(x, y, w, h, r, fill, opacity=None):
    """A shape with no outline: shading steps, shadows, colour blocks."""
    o = f' opacity="{opacity}"' if opacity is not None else ''
    out.append(f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{r:g}" ry="{r:g}" '
               f'fill="{fill}"{o}/>')


def line(x1, y1, x2, y2, stroke=OUT, sw=SW, cap='round'):
    out.append(f'<path d="M{x1:g} {y1:g}L{x2:g} {y2:g}" fill="none" stroke="{stroke}" '
               f'stroke-width="{sw}" stroke-linecap="{cap}"/>')


def curve(d, fill='none', stroke=OUT, sw=SW):
    out.append(f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" '
               f'stroke-linecap="round" stroke-linejoin="round"/>')


def _seed(n):
    return (math.sin(n * 12.9898) * 43758.5453) % 1.0


def blob(cx, cy, rx, ry, fill, jitter=0.14, n=9, seed=1, stroke=OUT, sw=SW):
    """A closed, wobbly, smooth loop: leaves, smoke, the cat, clouds."""
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        k = 1 + jitter * (_seed(seed * 31 + i) - 0.5) * 2
        pts.append((cx + math.cos(a) * rx * k, cy + math.sin(a) * ry * k))
    d = f'M{pts[0][0]:.1f} {pts[0][1]:.1f}'
    for i in range(n):
        p0, p1 = pts[i], pts[(i + 1) % n]
        p_1 = pts[(i - 1) % n]
        p2 = pts[(i + 2) % n]
        c1 = (p0[0] + (p1[0] - p_1[0]) / 6, p0[1] + (p1[1] - p_1[1]) / 6)
        c2 = (p1[0] - (p2[0] - p0[0]) / 6, p1[1] - (p2[1] - p0[1]) / 6)
        d += f'C{c1[0]:.1f} {c1[1]:.1f} {c2[0]:.1f} {c2[1]:.1f} {p1[0]:.1f} {p1[1]:.1f}'
    curve(d + 'Z', fill, stroke, sw)


def disc(cx, cy, r, fill, stroke=OUT, sw=SW):
    out.append(f'<circle cx="{cx:g}" cy="{cy:g}" r="{r:g}" fill="{fill}" stroke="{stroke}" '
               f'stroke-width="{sw}"/>')


def soft(x, y, w, h, r=6):
    """A contact shadow: one flat shape, ten percent, never a gradient."""
    flat(x, y, w, h, r, OUT, 0.11)


# ---------------------------------------------------------------- 5 x 7 font
G = {
    'A': '01110 10001 10001 11111 10001 10001 10001', 'C': '01111 10000 10000 10000 10000 10000 01111',
    'E': '11111 10000 10000 11110 10000 10000 11111', 'I': '11111 00100 00100 00100 00100 00100 11111',
    'J': '00111 00010 00010 00010 00010 10010 01100', 'K': '10001 10010 10100 11000 10100 10010 10001',
    'L': '10000 10000 10000 10000 10000 10000 11111', 'M': '10001 11011 10101 10101 10001 10001 10001',
    'N': '10001 11001 11001 10101 10011 10011 10001', 'O': '01110 10001 10001 10001 10001 10001 01110',
    'R': '11110 10001 10001 11110 10100 10010 10001', 'S': '01111 10000 10000 01110 00001 00001 11110',
    'U': '10001 10001 10001 10001 10001 10001 01110', 'W': '10001 10001 10001 10101 10101 11011 10001',
    'Y': '10001 10001 01010 00100 00100 00100 00100', 'D': '11110 10001 10001 10001 10001 10001 11110',
    'H': '10001 10001 10001 11111 10001 10001 10001', 'T': '11111 00100 00100 00100 00100 00100 00100',
    'B': '11110 10001 10001 11110 10001 10001 11110', 'F': '11111 10000 10000 11110 10000 10000 10000',
    'G': '01111 10000 10000 10111 10001 10001 01111', 'P': '11110 10001 10001 11110 10000 10000 10000',
    'V': '10001 10001 10001 10001 10001 01010 00100', 'X': '10001 10001 01010 00100 01010 10001 10001',
    'Z': '11111 00001 00010 00100 01000 10000 11111', 'Q': '01110 10001 10001 10001 10101 10010 01101',
    '0': '01110 10001 10011 10101 11001 10001 01110', '1': '00100 01100 00100 00100 00100 00100 01110',
    '2': '01110 10001 00001 00010 00100 01000 11111', '3': '11110 00001 00001 01110 00001 00001 11110',
    '4': '00010 00110 01010 10010 11111 00010 00010', '5': '11111 10000 11110 00001 00001 10001 01110',
    '6': '00110 01000 10000 11110 10001 10001 01110', '7': '11111 00001 00010 00100 01000 01000 01000',
    '8': '01110 10001 10001 01110 10001 10001 01110', '9': '01110 10001 10001 01111 00001 00010 01100',
    ':': '00000 00100 00100 00000 00100 00100 00000',
    ' ': '00000 00000 00000 00000 00000 00000 00000',
    '.': '00000 00000 00000 00000 00000 00110 00110',
}


def px_path(text, x=0, y=0):
    d = ''
    for i, ch in enumerate(text.upper()):
        for r, row in enumerate(G.get(ch, '').split(' ')):
            for c, bit in enumerate(row):
                if bit == '1':
                    d += f'M{x + i * 6 + c} {y + r}h1v1h-1z'
    return d


def px_width(text):
    return len(text) * 6


def px(text, x, y, fill):
    curve(px_path(text, x, y), fill, 'none', 0)


# ------------------------------------------------------------------- the room
out.append(
    '<style>'
    '.ui{user-select:none;pointer-events:none}'
    '.mailbox{cursor:pointer}'
    '.mailbox .flag{transform-box:fill-box;transform-origin:left bottom}'
    '.flag{animation:wave 2.6s ease-in-out infinite}'
    '.mailbox:hover .body,.mailbox:focus-visible .body{filter:brightness(1.08)}'
    '.win-night,.sky-night{display:none}'
    '.is-night .win-night,.is-night .sky-night{display:inline}'
    '.is-night .win-day,.is-night .sky-day{display:none}'
    '#cursor{transition:transform .3s cubic-bezier(.3,1.4,.6,1)}'
    '.blink{animation:blink 1s steps(1) infinite}'
    '.tail{animation:blink 1.6s steps(1) infinite}'
    '.tail2{animation:blink 1.6s steps(1) -.8s infinite}'
    '.breathe{animation:breathe 3s ease-in-out infinite}'
    '.zzz{animation:steam 3.4s ease-out infinite both}'
    '.twinkle{animation:blink 2.4s steps(1) infinite}'
    '.steam{animation:steam 2s ease-out infinite both}'
    '.cloud{animation:drift 9s ease-in-out infinite alternate}'
    '@keyframes blink{50%{opacity:0}}'
    '@keyframes wave{50%{transform:rotate(-7deg)}}'
    '@keyframes steam{0%{transform:translateY(3px);opacity:0}45%{opacity:.85}'
    '100%{transform:translateY(-7px);opacity:0}}'
    '@keyframes breathe{50%{transform:translateY(1.2px)}}'
    '@keyframes drift{to{transform:translateX(14px)}}'
    '@media (prefers-reduced-motion:reduce){.blink,.tail,.tail2,.breathe,.zzz,.twinkle,.steam,'
    '.cloud,.flag{animation:none}.tail2{opacity:0}}'
    '</style>')

out.append('<defs>')
out.append(f'<clipPath id="screen-clip"><rect x="{SCREEN[0]}" y="{SCREEN[1]}" '
           f'width="{SCREEN[2]}" height="{SCREEN[3]}" rx="2"/></clipPath>')
out.append('<g id="px-glyphs">')
for ch in '0123456789:':
    out.append(f'<g id="px-{ch}"><path d="{px_path(ch)}" fill="currentColor"/></g>')
out.append('</g></defs>')

# wall and floor, with the grain of the boards and the light from the window
flat(-140, -140, 500, 290, 0, WALL)
flat(-140, -140, 500, 8, 0, WALL_SH)
for y in range(6, 144, 16):
    line(-140, y, 360, y, WALL_SH, 1.2)
    for x in range(-120, 340, 48):
        flat(x + ((y // 16) % 2) * 24, y + 6, 4, 4, 2, WALL_SH, 0.55)
flat(48, 18, 26, 126, 0, '#f7e7c8', 0.55)
flat(74, 18, 34, 126, 0, '#f7e7c8', 0.3)
flat(-140, 144, 500, 80, 0, FLOOR)
for y in range(148, 200, 13):
    line(-140, y, 360, y, FLOOR_SH, 1.6)
    for x in range(-130, 350, 58):
        flat(x + ((y // 13) % 3) * 14, y + 4, 7, 2, 1, FLOOR_SH, 0.5)
flat(-140, 140, 500, 6, 0, WOOD_L)
line(-140, 140, 360, 140, OUT, SW)
soft(-140, 146, 500, 8, 0)

# ------------------------------------------------------------------ the window
rr(9, 17, 52, 50, 5, WOOD)
rr(14, 22, 42, 40, 3, SKY_D, OUT, SW)
flat(14, 22, 42, 40, 3, SKY_D)
out.append('<g class="win-day">')
flat(14, 22, 42, 40, 3, '#f9ecd4')
disc(44, 31, 7, GOLD, 'none', 0)
blob(24, 33, 8, 4.5, '#fffdf7', 0.1, 8, 4, 'none', 0)
blob(31, 30, 6, 3.5, '#fffdf7', 0.1, 8, 6, 'none', 0)
curve('M14 56L20 46h6v6h5v-9h8v10h4v-7h6v4h5v6Z', SAND_SH, OUT, 1.6)
out.append('</g>')
out.append('<g class="win-night">')
flat(14, 22, 42, 40, 3, SKY_N)
disc(42, 32, 6, '#f2e7c2', 'none', 0)
disc(45, 30, 5.4, SKY_N, 'none', 0)
for x, y in ((21, 28), (27, 38), (35, 26), (22, 46), (49, 40), (31, 48)):
    out.append(f'<circle cx="{x}" cy="{y}" r="1" fill="#f7f2df" class="twinkle"/>')
curve('M14 56L20 46h6v6h5v-9h8v10h4v-7h6v4h5v6Z', '#241f36', OUT, 1.6)
out.append('</g>')
line(35, 22, 35, 62, WOOD_L, 2.4)
line(14, 42, 56, 42, WOOD_L, 2.4)
rr(6, 64, 58, 5, 2.5, WOOD_L)
soft(6, 70, 58, 4, 2)

# the curtains, and the rod they hang from
rr(2, 11, 64, 3.4, 1.7, WOOD_D)
for rx in (6, 20, 34, 48, 60):
    out.append(f'<circle cx="{rx}" cy="12.7" r="2" fill="{WOOD_L}" stroke="{OUT}" stroke-width="1.6"/>')
for side in (0, 1):
    x = 4 if side == 0 else 48
    d = (f'M{x} 15Q{x + 2} 40 {x - 1} 66Q{x + 6} 62 {x + 9} 66Q{x + 10} 40 {x + 11} 15Z'
         if side == 0 else
         f'M{x + 12} 15Q{x + 11} 40 {x + 13} 66Q{x + 7} 62 {x + 4} 66Q{x + 3} 40 {x + 2} 15Z')
    curve(d, TERRA, OUT, SW)
    curve(f'M{x + 4} 20Q{x + 5} 44 {x + 3} 62' if side == 0 else
          f'M{x + 9} 20Q{x + 8} 44 {x + 10} 62', 'none', TERRA_SH, 1.8)

# the pot on the sill
rr(45, 55, 10, 9, 2.5, TERRA)
flat(45, 55, 10, 2.4, 1.2, TERRA_SH)
blob(50, 49, 6, 5, LEAF, 0.16, 8, 21)
blob(46, 52, 4, 3.2, LEAF_L, 0.16, 7, 22)
blob(55, 51, 3.6, 3, LEAF_SH, 0.12, 7, 23)

# ------------------------------------------------------------------- the wall
# a photo above the clock
rr(22, 67, 19, 16, 2.5, WOOD)
flat(24.5, 69.5, 14, 11, 1.6, SAND)
flat(24.5, 69.5, 14, 5, 1.6, '#bcd0d6')
flat(24.5, 74.5, 14, 6, 1.6, OLIVE)
curve('M24.5 80Q31 74 38.5 80Z', '#8fae8a', 'none', 0)
line(31.5, 61, 31.5, 67, WOOD_L, 1.6)

# the framed picture, with a little landscape in it
rr(85, 16, 32, 24, 3, WOOD)
flat(88, 19, 26, 18, 2, SAND)
flat(88, 19, 26, 5, 2, '#f7ecd2')
curve('M88 37v-6l5-6 4 4 5-8 6 9 6-4v11Z', FLOOR, OUT, 1.6)
disc(105, 24, 3.2, TERRA, 'none', 0)

# the light switch, and a note taped beside it
rr(60.5, 51, 9.5, 13, 2.4, SAND)
flat(62, 52.4, 6.5, 1.6, 0.8, '#fdf4e2')
rr(62.4, 55.4, 5.7, 6.4, 1.6, CREAM)
flat(63.6, 57.4, 3.3, 2.6, 1.2, WOOD_D)
flat(64.2, 58, 2, 1, 0.5, GOLD, 0.9)
rr(7, 70, 15, 11, 1.4, CREAM, OUT, 1.4)
line(8.4, 73, 20.4, 73, SAND_SH, 1.4)
for i, y in enumerate((76, 78.2)):
    line(9.6, y, 18.4 - i * 2.4, y, SAND_SH, 1.4)
disc(14.2, 70.8, 1, TERRA, 'none', 0)

# the hanging plant
line(129, 4, 129, 12, WOOD_D, 2)
rr(121, 12, 16, 7, 3, TERRA)
flat(121, 12, 16, 2, 1, TERRA_SH)
for i, (bx, by, rx, ry, s) in enumerate(((121, 20, 5, 7, 31), (128, 22, 4, 8, 32),
                                         (135, 19, 4, 6, 33), (124, 27, 3.4, 6, 34),
                                         (133, 28, 3, 5, 35))):
    blob(bx, by, rx, ry, LEAF if i % 2 else LEAF_L, 0.2, 8, s)

# headphones on a hook
line(203, 50, 203, 56, WOOD_L, 2)
curve('M196 62Q196 50 203 50Q210 50 210 62', 'none', OUT, 3.4)
rr(193, 62, 6, 9, 3, '#3d4257', DARK, 2)
rr(207, 62, 6, 9, 3, '#3d4257', DARK, 2)
flat(194.4, 63.4, 3, 3, 1.4, '#5d6480')
flat(208.4, 63.4, 3, 3, 1.4, '#5d6480')

# -------------------------------------------------------------------- the shelf
soft(148, 46, 60, 5)
rr(148, 40, 58, 5, 2, WOOD_L)
line(148, 40, 206, 40, OUT, SW)
for bx, bh, bc in ((152, 15, TERRA), (157, 18, OLIVE), (162, 13, GOLD),
                   (167, 17, CREAM), (172, 14, '#7e8fa8')):
    rr(bx, 40 - bh, 4.4, bh, 1.2, bc)
rr(183, 30, 14, 10, 2, WOOD_D)
flat(185, 32, 10, 3, 1, WOOD_L)
for yy in (36.5, 38):
    line(185, yy, 195, yy, WOOD_L, 1.2)
rr(199, 31, 9, 9, 2, TERRA)
blob(202, 26, 5, 5, LEAF, 0.18, 8, 41)
blob(206, 24, 4, 4.4, LEAF_L, 0.18, 8, 42)

# the print on the right-hand wall
rr(160, 50, 32, 24, 3, WOOD)
flat(163, 53, 26, 18, 2, SAND)
flat(163, 53, 26, 6, 2, '#f7ecd2')
blob(172, 66, 8, 6, LEAF, 0.1, 9, 51, 'none', 0)
flat(163, 68, 26, 6, 2, '#e4d7bb')
flat(163, 68, 26, 2, 2, OLIVE, 0.5)
disc(184, 58, 3.4, GOLD, OUT, 1.6)

# -------------------------------------------------------------------- the desk
soft(12, 116, 196, 6)
rr(14, 106, 192, 10, 3.5, WOOD_L)
flat(16, 108, 188, 3, 1.6, '#c08b60')
line(18, 112, 202, 112, WOOD, 1.4)
for x, w in ((24, 34), (62, 24), (92, 40), (138, 20), (162, 30)):
    line(x, 114, x + w, 114, WOOD, 2)
rr(18, 114, 8, 50, 2.5, WOOD)
rr(194, 114, 8, 50, 2.5, WOOD)
# the shade under the desk, so the wall does not show through as a bright band
flat(26, 116, 168, 28, 0, '#d9bb92')
flat(26, 116, 168, 10, 0, '#ccac81')
flat(26, 116, 168, 3.5, 0, '#bb9a6f')
flat(26, 132, 168, 12, 0, '#e0c49c')
curve('M166 116q-5 9 -1 15q3.4 5.6 -3.4 8.4q-7 2.8 -5.6 10', 'none', '#5b4a3c', 1.9)
curve('M158 146q6 2 12 0', 'none', '#5b4a3c', 3.4)
for by, bw, bc in ((140, 14, TERRA), (137, 12, OLIVE)):
    rr(100, by, bw, 3.6, 1.6, bc)
rr(28, 118, 34, 15, 2.5, WOOD)
flat(30, 120, 30, 3, 1.2, WOOD_L, 0.6)
rr(42, 125, 9, 2.6, 1.3, GOLD)

# the monitor, with the walk inside it
soft(70, 96, 80, 6)
rr(67, 43, 86, 58, 6, WOOD)
flat(70, 46, 80, 4, 2, WOOD_L)
rr(71, 47, 78, 50, 4, WOOD_D, OUT, SW)
rr(SCREEN[0] - 1, SCREEN[1] - 1, SCREEN[2] + 2, SCREEN[3] + 2, 2, DARK, OUT, SW)
rr(101, 100, 14, 7, 2, '#7a4a2e')
flat(103, 101, 10, 2, 1, WOOD_L, 0.5)
# the webcam, clipped to the top of the bezel
rr(135, 37, 13, 13, 3, GOLD, OUT, 2)
flat(137, 39, 9, 2, 1, '#fadf9f')
disc(140, 43, 1.5, OUT, 'none', 0)
disc(146, 43, 1.5, OUT, 'none', 0)
curve('M139 46Q141.5 48 144 46', 'none', OUT, 1.8)
# a power light, and the screws nobody looks at
disc(140, 95, 1.6, GOLD, 'none', 0)
for cx, cy in ((72, 48), (148, 48), (72, 94), (148, 94)):
    disc(cx, cy, 1, '#5b3a26', 'none', 0)

# ------------------------------------------------------------- inside the glass
out.append('<g clip-path="url(#screen-clip)">')
out.append(f'<image id="w-sky" x="{SCREEN[0] - 1}" y="{SCREEN[1] - 1}" width="{SCREEN[2] + 2}" '
           f'height="{SCREEN[3] + 2}" preserveAspectRatio="none" href="assets/svg/lane-sky.svg"/>')
out.append(f'<g transform="translate({SCREEN[0]} {SCREEN[1]})">')
out.append('<g id="w-hills"><image x="0" y="0" width="176" height="42" '
           'preserveAspectRatio="none" href="assets/svg/lane-hills.svg"/></g>')
out.append('<g id="w-field"><image x="0" y="0" width="288" height="42" '
           'preserveAspectRatio="none" href="assets/svg/lane-field.svg"/>')

# the mailbox at the end of the road, in world units -- small, because it is a
# mailbox at the end of a lane, not a monument
MB = 263.5
out.append('<g id="mailbox" class="mailbox" role="button" tabindex="0" aria-haspopup="dialog" '
           'aria-expanded="false" aria-label="Open the mailbox">')
flat(MB + 0.8, 41.2, 9.4, 2.2, 1.1, '#2f4a37', 0.45)
rr(MB + 4.4, 34, 2.8, 8, 1.2, '#7a4a2e')
flat(MB + 4.6, 34.4, 0.9, 7.2, 0.45, '#a9744f')
curve(f'M{MB} 34.2L{MB} 29.6Q{MB} 27.2 {MB + 2.6} 27.2H{MB + 7.2}'
      f'Q{MB + 9.8} 27.2 {MB + 9.8} 29.6V34.2Z', TERRA, OUT, 1.9)
flat(MB + 0.9, 28.7, 8, 1.5, 0.4, TERRA_SH)
curve(f'M{MB + 0.8} 28.8Q{MB + 4.9} 27.8 {MB + 9} 28.8', 'none', '#e07f63', 1.2)
curve(f'M{MB + 2.7} 30.9H{MB + 7.1}', 'none', '#7c2f22', 1.9)
rr(MB + 0.7, 32, 2.4, 1.4, 0.7, GOLD, OUT, 1.2)
out.append('<g class="flag">')
line(MB + 9.3, 26.2, MB + 9.3, 33.2, OUT, 1.8)
curve(f'M{MB + 9.3} 26.2H{MB + 12.9}V{MB * 0 + 29.2}H{MB + 9.3}Z', GOLD, OUT, 1.7)
out.append('</g>')
out.append('</g>')

# the pointer: it walks with the ground, then lands on the box
out.append('<g id="cursor" transform="translate(24 32)">')
curve('M0 0L0 7.4L1.9 5.6L3.2 8.6L4.6 8L3.3 5.1L5.7 5.1Z', CREAM, OUT, 1.6)
out.append('</g>')
out.append('</g>')   # the field
out.append('</g>')   # the walk
out.append('</g>')   # the glass

# ------------------------------------------------------------- things on the desk
# the keyboard, in front of the desk lip so it reads as nearest to you
rr(74, 99.5, 46, 8, 2.6, WOOD_L)
flat(76, 101, 42, 5, 1.6, '#c08b60')
for i in range(10):
    flat(77.4 + i * 3.7, 101.6, 2.6, 2.2, 0.8, CREAM)
flat(78.6, 104.2, 15, 1.8, 0.8, CREAM)
for i in range(6):
    flat(96 + i * 3.7, 104.2, 2.6, 1.8, 0.8, CREAM)
flat(76, 106.6, 42, 1.6, 0.6, '#8a5a3b')
rr(64, 94, 10, 12, 2.4, CREAM)
flat(64, 94, 10, 2.4, 1.2, '#fffaf0')
flat(64, 100, 10, 2.6, 1, TERRA)
curve('M74 97Q79 97 79 100Q79 103 74 103', 'none', OUT, 2)
out.append('<g class="steam">')
blob(68, 89, 1.6, 2.4, '#fffdf4', 0.1, 7, 61, 'none', 0)
blob(71, 85, 1.4, 2, '#fffdf4', 0.1, 7, 62, 'none', 0)
out.append('</g>')
# a pad and a pencil
rr(30, 108, 22, 7, 2, CREAM)
flat(32, 110, 18, 1.4, 0.7, SAND_SH)
flat(32, 112.4, 13, 1.4, 0.7, SAND_SH)
rr(54, 109, 13, 3.4, 1.7, GOLD)
curve('M67 109L71 110.7L67 112.4Z', '#e8a08a', OUT, 1.4)
# the cat, asleep beside the keyboard
# -- the body, breathing, with a tail that comes round the front
out.append('<g class="tail">')
# the tail goes on first, so only the part that leaves the body is seen
curve('M190 104Q207 106.5 206 99.4Q205 94.4 198.4 95.4', 'none', OUT, 6.6)
curve('M190 104Q207 106.5 206 99.4Q205 94.4 198.4 95.4', 'none', FUR, 3.8)
out.append('</g>')
out.append('<g class="breathe">')
blob(178, 99, 24, 10, FUR, 0.05, 11, 71)
for sx, sy in ((172, 92.4), (180, 91.6), (188, 92.4)):
    curve(f'M{sx} {sy}q1.6 2.6 0 5', 'none', FUR_SH, 1.8)
out.append('</g>')
# -- the head, sitting on the front of the body
blob(156, 96.5, 11.5, 10, FUR, 0.03, 12, 72)
curve('M147.6 88.4L147 81.4L153.4 85.6Z', FUR, OUT, 2)
curve('M164.4 88.4L165.6 81.2L169 87.2Z', FUR, OUT, 2)
curve('M149.2 85.2L149.4 82.4L152 84.8Z', '#e8a08a', 'none', 0)
curve('M166.6 85.2L166.8 82.6L168.2 84.8Z', '#e8a08a', 'none', 0)
for ex in (150.6, 160.4):
    curve(f'M{ex} 94.2q2.2 2.4 4.4 0', 'none', OUT, 1.9)
curve('M154.6 97.4H157.4L156 98.9Z', '#b4564f', 'none', 0)
curve('M154.4 100.1q1.6 1.5 3.2 0', 'none', OUT, 1.5)
for wy, dx in ((94.6, 0), (96.8, 0.7), (99, 1.4)):
    line(145.4, wy, 140.6, wy - dx, OUT, 1.1)
flat(149.4, 96.6, 3.4, 2, 1, '#e8a08a', 0.55)
flat(159.8, 96.6, 3.4, 2, 1, '#e8a08a', 0.55)
curve('M151.4 88.2q2 -1.4 4 0M157 87.6q1.8 -1.2 3.6 0', 'none', FUR_SH, 1.6)
out.append('<g class="zzz">')
px('Z', 168, 79, WOOD)
out.append('</g>')
out.append('<g class="zzz" style="animation-delay:1.2s">')
px('Z', 175, 70, WOOD_L)
out.append('</g>')

# --------------------------------------------------------------------- the clock
rr(16, 80, 47, 28, 4, WOOD)
flat(18, 82, 43, 3, 1.6, WOOD_L)
rr(20, 84, 39, 20, 2.4, DARK, OUT, SW)
out.append(f'<g id="clock-h" transform="translate(23 87)" fill="{GOLD}">'
           f'<use href="#px-0"/><use href="#px-0" x="6"/></g>')
out.append('<g class="blink">'
           '<rect x="36" y="89" width="1.6" height="1.6" fill="#f3c669"/>'
           '<rect x="36" y="92.4" width="1.6" height="1.6" fill="#f3c669"/></g>')
out.append(f'<g id="clock-m" transform="translate(40 87)" fill="{GOLD}">'
           f'<use href="#px-0"/><use href="#px-0" x="6"/></g>')
out.append('<g transform="translate(24 96) scale(.66)">')
px('PH ', 0, 0, CREAM_SH)
out.append('<g id="ampm-am">' + f'<path d="{px_path("AM", 18, 0)}" fill="{CREAM_SH}"/></g>')
out.append('<g id="ampm-pm" style="display:none">' + f'<path d="{px_path("PM", 18, 0)}" '
           f'fill="{CREAM_SH}"/></g>')
out.append('</g>')

# --------------------------------------------------------------- the floor kit
# the system unit: a tower standing on the floor, front panel facing us
soft(144, 158, 52, 6)
rr(146, 122, 46, 38, 4, SAND)
flat(148, 124, 42, 5, 2, '#fdf4e2')
flat(148, 155, 42, 2.4, 1, SAND_SH)
flat(147, 125, 4.5, 31, 2, '#e3cba6')
flat(147, 125, 4.5, 7, 2, '#efdcbc')
# a recessed vent grille, so the front panel is not a sheet of ruled paper
rr(150.5, 126.8, 25.5, 8.4, 1.8, '#e3cba6', OUT, 1.4)
for i in range(4):
    flat(152.2, 128.2 + i * 1.9, 22, 1.0, 0.5, '#c6a97f')
rr(179, 126.6, 11, 3.4, 1.2, '#e3cba6')
flat(180.4, 127.6, 3.4, 1.4, 0.7, '#cbb08a')
disc(188, 128.3, 0.8, GOLD, 'none', 0)
# the power button, and two ports below it
rr(179, 134, 10, 10, 4, '#e3cba6')
disc(184, 139, 3.1, WOOD_D, OUT, 1.6)
disc(184, 139, 1.7, GOLD, 'none', 0)
curve('M182.9 137.6a2 2 0 0 1 2.2 2.2', 'none', GOLD_SH, 1.3)
rr(151, 137, 11, 3.6, 1.2, WOOD_D)
flat(152.4, 138.1, 3.6, 1.4, 0.6, DARK)
flat(157.2, 138.1, 2.6, 1.4, 0.6, DARK)
rr(151, 143.4, 11, 3.6, 1.2, WOOD_D)
disc(153.4, 145.2, 0.85, GOLD, 'none', 0)
disc(157.4, 145.2, 0.85, '#8fae8a', 'none', 0)
# a badge, because every tower has one
rr(152, 150.4, 13, 4, 1.2, '#e3cba6', OUT, 1.4)
flat(154, 151.6, 4, 1.4, 0.7, '#cbb08a')
flat(159, 151.6, 4, 1.4, 0.7, '#cbb08a')
for cx, cy in ((149.4, 125.8), (188.6, 125.8), (149.4, 156), (188.6, 156)):
    disc(cx, cy, 0.85, '#b99268', 'none', 0)

# the box, the bin, the books, the slippers
rr(70, 138, 28, 14, 2.4, SAND)
flat(83, 138, 4, 14, 0, '#e0c9a4')
line(70, 145, 98, 145, SAND_SH, 1.6)
rr(116, 130, 16, 19, 3, OLIVE)
rr(114, 128, 20, 4, 2, OLIVE)
flat(118, 134, 12, 1.6, 0.8, OLIVE_SH)
soft(114, 149, 22, 4, 2)
for y, w, f in ((176, 22, TERRA), (172, 20, OLIVE), (168, 21, '#8fae8a'), (164, 17, CREAM)):
    rr(27, y - 3, w, 4, 1.6, f)
rr(45, 160, 4, 15, 2, WOOD_D)
for sx in (56, 66):
    blob(sx, 172, 8, 4, TERRA, 0.1, 8, sx, OUT, 2)

# the rug
rr(42, 152, 100, 17, 7, TERRA)
flat(46, 155, 92, 11, 5, CREAM_SH)
flat(50, 157.5, 84, 6, 3, SAND_SH)
for i in range(9):
    flat(53 + i * 9.6, 158.4, 4.2, 3.4, 1, TERRA if i % 2 == 0 else OLIVE, 0.85)
for i in range(8):
    flat(56 + i * 10, 155.2, 3, 0.9, 0.4, TERRA_SH, 0.7)
    flat(56 + i * 10, 164.4, 3, 0.9, 0.4, TERRA_SH, 0.7)
for i in range(5):
    out.append(f'<circle cx="{60 + i * 17}" cy="164.4" r="1.6" fill="{CREAM}"/>')
line(42, 169, 142, 169, OUT, 1.4)

# the floor plant
soft(4, 158, 22, 5, 3)
rr(6, 148, 18, 16, 3, TERRA)
flat(8, 150, 14, 3, 1.4, TERRA_SH)
line(15, 148, 15, 120, LEAF_SH, 2.4)
for bx, by, rx, ry, s in ((9, 130, 7, 5, 81), (21, 126, 7, 6, 82), (13, 118, 6, 5, 83),
                          (20, 138, 6, 5, 84)):
    blob(bx, by, rx, ry, LEAF if s % 2 else LEAF_L, 0.18, 8, s)

# ------------------------------------------------------------------ the lights
curve('M-6 10Q40 26 96 12T214 20', 'none', WOOD_D, 2)
for i, x in enumerate(range(8, 210, 17)):
    y = 12 + abs(math.sin(i * 0.8)) * 9
    line(x, y - 4, x, y, WOOD_D, 1.4)
    out.append(f'<circle cx="{x}" cy="{y + 2}" r="2.6" fill="{GOLD}" stroke="{OUT}" stroke-width="1.6" '
               f'class="twinkle" style="animation-delay:-{i * 0.2:.1f}s"/>')

# dust in the light
for dx, dy, o in ((54, 34, .8), (60, 46, .55), (56, 62, .7), (63, 78, .45)):
    out.append(f'<circle cx="{dx}" cy="{dy}" r="1.3" fill="#fffdf4" opacity="{o}" class="mote"/>')

# ---------------------------------------------------------------- ship it
body = '\n'.join(out)
scene = (f'<svg xmlns="http://www.w3.org/2000/svg" id="scene" class="scene" width="{SCENE[2]}" '
         f'height="{SCENE[3]}" viewBox="{" ".join(str(v) for v in SCENE)}" '
         f'role="img" aria-label="A cartoon room: a desk with a computer whose screen shows a '
         f'country road ending at a mailbox, a sleeping cat, and a clock showing the time in the '
         f'Philippines">\n{body}\n</svg>')

root = pathlib.Path(__file__).resolve().parent.parent
(root / 'assets/svg/scene-room.svg').write_text(scene + '\n')

word = 'MY WORKS'
(root / 'assets/svg/word-my-works.svg').write_text(
    f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {px_width(word)} 7" '
    f'role="img" aria-label="My works"><path d="{px_path(word)}" fill="#e8c39e"/></svg>\n')

(root / 'assets/svg/favicon.svg').write_text(
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16" width="16" height="16">'
    f'<rect width="16" height="16" rx="4" fill="{OUT}"/>'
    f'<path d="M4 7.6V5.4Q4 4 5.4 4h5.2Q12 4 12 5.4v2.2z" fill="{TERRA}"/>'
    f'<rect x="7.3" y="7.6" width="1.4" height="4.4" fill="{WOOD}"/>'
    f'<path d="M11.6 4.2h1.6v2.2h-1.6z" fill="{GOLD}"/></svg>\n')

page = root / 'index.html'
html = page.read_text()
start = html.index('<!-- scene:start -->')
end = html.index('<!-- scene:end -->')
html = html[:start] + '<!-- scene:start -->\n' + scene + '\n' + html[end:]
page.write_text(html)
print('scene-room.svg:', len(body), 'elements;', len(html), 'bytes of index.html')
