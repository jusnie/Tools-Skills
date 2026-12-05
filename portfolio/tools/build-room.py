#!/usr/bin/env python3
"""Builds the pixel room as a static SVG and splices it into index.html.

This is the DeskHero scene from the Next.js version, ported to plain SVG: every
coordinate, colour and outline rule is the original's, so the monitor, the desk
and the wall clock sit exactly where they did. Two things changed on purpose:

  * the monitor no longer shows falling code, it shows the home screen (a grass
    wallpaper with folders), and the folders are real links;
  * `#cursor` is the pointer that main.js walks from folder to folder.

Run:  python3 tools/build-room.py
"""
import pathlib

INK = '#2b1a10'
WALL, WALL_D, WALL_DD = '#d9b48c', '#cfa67c', '#c49a70'
FLOOR, FLOOR_D, FLOOR_L = '#8a5a3b', '#6b422a', '#9c6a47'
WOOD, WOOD_D, WOOD_M, WOOD_L = '#7a4a2e', '#4a2f1e', '#5c3a24', '#a9744f'
CREAM, CREAM_D, CREAM_DD = '#f6e3c5', '#e8c39e', '#e0ac78'
TERRA, TERRA_D = '#a9503a', '#8a3a2a'
OLIVE, OLIVE_L = '#6f7a45', '#8a9a55'
MOSS, MOSS_D = '#557759', '#456349'
BARK = '#4a3a2c'
LEAF = '#2c4a38'
GOLD, GOLD_L, GLOW = '#f0c070', '#fff1c9', '#fff8ea'
SAND, SAND_D = '#f0d9b5', '#c8915f'
FUR, STRIPE = '#c8915f', '#8a5a3b'
# extra tones, so big surfaces can be shaded instead of flat
WALL_L, WALL_SH = '#e4c49f', '#c2946b'
FLOOR_SH, FLOOR_LL = '#5b3620', '#b07b52'
WOOD_SH = '#3a2417'
TERRA_L = '#c8603f'
OLIVE_D = '#57613a'
PLASTIC, PLASTIC_L = '#3b4150', '#596174'

SCENE = (6, 6, 208, 176)          # what the hero frames when it is zoomed out
SCREEN = (74, 50, 72, 42)         # the monitor's picture, and where the zoom ends
UI = 'font-family="VT323, Courier New, monospace" '

out = []


def R(x, y, w, h, f, cls='', style=''):
    a = f' x="{x}" y="{y}" width="{w}" height="{h}" fill="{f}"'
    if cls:
        a += f' class="{cls}"'
    if style:
        a += f' style="{style}"'
    out.append(f'<rect{a}/>')


def P(d, f, cls='', style=''):
    a = f' d="{d}" fill="{f}"'
    if cls:
        a += f' class="{cls}"'
    if style:
        a += f' style="{style}"'
    out.append(f'<path{a}/>')


def disc(cx, cy, r, f):
    for dy in range(-r, r + 1):
        half = int((r * r - dy * dy) ** 0.5)
        R(cx - half, cy + dy, half * 2 + 1, 1, f)


def sprite(parts, line=INK):
    """Rectangles with the same 1px dark outline the Next.js Sprite drew."""
    for p in parts:
        R(p[0] - 1, p[1], p[2] + 2, p[3], line)
        R(p[0], p[1] - 1, p[2], p[3] + 2, line)
    for p in parts:
        R(p[0], p[1], p[2], p[3], p[4])


# ---------------------------------------------------------------- 5 x 7 font
# Straight out of components/PixelText.js so the room's lettering is identical.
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


def px(text, x, y, fill):
    P(px_path(text, x, y), fill)


def px_width(text):
    return len(text) * 6 - 1


# ---------------------------------------------------------------- the desk icons
# Each icon is a character grid; one character is one unit, which is one screen
# pixel once the hero is zoomed in (about 20px on a laptop).
CURSOR = ('kk...', 'kwk..', 'kwwk.', 'kwwwk', 'kwwkk', 'kwk..', 'kk...')


def grid(x, y, rows, colours, line=INK):
    """Emit an icon grid as merged horizontal runs, one rect per run."""
    for r, row in enumerate(rows):
        start, ch = None, None
        for c, cell in enumerate(row + '.'):
            if cell != ch:
                if ch is not None and ch != '.':
                    R(x + start, y + r, c - start, 1, line if ch == 'k' else colours[ch])
                start, ch = c, cell


# ---------------------------------------------------------------- the room
out.append(
    '<style>'
    '.ui{font-family:VT323,Courier New,monospace;letter-spacing:.02px;text-transform:uppercase;'
    'user-select:none;pointer-events:none}'
    '.mailbox{cursor:pointer}'
    '.mailbox .flag{transform-box:fill-box;transform-origin:left bottom}'
    '.flag{animation:wave 2.4s steps(2,end) infinite}'
    '@keyframes wave{50%{transform:rotate(-8deg)}}'
    '.mailbox:hover .body,.mailbox:focus-visible .body{filter:brightness(1.08)}'
    '.win-night,.sky-night{display:none}'
    '.is-night .win-night,.is-night .sky-night{display:inline}'
    '.is-night .win-day,.is-night .sky-day{display:none}'
    '#cursor{transition:transform .16s steps(3,end)}'
    '.blink{animation:blink 1s steps(1) infinite}'
    '.tail{animation:blink 1.6s steps(1) infinite}'
    '.tail2{animation:blink 1.6s steps(1) -.8s infinite}'
    '.breathe{animation:breathe 3s steps(1) infinite}'
    '.zzz{animation:steam 3s steps(6) infinite both}'
    '.twinkle{animation:blink 2.4s steps(1) infinite}'
    '.steam{animation:steam 1.8s steps(5) infinite both}'
    '.cloud{animation:drift 8s steps(16) infinite alternate}'
    '@keyframes blink{50%{opacity:0}}'
    '@keyframes steam{0%{transform:translateY(2px);opacity:0}40%{opacity:.9}'
    '100%{transform:translateY(-6px);opacity:0}}'
    '@keyframes breathe{50%{transform:translateY(1px)}}'
    '@keyframes drift{to{transform:translateX(12px)}}'
    '@media (prefers-reduced-motion:reduce){.blink,.tail,.tail2,.breathe,.zzz,.twinkle,.steam,'
    '.cloud{animation:none}.tail2{opacity:0}}'
    '</style>')

out.append('<defs>')
out.append('<pattern id="wall" width="16" height="16" patternUnits="userSpaceOnUse">'
           f'<rect width="16" height="16" fill="{WALL}"/><rect width="2" height="16" fill="{WALL_D}"/>'
           f'<path d="M9 3h1v1h1v1h-1v1H9V5H8V4h1zM9 11h1v1H9z" fill="{WALL_DD}"/></pattern>')
out.append('<pattern id="floor" width="48" height="16" patternUnits="userSpaceOnUse" y="144">'
           f'<rect width="48" height="16" fill="{FLOOR}"/>'
           f'<path d="M0 0h48v1H0zM0 8h48v1H0zM12 1h1v7h-1zM36 9h1v7h-1z" fill="{FLOOR_D}"/>'
           f'<path d="M18 3h8v1h-8zM2 12h6v1H2z" fill="{FLOOR_L}"/></pattern>')
# half-tone and quarter-tone dithers: the lighting is blended, never a gradient
for pid, colour, step in (('d-sh', '#2b1a10', 1), ('d-sh4', '#2b1a10', 2),
                          ('d-lt', WALL_L, 1), ('d-lt4', WALL_L, 2),
                          ('d-fl', FLOOR_SH, 1), ('d-warm', GLOW, 2)):
    out.append(f'<pattern id="{pid}" width="2" height="2" patternUnits="userSpaceOnUse">')
    out.append(f'<rect width="1" height="1" fill="{colour}"/>')
    if step == 1:
        out.append(f'<rect x="1" y="1" width="1" height="1" fill="{colour}"/>')
    out.append('</pattern>')
out.append(f'<clipPath id="screen-clip"><rect x="{SCREEN[0]}" y="{SCREEN[1]}" width="{SCREEN[2]}" height="{SCREEN[3]}"/></clipPath>')
out.append('<g id="px-glyphs">')
for ch, rows in G.items():
    if ch == ' ':
        continue
    out.append(f'<g id="px-{ch}"><path d="{px_path(ch)}"/></g>')
out.append('</g>')
out.append('</defs>')

# wall, floor, skirting
R(-600, -600, 1400, 744, 'url(#wall)')
R(-600, 144, 1400, 700, 'url(#floor)')
R(-600, 140, 1400, 4, WOOD_L)
R(-600, 144, 1400, 2, WOOD_D)

# the room is lit from one side: light pooling on the plaster by the window, and
# contact shadows kept to two or three pixels under everything that stands
R(56, 24, 3, 84, 'url(#d-lt4)')
R(59, 24, 2, 84, 'url(#d-lt4)')
# shelf, frames, and the print on the right wall
R(150, 44, 56, 1, 'url(#d-sh)')
R(150, 45, 56, 3, 'url(#d-sh4)')
R(89, 37, 24, 1, 'url(#d-sh4)')
R(161, 73, 30, 1, 'url(#d-sh)')
R(161, 74, 30, 3, 'url(#d-sh4)')
# the desk, and the things resting on it
R(14, 118, 192, 1, 'url(#d-sh)')
R(16, 119, 188, 3, 'url(#d-sh4)')
R(70, 108, 80, 1, 'url(#d-sh4)')
R(150, 108, 52, 1, 'url(#d-sh4)')
R(28, 130, 34, 1, 'url(#d-sh)')

# string lights: 24 bulbs, each one twinkling out of step with its neighbours
for i in range(24):
    x, y = -10 + i * 11, 6 + [0, 3, 4, 3][i % 4]
    R(x, y, 11, 1, WOOD_M)
    R(x + 4, y + 1, 3, 4, GOLD if i % 2 else GOLD_L, 'twinkle', f'animation-delay:{"%.1f" % (-(i % 3) * 0.8)}s')

# window, with a Philippine day behind it or a night sky
sprite([[12, 20, 46, 44, WOOD]])
R(15, 23, 40, 38, '#3b2a3f', 'win-night')
R(15, 23, 40, 38, CREAM, 'win-day')
out.append('<g class="win-night">')
P('M42 27h6v1h2v2h1v6h-1v2h-2v1h-6v-1h3v-2h2v-6h-2v-2h-3z', GOLD_L)
for i, (x, y) in enumerate([(19, 27), (28, 34), (22, 44), (47, 45), (37, 25)]):
    R(x, y, 1, 1, GLOW, 'twinkle', f'animation-delay:{"%.1f" % (-i * 0.5)}s')
out.append('</g>')
out.append('<g class="win-day">')
R(44, 27, 7, 7, GOLD)
out.append('<g class="cloud">')
R(18, 32, 12, 3, GLOW)
R(21, 29, 6, 3, GLOW)
out.append('</g>')
out.append('</g>')
# skyline: buildings, dark by day and lit by night
P('M15 61V50h6v4h4v-9h8v11h5v-6h7v3h4v-7h6v15z', '#b9906b', 'sky-day')
P('M15 61V50h6v4h4v-9h8v11h5v-6h7v3h4v-7h6v15z', '#1d1220', 'sky-night')
for x, y in [(27, 48), (30, 52), (41, 53), (51, 50), (17, 53)]:
    R(x, y, 1, 2, GOLD, 'sky-night')
R(34, 23, 2, 38, WOOD)
R(15, 41, 40, 2, WOOD)
sprite([[10, 65, 50, 3, WOOD_L]])

# a bird goes past the window, on the outside of the glass
P('M22 30h1v1h1v-1h1v1h1v1h-1v1h-1v-1h-1v1h-1v-1h-1z', '#7a6852', 'sky-day')

# the curtain rod, with its rings
for x in range(9, 61, 6):
    R(x, 15, 2, 2, WOOD_L)
    R(x, 15, 2, 1, '#c99a6e')

# a small pot on the sill, in front of the pane
sprite([[46, 58, 8, 7, TERRA]])
R(45, 57, 10, 2, '#c8603f')
sprite([[43, 50, 4, 7, OLIVE], [50, 48, 4, 9, OLIVE_L], [47, 45, 4, 7, OLIVE]])
# curtains, and their folds
sprite([[8, 17, 8, 30, TERRA], [8, 47, 5, 18, TERRA], [54, 17, 8, 30, TERRA], [57, 47, 5, 18, TERRA], [6, 15, 58, 3, WOOD_D]])
P('M10 20h1v26h-1zM13 20h1v26h-1zM57 20h1v26h-1zM60 20h1v26h-1z', TERRA_D)

# a small photo on the wall between the frame and the shelf, hung on a nail
sprite([[23, 68, 17, 14, WOOD]])
R(25, 70, 13, 10, SAND)
R(25, 70, 13, 3, '#b9c9cf')
R(25, 73, 13, 4, '#8fa3a8')
R(25, 77, 13, 3, MOSS)
R(30, 72, 3, 4, '#c8603f')
R(29, 73, 2, 2, GOLD)
R(25, 70, 13, 1, CREAM)
R(31, 63, 1, 5, '#8a8f98')
R(30, 62, 3, 1, '#8a8f98')

# the light switch, inside the door frame of the room
sprite([[62, 54, 7, 9, CREAM]])
R(64, 56, 3, 5, SAND_D)
R(64, 57, 3, 2, WOOD_D)
R(62, 54, 7, 1, GLOW)

# framed picture: a little landscape, because every wall has one
sprite([[86, 18, 30, 22, WOOD]])
R(89, 21, 24, 16, SAND)
P('M89 37v-4h3v-3h3v-3h1v1h2v-1h1v3h3v3h2v-5h1v-1h2v2h3v5h2v4z', FLOOR)
R(92, 23, 4, 4, '#c8603f')

# shelf: books, a record, a plant
sprite([[146, 42, 56, 3, FLOOR]])
sprite([[150, 28, 4, 13, TERRA], [155, 31, 4, 10, SAND_D], [160, 29, 5, 12, SAND], [166, 33, 3, 8, OLIVE], [170, 27, 4, 14, WOOD]])
for x in (150, 155, 160, 170):
    R(x, 34, 5 if x == 160 else 4, 1, WOOD_D)
sprite([[187, 34, 10, 7, TERRA], [190, 26, 4, 7, OLIVE], [186, 28, 3, 4, OLIVE_L], [195, 24, 3, 6, OLIVE_L]])
R(150, 45, 2, 5, WOOD_D)
R(196, 45, 2, 5, WOOD_D)

# a speaker sitting on the shelf, between the books and the plant
sprite([[176, 33, 10, 10, WOOD_M]])
R(178, 35, 6, 3, INK)
R(178, 39, 6, 3, INK)
R(180, 36, 2, 1, SAND_D)
R(179, 40, 4, 1, SAND_D)

# hanging plant, dropped from the ceiling on a chain
R(129, 8, 2, 4, WOOD_D)
R(130, 12, 1, 6, WOOD_M)
sprite([[124, 18, 12, 8, TERRA]])
R(123, 18, 14, 2, '#c8603f')
for x, y, h in ((125, 26, 11), (129, 26, 15), (134, 26, 9)):
    R(x, y, 1, h, OLIVE)
for x, y in ((123, 29), (126, 33), (128, 31), (131, 36), (132, 30), (135, 33), (130, 27), (124, 25)):
    R(x, y, 2, 2, OLIVE_L)

# a framed print on the right-hand wall: a tiny landscape in the landscape
sprite([[161, 52, 30, 26, WOOD]])
R(161, 52, 30, 1, WOOD_L)
R(164, 55, 24, 20, SAND)
disc(181, 61, 3, GOLD)
R(164, 68, 7, 4, MOSS)
R(170, 65, 6, 7, MOSS)
R(175, 69, 4, 3, MOSS)
R(178, 66, 6, 6, MOSS)
R(164, 72, 24, 3, MOSS_D)
R(169, 59, 8, 2, LEAF)
R(168, 61, 10, 3, LEAF)
R(172, 64, 2, 5, BARK)

# a note taped to the wall between the window and the clock
R(62, 69, 16, 10, CREAM)
R(64, 72, 12, 1, SAND_D)
R(64, 74, 9, 1, SAND_D)
R(64, 76, 11, 1, SAND_D)
R(66, 67, 6, 2, TERRA)

# rug
R(44, 154, 96, 14, TERRA)
R(48, 156, 88, 10, CREAM_D)
R(52, 158, 80, 6, SAND_D)
for i in range(10):
    R(56 + i * 8, 160, 2, 2, CREAM)
for i in range(6):
    x = 58 + i * 13
    R(x, 157, 2, 2, TERRA)
    R(x + 3, 161, 1, 3, TERRA)
for y in range(155, 169, 3):
    R(44, y, 2, 1, '#c8603f')
    R(140, y, 2, 1, '#c8603f')
R(44, 166, 96, 1, 'url(#d-sh)')
R(46, 167, 92, 2, 'url(#d-sh4)')
R(48, 156, 88, 1, 'url(#d-warm)')

# desk
sprite([[18, 116, 6, 46, WOOD], [196, 116, 6, 46, WOOD]])
sprite([[14, 108, 192, 3, SAND_D], [16, 111, 188, 7, FLOOR]])
P('M20 109h30v1H20zM90 109h46v1H90zM170 109h24v1h-24z', CREAM_DD)
sprite([[28, 118, 34, 12, FLOOR]])
R(41, 123, 8, 2, GOLD)

# on the desk: a pad with a pencil, and a coaster under the mug
R(34, 110, 17, 6, CREAM)
R(34, 110, 17, 1, GLOW)
R(36, 112, 12, 1, SAND_D)
R(36, 114, 8, 1, SAND_D)
R(52, 111, 12, 2, GOLD)
R(64, 111, 3, 2, '#e8a08a')
R(51, 111, 1, 2, WOOD_D)
R(62, 106, 16, 2, WOOD_D)
R(63, 106, 14, 1, WOOD_M)
# the boards: long grain, one knot, and the shadow the top throws on the apron
for x, w in ((22, 34), (60, 22), (86, 40), (134, 18), (156, 34), (192, 8)):
    R(x, 112 + (x % 3), w, 1, SAND_D)
R(104, 114, 5, 2, SAND_D)
R(105, 114, 2, 1, WOOD_M)
R(150, 116, 18, 1, SAND_D)
R(16, 118, 188, 1, WOOD_M)

# the floor under the desk: a box, a power strip, the bin
sprite([[70, 140, 26, 12, SAND_D]])
R(70, 140, 26, 2, CREAM_DD)
R(81, 140, 3, 12, WOOD_L)
R(70, 146, 26, 1, WOOD_L)
R(98, 148, 16, 4, CREAM_D)
R(98, 148, 16, 1, CREAM)
for x in (100, 105, 110):
    R(x, 150, 2, 2, WOOD_D)
sprite([[118, 134, 14, 16, OLIVE]])
R(117, 132, 16, 2, OLIVE)
R(118, 132, 14, 1, OLIVE_L)
R(121, 128, 4, 3, CREAM)
R(120, 140, 10, 1, '#48502c')
R(150, 118, 2, 5, INK)

# knots and scuffs in the floorboards
for x, y in ((30, 152), (86, 158), (168, 150), (58, 172), (120, 168)):
    R(x, y, 3, 1, WOOD_D)
    R(x + 1, y + 1, 2, 1, WOOD_D)
    R(x + 1, y, 1, 1, WOOD_M)
R(146, 154, 10, 1, WOOD_M)
R(64, 148, 8, 1, WOOD_M)

# a stack of books left on the floor by the tower
R(27, 173, 20, 4, TERRA)
R(27, 173, 20, 1, TERRA_L)
R(28, 170, 18, 3, OLIVE)
R(28, 170, 18, 1, OLIVE_L)
R(26, 167, 21, 3, MOSS)
R(26, 167, 21, 1, '#4d7a58')
R(29, 164, 16, 3, CREAM_D)
R(29, 164, 16, 1, CREAM)
R(43, 160, 3, 13, WOOD_D)
R(43, 160, 1, 13, WOOD_M)
R(25, 177, 24, 1, 'url(#d-sh)')
R(27, 178, 20, 2, 'url(#d-sh4)')

# slippers left by the rug
sprite([[54, 168, 6, 3, TERRA], [62, 170, 6, 3, TERRA]])

# system unit on the floor, cast shadow included
R(142, 162, 56, 3, WOOD_M)
sprite([[146, 122, 48, 38, CREAM_D], [149, 160, 6, 2, WOOD_D], [185, 160, 6, 2, WOOD_D]])
R(146, 122, 48, 2, CREAM)
R(192, 124, 2, 36, SAND_D)
# blank front panel: a drive slot, vents and a badge instead of a name
R(152, 128, 36, 3, WOOD_L)
R(152, 128, 36, 1, SAND_D)
R(152, 130, 36, 1, FLOOR)
for y in (136, 139, 142):
    R(152, y, 24, 1, FLOOR)
R(180, 136, 8, 3, WOOD_D)
R(182, 137, 4, 1, GOLD)
R(182, 150, 6, 6, WOOD_D)
R(184, 152, 2, 2, GOLD, 'blink')
for x, y in [(148, 125), (189, 125), (148, 157), (189, 157)]:
    R(x, y, 1, 1, WOOD_D)
P('M146 134h-6v-16h-2v18h8zM146 146h-12v-28h-2v30h14z', INK)

# floor plant
out.append('<g transform="translate(11 6)">')
sprite([[-2, 148, 14, 14, TERRA], [-4, 145, 18, 3, '#c8603f'], [4, 124, 2, 20, OLIVE],
        [-4, 128, 8, 5, OLIVE_L], [6, 120, 8, 5, OLIVE_L], [6, 134, 9, 5, OLIVE], [-3, 117, 7, 5, OLIVE]])
out.append('</g>')

# ---------------------------------------------------------------- monitor
sprite([[70, 46, 80, 52, WOOD], [104, 98, 12, 6, WOOD_M], [92, 104, 36, 3, WOOD_M]])
R(72, 48, 76, 46, WOOD_D)
R(SCREEN[0], SCREEN[1], SCREEN[2], SCREEN[3], INK)
R(70, 46, 80, 1, WOOD_L)

# ---- inside the screen: the walk -----------------------------------------
# Three layers, each moving at its own speed once main.js starts panning:
# the sky is painted on the glass and never moves, the hills drift at 0.45,
# the ground carries the road (and the mailbox) at 1.0. One screen unit is
# 2 pixels in every layer file, so nothing ever resamples.
# the webcam clips the bezel from the front; the glass hides its lower outline
sprite([[136, 38, 12, 12, GOLD]])
P('M139 41h1v1h-1zM143 41h1v1h-1zM139 44h1v1h5v-1h1v1h-1v1h-5v-1h-1z', WOOD_D)

out.append('<g clip-path="url(#screen-clip)">')
# the sky overscans the glass by half a unit so no resampler can show a seam
out.append(f'<image id="w-sky" x="{SCREEN[0] - 0.5}" y="{SCREEN[1] - 0.5}" '
           f'width="{SCREEN[2] + 1}" height="{SCREEN[3] + 1}" '
           f'preserveAspectRatio="none" href="assets/svg/desk-sky.svg"/>')
out.append(f'<g transform="translate({SCREEN[0]} {SCREEN[1]})">')
out.append('<g id="w-hills"><image x="0" y="0" width="176" height="42" '
           'preserveAspectRatio="none" href="assets/svg/desk-hills.svg"/></g>')
out.append('<g id="w-field"><image x="0" y="0" width="288" height="42" '
           'preserveAspectRatio="none" href="assets/svg/desk-field.svg"/>')

# ---- the mailbox, standing at the end of the road, in world units ---------
# world 260..276 of 288, so the camera stops with it just right of centre.
MB, BW, BTOP = 260, 16, 24


def box_row(width, fill='r'):
    """One row of the barrel top: ink edges, `fill` inside, dotted background."""
    left = (BW - width) // 2
    body = ('k' + fill * (width - 2) + 'k') if width > 2 else 'k' * width
    return '.' * left + body + '.' * (BW - left - width)


rows = [box_row(5), box_row(9), box_row(13)] + [box_row(15) for _ in range(6)]
rows.append(box_row(15, 'd'))
rows.append(box_row(15))
rows[-1] = 'k' * 15 + '.'
assert all(len(r) == BW for r in rows), [len(r) for r in rows]

# the slot, the door on the near end, the latch
rows[4] = rows[4][:4] + 'w' * 7 + rows[4][11:]
for i in range(3, 9):
    rows[i] = rows[i][:3] + 'd' + rows[i][4:]
rows[6] = rows[6][:2] + 'g' + rows[6][3:]

out.append('<g id="mailbox" class="mailbox" role="button" tabindex="0" aria-haspopup="dialog" '
           'aria-expanded="false" aria-label="Open the mailbox">')
# what it throws on the grass, then the post and its foot
R(MB + 4, 41, 9, 1, '#2d5340')
R(MB + 6, 35, 3, 6, WOOD_D)
R(MB + 7, 35, 1, 6, WOOD_M)
R(MB + 5, 40, 5, 1, INK)
# the flag, up: the mail is waiting
R(MB + 15, 18, 1, 8, INK)
R(MB + 16, 18, 3, 2, GOLD, 'flag')
R(MB + 16, 18, 1, 2, GOLD_L, 'flag')
# the box
grid(MB, BTOP, rows, {'k': INK, 'r': TERRA, 'd': TERRA_D, 'w': '#3d2415', 'g': GOLD})
out.append('</g>')

# the pointer: it walks with the ground, then lands on the mailbox
out.append('<g id="cursor" transform="translate(30 32)">')
grid(0, 0, CURSOR, {'w': CREAM})
out.append('</g>')

out.append('</g>')   # the field
out.append('</g>')   # the world, back onto the glass
out.append('</g>')   # the glass itself

# headphones on a hook on the right-hand wall
R(201, 52, 5, 2, '#8a8f98')
R(205, 54, 1, 2, '#8a8f98')
P('M196 58h12v2h-2v-9h-8v9h-2z', PLASTIC)
R(196, 60, 2, 6, PLASTIC)
R(206, 60, 2, 6, PLASTIC)
sprite([[194, 66, 6, 8, PLASTIC], [204, 66, 6, 8, PLASTIC]])
R(195, 67, 4, 4, PLASTIC_L)
R(205, 67, 4, 4, PLASTIC_L)
R(195, 71, 4, 2, '#2a2f3a')
R(205, 71, 4, 2, '#2a2f3a')

# notes stuck to the bezel
for nx, ny, nw, nf in ((83, 93, 9, GOLD_L), (95, 92, 7, '#d8e3c4')):
    R(nx, ny, nw, 5, nf)
    R(nx, ny, nw, 1, GLOW)
    R(nx + nw - 2, ny, 2, 2, SAND_D)
    R(nx + 1, ny + 3, nw - 3, 1, SAND_D)

# the pointer, parked on the first icon; main.js moves it
R(142, 95, 3, 2, GOLD, 'blink')
for x, y, w, h, f in ((73, 94, 4, 4, GOLD_L), (78, 95, 3, 3, '#c8603f'), (83, 94, 5, 4, OLIVE_L)):
    R(x, y, w, h, f)

# wall clock, showing Philippine time
sprite([[19, 84, 41, 22, WOOD], [23, 106, 5, 1, WOOD_D], [51, 106, 5, 1, WOOD_D], [34, 81, 11, 2, SAND_D]])
R(22, 86, 35, 18, INK)
out.append(f'<g id="clock-h" transform="translate(25 88)" fill="{GOLD}"><use href="#px-0"/><use href="#px-0" x="6"/></g>')
out.append('<g class="blink"><rect x="38" y="90" width="2" height="1" fill="#f0c070"/><rect x="38" y="93" width="2" height="1" fill="#f0c070"/></g>')
out.append(f'<g id="clock-m" transform="translate(43 88)" fill="{GOLD}"><use href="#px-0"/><use href="#px-0" x="6"/></g>')
out.append('<g transform="translate(27 97) scale(.7)">')
px('PH ', 0, 0, CREAM_D)
out.append('<g id="ampm-am">' + f'<path d="{px_path("AM", 18, 0)}" fill="{CREAM_D}"/></g>')
out.append('<g id="ampm-pm" style="display:none">' + f'<path d="{px_path("PM", 18, 0)}" fill="{CREAM_D}"/></g>')
out.append('</g>')

# coffee, still hot
sprite([[65, 97, 9, 10, CREAM], [75, 99, 2, 5, CREAM]])
R(65, 101, 9, 3, TERRA)
for i, x in enumerate((66, 70)):
    out.append(f'<g class="steam" style="animation-delay:{i * 0.9}s">')
    R(x, 91, 2, 3, GLOW)
    R(x + 1, 87, 2, 3, GLOW)
    out.append('</g>')

# keyboard and mouse
sprite([[82, 101, 48, 6, SAND], [135, 103, 8, 4, SAND]])
for y in (102, 104):
    for i in range(15):
        R(84 + i * 3, y, 2, 1, FLOOR)
R(95, 106, 20, 1, FLOOR)
R(139, 103, 1, 2, FLOOR)

# the cat asleep beside the keyboard
out.append('<g class="tail">')
sprite([[194, 101, 8, 4, FUR], [200, 95, 4, 8, FUR], [200, 93, 4, 3, CREAM]])
out.append('</g>')
out.append('<g class="tail2">')
sprite([[194, 101, 8, 4, FUR], [200, 103, 4, 10, FUR], [200, 113, 4, 3, CREAM]])
out.append('</g>')
out.append('<g class="breathe">')
sprite([[170, 94, 22, 12, FUR], [167, 97, 29, 9, FUR]])
P('M175 94h3v6h-3zM182 94h3v7h-3zM189 94h3v5h-3z', STRIPE)
out.append('</g>')
sprite([[154, 93, 18, 13, FUR], [155, 89, 5, 4, FUR], [166, 89, 5, 4, FUR], [156, 87, 2, 2, FUR], [168, 87, 2, 2, FUR]])
P('M157 90h2v3h-2zM167 90h2v3h-2z', '#e89a8a')
P('M161 93h1v4h-1zM164 93h1v4h-1z', STRIPE)
R(158, 101, 10, 5, CREAM)
P('M156 99h1v1h2v-1h1v1h-1v1h-2v-1h-1zM166 99h1v1h2v-1h1v1h-1v1h-2v-1h-1z', INK)
R(162, 101, 2, 1, '#c8603f')
P('M161 103h1v1h2v-1h1v1h-1v1h-2v-1h-1z', WOOD)
P('M150 101h5v1h-5zM151 104h4v-1h4v1h-4zM171 101h5v1h-5zM171 104h4v1h-4z', GLOW)
sprite([[171, 105, 8, 2, CREAM], [184, 105, 8, 2, CREAM]])
R(150, 106, 50, 1, 'url(#d-sh)')
R(152, 107, 46, 1, 'url(#d-sh4)')
for i, (x, y) in enumerate([(194, 82), (200, 74)]):
    out.append(f'<g class="zzz" style="animation-delay:{i * 1.2}s">')
    px('Z', x, y, WOOD)
    out.append('</g>')

# dust hanging in the light from the window
for dx, dy, o in ((58, 34, .8), (62, 47, .5), (59, 63, .7), (64, 78, .45)):
    R(dx, dy, 1, 1, GLOW, 'mote', f'opacity:{o}')

# ---------------------------------------------------------------- ship it
body = '\n'.join(out)
scene = (f'<svg xmlns="http://www.w3.org/2000/svg" id="scene" class="scene" width="{SCENE[2]}" height="{SCENE[3]}" viewBox="{" ".join(str(v) for v in SCENE)}" shape-rendering="crispEdges" '
         f'role="img" aria-label="8-bit room: a desk with a computer whose screen shows a country road ending at a mailbox, a sleeping cat, and a clock showing the time in the Philippines">\n'
         f'{body}\n</svg>')

root = pathlib.Path(__file__).resolve().parent.parent
(root / 'assets/svg/scene-room.svg').write_text(scene + '\n')

# the section title, and the tab icon, from the same 5x7 font
word = 'MY WORKS'
(root / 'assets/svg/word-my-works.svg').write_text(
    f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {px_width(word)} 7" '
    f'shape-rendering="crispEdges" role="img" aria-label="My works">'
    f'<path d="{px_path(word)}" fill="#e8c39e"/></svg>\n')

# the tab icon: the same mailbox, five pixels wide
icon = ('k....', 'kkkkk', 'krrrk', 'krkrk', 'krrrk', 'kkkkk', 'k.k..')
ramp = {'k': INK, 'r': TERRA}
tab = []
for r, row in enumerate(icon):
    for c, cell in enumerate(row):
        if cell == '.':
            continue
        tab.append(f'<rect x="{5 + c}" y="{4 + r}" width="1" height="1" fill="{ramp[cell]}"/>')
(root / 'assets/svg/favicon.svg').write_text(
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16" width="16" height="16" '
    'shape-rendering="crispEdges"><rect width="16" height="16" fill="#2b1a10"/>'
    + ''.join(tab) + '</svg>\n')

page = root / 'index.html'
html = page.read_text()
start = html.index('<!-- scene:start -->')
end = html.index('<!-- scene:end -->')
html = html[:start] + '<!-- scene:start -->\n' + scene + '\n' + html[end:]
page.write_text(html)
print('scene-room.svg:', len(body), 'elements;', len(html), 'bytes of index.html')
