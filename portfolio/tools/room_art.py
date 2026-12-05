#!/usr/bin/env python3
"""The painting: the 9:16 portrait desk room, 180 x 320 art pixels.

This module is the art itself — drawn with `skills/pixel-art-studio` (Pillow),
where `ramp()` gives hue-shifted material ramps and `only=` masking gives cel
shading. `build-room.py` turns the finished Sprite into SVG for the site, and
`build-room.py --png` writes the preview; nothing else imports this.

Light plan: cool key off the window (upper left), warm practical from the desk
lamp (lower right). Light is the local colour pulled toward the source's colour
(mix), never a second palette. Dither is for seams and falloff rims only.
"""
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / 'skills/pixel-art-studio/scripts'))
from pixelstudio import Sprite, ramp, mix  # noqa: E402

def draw():
    """Paint the room and hand back the Sprite."""
    W, H = 180, 320
    INK = '#12141c'

    # materials ---------------------------------------------------------------- ramps
    WALL = ['#1d2430', '#242c3a', '#2c3646', '#374455', '#455465']
    WOOD = ['#31200f', '#4b2f1c', '#6b422a', '#8a5a3b', '#a9744f']
    WOODW = ['#7a4a2e', '#a9744f', '#c8915f', '#e0b47c']   # under the lamp
    GLASS = ['#5f93a6', '#7fb0c0', '#a5cdd6', '#c9e6e8']    # the night outside
    CITY = ['#1b2b38', '#22323f']
    BONDI = ['#2c5f5c', '#3f8079', '#5aa79c', '#7cc4b4']
    CREAMS = ['#a89c82', '#cbc0a6', '#e2d8c0', '#f2ecdb']
    SCREEN = ['#1a2833', '#243542']
    CAT = ['#8a4f28', '#c07440', '#e09a58', '#f2bc80']
    TERRA = ['#5e2a20', '#8c3f2e', '#b5563c', '#d4794f']
    OLIVE = ['#3c4526', '#58632f', '#77823c', '#9aa356']
    GOLD = ['#8a6220', '#c08f34', '#e8b95f', '#ffe3a2']
    PAPER = ['#8e8468', '#b6ab8c', '#d6cdb2', '#eee7d2']
    GREEN = ['#26422c', '#39643c', '#4f8850', '#6fae66']
    RUG = ['#4a2420', '#6b3a33', '#8c4b3c', '#a9614a']
    METAL = ['#2b3038', '#414852', '#5c6570', '#7b8592']
    LAMPW = ['#ffe3a2', '#fff6d8']
    # light = local colour pulled toward the source's colour
    COOL = mix(WOOD[2], '#bfe0e8', 0.30)
    COOL2 = mix(WOOD[2], '#bfe0e8', 0.16)
    WARM = [mix(WOOD[2], '#f0c070', 0.14), mix(WOOD[2], '#f0c070', 0.26),
            mix(WOOD[2], '#f0c070', 0.42), mix(WOOD[2], '#f0c070', 0.58)]


    def band(s, x0, y0, x1, y1, a, b, w=2):
        """A dithered transition band of `w` px, then flat fill beyond it."""
        for i in range(w):
            s.dither(x0, y0 + i, x1, y1 + i, a, b, mix=0.5, pattern="bayer4")


    def stripelight(s, x0, y0, x1, y1, c1, c2, every=4):
        """Diagonal window light: parallel slats, the way light falls through muntins."""
        for i in range(-(y1 - y0), x1 - x0, every):
            for y in range(y0, y1 + 1):
                x = x0 + i + (y - y0)
                if x0 <= x <= x1:
                    s.px(x, y, c2 if i % (every * 2) else c1)


    s = Sprite(W, H)

    # ============================================================== the wall
    s.rect(0, 0, W - 1, H - 1, WALL[1])
    s.rect(0, 0, W - 1, 4, WALL[0])
    # plaster: three broad tone bands, blotchy rather than striped
    s.rect(0, 6, W - 1, 96, WALL[0])
    s.dither(0, 78, W - 1, 96, WALL[0], WALL[1], 0.5)
    s.rect(0, 96, W - 1, 250, WALL[1])
    s.rect(0, 232, W - 1, 258, WALL[0])
    s.dither(0, 214, W - 1, 232, WALL[1], WALL[0], 0.5)
    s.dither(6, 176, 40, 202, "keep", WALL[2], 0.4)
    s.dither(142, 150, 180, 196, "keep", WALL[2], 0.3)
    # a hairline crack, because plaster cracks
    for cx, cy in ((72, 120), (73, 126), (71, 132), (73, 138), (72, 146)):
        s.px(cx, cy, WALL[0])

    # ============================================================== the window
    WX0, WY0, WX1, WY1 = 6, 10, 58, 88
    s.rect(WX0 - 3, WY0 - 3, WX1 + 3, WY1 + 3, WOOD[1])
    s.rect(WX0 - 3, WY0 - 3, WX1 + 3, WY0, WOOD[3])
    s.rect(WX0, WY0, WX1, WY1, GLASS[3])
    s.gradient_dither(WX0, WY0, WX1, WY1, [GLASS[3], GLASS[1], GLASS[0], CITY[0]], axis="v")
    # rooftops, windows, a crane
    s.rect(WX0, 64, WX1, WY1, CITY[1])
    for bx, bw, bh in ((7, 11, 16), (19, 8, 24), (28, 13, 10), (42, 9, 20), (52, 7, 14)):
        s.rect(bx, 64 - bh, bx + bw, 64, CITY[0])
        for wy in range(64 - bh + 3, 61, 5):
            for wx in range(bx + 2, bx + bw - 1, 3):
                s.px(wx, wy, GOLD[2] if (wx + wy) % 9 else GOLD[1])
    s.rect(36, 30, 38, 64, CITY[0])
    s.rect(24, 32, 40, 33, CITY[0])
    s.line(24, 33, 30, 40, CITY[0])
    # moon behind thin cloud
    s.circle(18, 24, 6, GLASS[3], fill=True)
    s.circle(20, 22, 5, GLASS[2], fill=True)
    s.dither(10, 16, 30, 34, "keep", GLASS[3], 0.35)
    # muntins
    s.rect(31, WY0, 32, WY1, WOOD[1])
    s.rect(31, WY0, 32, WY1, WOOD[2], only=WOOD[1])
    s.rect(WX0, 46, WX1, 47, WOOD[1])
    # sill and the pot on it
    s.rect(WX0 - 4, WY1, WX1 + 4, WY1 + 4, WOOD[2])
    s.rect(WX0 - 4, WY1, WX1 + 4, WY1 + 1, WOOD[4])
    s.rect(WX0 - 4, WY1 + 4, WX1 + 4, WY1 + 5, INK)
    s.rect(9, 80, 21, 88, TERRA[1])
    s.rect(9, 80, 21, 82, TERRA[2])
    s.rect(9, 86, 21, 88, TERRA[0])
    for lx, ly in ((11, 74), (14, 71), (17, 74), (12, 78), (18, 78)):
        s.circle(lx, ly, 3, GREEN[1], fill=True)
    s.circle(13, 74, 3, GREEN[2], fill=True)
    s.circle(17, 76, 2, GREEN[3], fill=True)

    # ============================================================== the shelf, right of the window
    SX0, SX1, SY = 64, 110, 78
    s.rect(SX0 - 2, SY, SX1 + 2, SY + 4, WOOD[2])
    s.rect(SX0 - 2, SY, SX1 + 2, SY + 1, WOOD[4])
    s.rect(SX0 - 2, SY + 4, SX1 + 2, SY + 5, WOOD[0])
    s.rect(SX0 + 6, SY + 5, SX0 + 9, SY + 12, METAL[1])   # brackets
    s.rect(SX1 - 9, SY + 5, SX1 - 6, SY + 12, METAL[1])
    # books standing on it
    x = SX0 + 1
    for bw, bh, c in ((5, 22, TERRA), (4, 26, OLIVE), (6, 19, CREAM if False else CREAMS),
                      (4, 24, BONDI), (5, 21, GOLD), (4, 27, TERRA), (6, 17, OLIVE),
                      (5, 23, CREAMS), (4, 20, BONDI)):
        s.rect(x, SY - bh, x + bw - 1, SY - 1, c[1])
        s.rect(x, SY - bh, x + bw - 1, SY - bh + 1, c[2])
        s.rect(x, SY - bh + 1, x, SY - 2, c[2], only=c[1])
        s.rect(x + 1, SY - 7, x + bw - 2, SY - 5, c[3], only=c[1])
        s.rect(x + bw - 1, SY - bh, x + bw - 1, SY - 1, c[0])
        x += bw
    # a box and a jar at the end
    s.rect(x + 1, SY - 12, x + 10, SY - 1, WOOD[1])
    s.rect(x + 1, SY - 12, x + 10, SY - 11, WOOD[3])
    s.rect(x + 3, SY - 8, x + 8, SY - 6, CREAMS[2], only=WOOD[1])
    # a hanging plant, dropping in front of the corner
    # a trailing pothos: pot on the shelf, two vines hanging past its edge
    s.rect(SX1 - 13, SY - 9, SX1 - 3, SY - 1, TERRA[1])
    s.rect(SX1 - 13, SY - 9, SX1 - 3, SY - 7, TERRA[2])
    s.rect(SX1 - 13, SY - 3, SX1 - 3, SY - 1, TERRA[0])
    s.circle(SX1 - 9, SY - 11, 3, GREEN[1], fill=True)
    s.circle(SX1 - 12, SY - 10, 2, GREEN[2], fill=True)
    s.circle(SX1 - 6, SY - 10, 2, GREEN[2], fill=True)
    for vx, vy, vlen in ((SX1 - 12, 0, 20), (SX1 - 6, 0, 14)):
        s.line(vx, SY + vy, vx - 2, SY + vy + vlen, GREEN[0])
        s.line(vx, SY + vy + 1, vx - 1, SY + vy + vlen, GREEN[1])
        for i in range(3, vlen, 5):
            lx, ly = vx - 1 - (i % 3), SY + vy + i
            s.px(lx, ly - 1, GREEN[2])
            s.rect(lx - 1, ly, lx + 1, ly, GREEN[2])
            s.px(lx, ly + 1, GREEN[2])
            s.px(lx, ly, GREEN[3])

    # ============================================================== the map on the right wall
    MX0, MY0, MX1, MY1 = 118, 24, 176, 92
    s.rect(MX0 - 1, MY0 - 1, MX1 + 1, MY1 + 1, WOOD[1])
    s.rect(MX0, MY0, MX1, MY1, PAPER[2])
    s.rect(MX0, MY0, MX1, MY0 + 1, PAPER[3])
    for y in range(MY0 + 3, MY1, 3):
        s.rect(MX0 + 2, y, MX1 - 2, y, PAPER[1], only=PAPER[2])
    s.contour([(122, 40), (131, 35), (139, 42), (135, 53), (126, 57), (120, 48)], WALL[2])
    s.contour([(146, 48), (157, 43), (167, 50), (171, 63), (160, 71), (149, 64)], WALL[2])
    s.contour([(126, 74), (138, 69), (147, 78), (138, 89), (127, 85)], WALL[2])
    s.line(120, 66, 150, 66, TERRA[1])
    s.line(120, 68, 150, 68, TERRA[1])
    s.line(121, 42, 172, 88, TERRA[2])
    s.circle(171, 87, 2, TERRA[2], fill=True)
    for i in range(8):
        s.px(126 + i * 6, 58 + (i % 3) * 5, TERRA[1])
    s.rect(MX0, MY1, MX1, MY1 + 3, WALL[0])
    # a small photo, taped above
    s.rect(62, 12, 86, 32, WOOD[1])
    s.rect(63, 13, 85, 31, CREAMS[2])
    s.rect(65, 15, 83, 29, GLASS[2])
    s.rect(65, 15, 83, 22, GLASS[3])
    s.rect(65, 22, 83, 29, CITY[1])
    s.rect(66, 21, 68, 27, GREEN[1])
    s.rect(80, 20, 82, 27, GREEN[1])
    s.rect(72, 20, 76, 28, TERRA[1])
    s.rect(73, 17, 75, 20, TERRA[2])
    s.dither(63, 32, 87, 35, "keep", WALL[0], 0.4)

    # ============================================================== the clock's wall space is kept clear

    # ============================================================== the desk
    DY = 206
    s.rect(0, DY, W - 1, 254, WOOD[2])
    s.rect(0, DY, W - 1, DY + 3, WOOD[1])
    s.rect(0, DY + 3, W - 1, 214, WOOD[2])
    # grain: long streaks, and knots
    for gy in (DY + 9, DY + 17, DY + 26, DY + 34, DY + 41):
        s.rect(0, gy, W - 1, gy, WOOD[1])
        for x0 in range(4, W, 37):
            s.rect(x0, gy, x0 + 9, gy, WOOD[3])
    s.line(20, DY + 12, 62, DY + 12, WOOD[3])
    s.line(106, DY + 30, 150, DY + 30, WOOD[3])
    # the window's light lands on the left of the desk: a clean edge, dithered only at the seam
    s.rect(0, DY + 3, 40, 254, COOL2, only=WOOD[2])
    s.rect(0, DY + 3, 30, 254, COOL, only=COOL2)
    for y in range(DY + 3, 254, 2):
        s.px(41, y, COOL2 if (y // 2) % 2 else WOOD[2])
        s.px(42, y, COOL2 if (y // 2) % 2 else WOOD[2])
        s.px(43, y, COOL2 if (y // 2) % 2 else WOOD[2])
    # the cool light has slat edges from the muntins
    for sy in (12, 30):
        s.rect(0, DY + sy, 40, DY + sy + 1, mix(COOL, '#ffffff', 0.20), only=COOL)
        s.rect(0, DY + sy + 1, 40, DY + sy + 2, WOOD[2], only=COOL)
    # front edge, and the shadow under it
    s.rect(0, 254, W - 1, 259, WOOD[1])
    s.rect(0, 254, W - 1, 255, WOOD[2])
    s.rect(0, 259, W - 1, 260, INK)
    s.rect(0, 260, W - 1, 262, WOOD[0])

    # the warm light falls off from the right edge in flat steps, dithered only at the seams
    for i, (x0, tone_a, tone_b) in enumerate((
            (112, WARM[0], WOOD[2]), (124, WARM[1], WARM[0]),
            (138, WARM[2], WARM[1]), (150, WARM[3], WARM[2]))):
        s.rect(x0, DY + 3, 181, 254, tone_a, only=tone_b)
        for y in range(DY + 3, 254):
            if (y // 2 + i) % 2:
                s.px(x0, y, tone_b)
        s.dither(x0 + 1, DY + 3, x0 + 3, 254, tone_a, tone_b, 0.5)
    s.dither(146, 232, 181, 246, "keep", WARM[3], 0.3)
    s.dither(154, 234, 181, 244, "keep", LAMPW[0], 0.12)

    # ============================================================== the tall bookcase
    # the wall between the window and the desk is the one long stretch of nothing;
    # this is what fills it, and it is what a room like this actually has in it
    BX0, BX1 = 3, 33
    s.rect(BX0, 118, BX1, 206, WOOD[1])
    s.rect(BX0 + 1, 119, BX1 - 1, 205, WOOD[0])
    s.dither(BX0 + 1, 119, BX1 - 1, 205, 'keep', WOOD[1], 0.25)
    s.rect(BX0, 118, BX1, 119, WOOD[3])
    s.rect(BX0, 118, BX0 + 1, 205, WOOD[3])
    s.rect(BX1 - 1, 118, BX1, 205, WOOD[2])
    shelves = (119, 145, 171, 197, 205)
    for sy in shelves[:-1]:
        s.rect(BX0, sy, BX1, sy + 1, WOOD[2])
        s.rect(BX0 + 1, sy + 1, BX1 - 1, sy + 2, mix(WOOD[0], INK, 0.35))
    s.rect(BX0, 205, BX1, 207, WOOD[1])
    # books, shelf by shelf: heights and colours never repeat next to each other
    BOOKS = (TERRA, OLIVE, CREAMS, BONDI, GOLD, GREEN, TERRA, CREAMS, BONDI, GOLD,
             OLIVE, TERRA, CREAMS, GREEN, BONDI, GOLD)
    import random
    rng = random.Random(7)
    for row, (top, bottom) in enumerate(((121, 145), (147, 171), (173, 197))):
        x = BX0 + 2
        while x < BX1 - 4:
            bw = rng.choice((3, 3, 4, 4, 5))
            bh = rng.randint(bottom - top - 12, bottom - top - 2)
            c = BOOKS[rng.randrange(len(BOOKS))]
            s.rect(x, bottom - bh, x + bw - 1, bottom - 1, c[1])
            s.rect(x, bottom - bh, x + bw - 1, bottom - bh + 1, c[2], only=c[1])
            s.rect(x, bottom - bh + 1, x, bottom - 2, c[2], only=c[1])
            s.rect(x + bw - 1, bottom - bh, x + bw - 1, bottom - 1, c[0], only=c[1])
            if bh > 14:
                s.rect(x + 1, bottom - 8, x + bw - 2, bottom - 6, c[3], only=c[1])
            x += bw + rng.choice((0, 1, 1, 2))
        # one object per shelf that is not a book
        if row == 0:
            s.rect(BX1 - 9, bottom - 9, BX1 - 3, bottom - 1, TERRA[1])
            s.rect(BX1 - 9, bottom - 9, BX1 - 3, bottom - 8, TERRA[2])
            s.circle(BX1 - 6, bottom - 12, 3, GREEN[1], fill=True)
            s.circle(BX1 - 7, bottom - 13, 2, GREEN[2], fill=True)
        elif row == 1:
            s.rect(BX1 - 10, bottom - 7, BX1 - 3, bottom - 1, METAL[1])
            s.rect(BX1 - 10, bottom - 7, BX1 - 3, bottom - 6, METAL[3])
            s.rect(BX1 - 8, bottom - 11, BX1 - 5, bottom - 7, CREAMS[1])
        else:
            for i in range(3):
                s.rect(BX0 + 3 + i, bottom - 3 - i * 3, BX0 + 11, bottom - 2 - i * 3, CREAMS[2])
                s.rect(BX0 + 3 + i, bottom - 3 - i * 3, BX0 + 11, bottom - 3 - i * 3, CREAMS[3])
    # the shadow it throws on the plaster, and the light on its top edge
    s.dither(BX1 + 1, 120, BX1 + 7, 206, 'keep', WALL[0], 0.5)
    s.rect(BX0, 117, BX1, 118, mix(WOOD[3], '#ffffff', 0.15))
    s.rect(BX0, 206, BX1, 208, mix(WALL[0], INK, 0.55))

    # ---------------------------------------------- what is taped over the machine
    # three things on the plaster between the shelf and the monitor, so the close-up
    # on the screen still has something to look at above it
    for px0, py0, pw, ph, kind in ((63, 84, 16, 13, 0), (85, 89, 15, 12, 1), (105, 82, 17, 13, 2)):
        s.rect(px0, py0, px0 + pw, py0 + ph, CREAMS[1])
        s.rect(px0 + 1, py0 + 1, px0 + pw - 1, py0 + ph - 1, PAPER[3])
        s.rect(px0 + 2, py0 + 2, px0 + pw - 2, py0 + ph - 3, GLASS[2] if kind != 1 else '#2a2f3c')
        if kind == 0:                                   # a field with a tree
            s.rect(px0 + 2, py0 + ph - 6, px0 + pw - 2, py0 + ph - 3, GREEN[2])
            s.rect(px0 + 5, py0 + 4, px0 + 6, py0 + ph - 6, WOOD[0])
            s.rect(px0 + 3, py0 + 3, px0 + 8, py0 + 5, GREEN[2])
        elif kind == 1:                                 # a face, mostly shadow
            s.circle(px0 + 7, py0 + 6, 3, CREAMS[2], fill=True)
            s.circle(px0 + 8, py0 + 6, 2, CREAMS[3], fill=True)
            s.rect(px0 + 3, py0 + 9, px0 + 11, py0 + 10, TERRA[1])
        else:                                           # a city at night
            for i in range(4):
                bh = 3 + (i * 5) % 6
                s.rect(px0 + 2 + i * 4, py0 + ph - 3 - bh, px0 + 4 + i * 4, py0 + ph - 3, CITY[0])
                s.px(px0 + 3 + i * 4, py0 + ph - 4 - bh // 2, GOLD[2])
            s.circle(px0 + pw - 4, py0 + 4, 2, GOLD[3], fill=True)
        s.rect(px0 + pw // 2 - 3, py0 - 2, px0 + pw // 2 + 2, py0 + 1, mix(CREAMS[2], '#ffffff', 0.3))
        s.rect(px0 + 1, py0 + ph, px0 + pw, py0 + ph + 1, mix(WALL[0], INK, 0.4))

    # a note with two lines of handwriting on it
    s.rect(96, 102, 118, 110, GOLD[3])
    s.rect(97, 103, 117, 109, GOLD[3])
    s.rect(98, 104, 116, 104, mix(GOLD[1], '#ffffff', 0.2))
    s.rect(98, 106, 113, 106, mix(GOLD[1], '#ffffff', 0.2))
    s.rect(98, 108, 110, 108, mix(GOLD[1], '#ffffff', 0.2))
    s.rect(104, 100, 108, 101, mix(CREAMS[2], '#ffffff', 0.25))
    s.rect(97, 111, 118, 111, mix(WALL[0], INK, 0.45))
    for bx, by in ((70, 100), (111, 100), (88, 84)):
        s.rect(bx, by, bx + 3, by + 1, mix(WALL[2], '#ffffff', 0.12))

    # ============================================================== the wall clock
    # a digital clock, because the site prints Manila time in it; the digits are
    # <use href="#px-N"> overlays so main.js can rewrite them every 15 seconds
    CX0, CY0 = 136, 108
    s.rect(CX0, CY0, CX0 + 39, CY0 + 37, WOOD[1])
    s.rect(CX0, CY0, CX0 + 39, CY0 + 1, WOOD[3])
    s.rect(CX0, CY0 + 36, CX0 + 39, CY0 + 37, WOOD[0])
    s.rect(CX0 + 1, CY0 + 1, CX0 + 1, CY0 + 36, WOOD[2])
    s.rect(CX0 + 38, CY0 + 1, CX0 + 38, CY0 + 36, WOOD[0])
    s.rect(CX0 + 3, CY0 + 4, CX0 + 36, CY0 + 24, '#0d1118')
    s.rect(CX0 + 4, CY0 + 5, CX0 + 35, CY0 + 23, '#141b26')
    s.dither(CX0 + 5, CY0 + 6, CX0 + 34, CY0 + 22, 'keep', '#1d2735', 0.3)
    # the glass over it catches the window
    s.line(CX0 + 6, CY0 + 21, CX0 + 20, CY0 + 7, '#2c3a4c')
    s.line(CX0 + 7, CY0 + 22, CX0 + 21, CY0 + 8, '#2c3a4c')
    s.dither(CX0, CY0 + 38, CX0 + 39, CY0 + 41, 'keep', WALL[0], 0.5)

    # ============================================================== the machine
    MX0, MY0, MX1, MY1 = 44, 112, 136, 200
    # its shadow, thrown right and down by the window light
    s.dither(MX1, MY0 + 12, MX1 + 6, MY1 + 3, "keep", WALL[0], 0.5)
    s.dither(MX1 + 3, MY0 + 18, MX1 + 8, MY1 + 3, "keep", WALL[0], 0.5)
    s.dither(MX0, MY1, MX1 + 8, MY1 + 4, "keep", WALL[0], 0.5)
    # the bondi back, seen as a rim around the cream face
    s.rect(MX0 + 2, MY0, MX1 - 2, MY0 + 2, BONDI[2])
    s.rect(MX0, MY0 + 2, MX1, MY1 - 4, BONDI[2])
    s.rect(MX0, MY0 + 2, MX0 + 2, MY1 - 4, BONDI[1])
    s.rect(MX1 - 1, MY0 + 2, MX1, MY1 - 4, BONDI[1])
    s.rect(MX0 + 1, MY0 + 1, MX1 - 1, MY0 + 3, BONDI[3])
    s.px(MX0 + 1, MY0 + 1, BONDI[3])
    # the cream face
    s.rect(MX0 + 4, MY0 + 4, MX1 - 4, MY1 - 6, CREAMS[2])
    s.rect(MX0 + 4, MY0 + 4, MX0 + 5, MY1 - 6, CREAMS[3])
    s.rect(MX0 + 6, MY0 + 4, MX1 - 5, MY0 + 5, CREAMS[3])
    s.rect(MX1 - 6, MY0 + 5, MX1 - 4, MY1 - 6, CREAMS[1])
    s.rect(MX0 + 5, MY1 - 8, MX1 - 5, MY1 - 6, CREAMS[1])
    # the screen: 72 x 42, the exact box the zoom lands in
    SCX0, SCY0, SCX1, SCY1 = 54, 122, 125, 163
    s.rect(SCX0 - 3, SCY0 - 3, SCX1 + 3, SCY1 + 3, SCREEN[0])
    s.rect(SCX0 - 2, SCY0 - 2, SCX1 + 2, SCY1 + 2, SCREEN[1])
    s.rect(SCX0 - 3, SCY0 - 3, SCX1 + 3, SCY0 - 2, '#2f4353')
    # --- the lane placeholder (the real lane SVG is spliced in on the site)
    s.rect(SCX0, SCY0, SCX1, SCY1, GLASS[2])
    s.gradient_dither(SCX0, SCY0, SCX1, SCY0 + 26, [GLASS[3], GLASS[2], GLASS[1], '#cfe6c8'], axis="v")
    s.rect(SCX0, SCY0 + 26, SCX1, SCY1, GREEN[1])
    s.rect(SCX0, SCY0 + 26, SCX1, SCY0 + 28, GREEN[2])
    s.circle(SCX0 + 58, SCY0 + 10, 4, GOLD[3], fill=True)
    s.ellipse(SCX0 + 8, SCY0 + 18, SCX0 + 27, SCY0 + 26, GREEN[2])
    s.ellipse(SCX0 + 12, SCY0 + 16, SCX0 + 24, SCY0 + 22, GREEN[3])
    s.ellipse(SCX0 + 34, SCY0 + 16, SCX0 + 56, SCY0 + 25, GREEN[2])
    s.ellipse(SCX0 + 39, SCY0 + 14, SCX0 + 52, SCY0 + 21, GREEN[3])
    s.rect(SCX0, SCY0 + 31, SCX1, SCY0 + 35, WOOD[4])
    s.rect(SCX0, SCY0 + 31, SCX1, SCY0 + 32, '#e0b47c')
    s.rect(SCX0, SCY0 + 36, SCX1, SCY1, GREEN[2])
    s.rect(SCX0 + 20, SCY0 + 30, SCX0 + 30, SCY0 + 37, TERRA[2])   # a mailbox, tiny
    s.rect(SCX0 + 21, SCY0 + 29, SCX0 + 29, SCY0 + 30, TERRA[3])
    s.px(SCX0 + 30, SCY0 + 32, GOLD[3])
    # glass reflection: a slack diagonal, two px wide
    for i in range(30):
        s.px(SCX0 + 6 + i, SCY1 - 4 - i, GLASS[3])
        s.px(SCX0 + 7 + i, SCY1 - 4 - i, GLASS[3])
    s.dither(SCX0, SCY0, SCX1, SCY1, "keep", SCREEN[1], 0.06)
    # chin: the slot, the brand line, the power dot
    s.rect(SCX0 + 4, 172, SCX1 - 4, 176, CREAMS[1])
    s.rect(SCX0 + 6, 173, SCX1 - 6, 174, CREAMS[0])
    s.rect(SCX0 + 4, 174, SCX0 + 12, 175, CREAMS[0])
    s.rect(SCX0 + 6, 184, SCX0 + 30, 186, CREAMS[1])
    s.rect(SCX0 + 6, 184, SCX0 + 30, 185, CREAMS[0])
    s.rect(SCX1 - 12, 182, SCX1 - 4, 190, BONDI[1])
    s.rect(SCX1 - 11, 183, SCX1 - 5, 189, BONDI[0])
    s.rect(SCX1 - 10, 184, SCX1 - 6, 188, GOLD[2])
    s.rect(SCX1 - 10, 184, SCX1 - 7, 186, LAMPW[1])
    # the foot, and its contact shadow
    s.rect(80, 198, 100, 204, BONDI[1])
    s.rect(80, 198, 100, 200, BONDI[2])
    s.rect(78, 204, 102, 208, BONDI[0])
    s.rect(74, 208, 106, 210, INK)
    # the warm rim the lamp puts on the machine's right edge
    s.rect(MX1 - 1, MY0 + 8, MX1, 196, WOODW[2])
    s.rect(MX1 - 2, MY0 + 20, MX1 - 1, 190, WOODW[3], only=WOODW[2])

    # ============================================================== the cat, asleep in the window light
    # a loaf: body low and wide, head on top of it, paws out front, tail round the side
    s.ellipse(5, 229, 35, 249, CAT[0])
    s.ellipse(6, 228, 34, 247, CAT[1], only=CAT[0])
    s.ellipse(7, 227, 32, 236, CAT[2], only=CAT[1])
    s.ellipse(9, 227, 26, 231, CAT[3], only=CAT[2])
    # stripes down the back
    for sx in (10, 15, 20, 25):
        s.rect(sx, 231, sx + 2, 236, CAT[1])
        s.rect(sx + 1, 237, sx + 2, 239, CAT[1])
    # head, resting, tilted a little
    s.circle(15, 222, 9, CAT[0], fill=True)
    s.circle(15, 221, 8, CAT[1], fill=True)
    s.circle(14, 220, 6, CAT[2], fill=True)
    s.polygon([(6, 218), (6, 209), (14, 216)], CAT[1])
    s.polygon([(16, 216), (24, 209), (24, 219)], CAT[1])
    s.polygon([(8, 217), (8, 212), (12, 216)], CAT[2])
    s.polygon([(18, 216), (22, 211), (22, 217)], CAT[2])
    s.px(8, 214, TERRA[1])
    s.px(21, 213, TERRA[1])
    # face: eyes shut, muzzle, nose
    s.line(10, 222, 12, 223, INK)
    s.line(20, 222, 18, 223, INK)
    s.rect(13, 224, 17, 226, CAT[3])
    s.rect(14, 224, 16, 225, CAT[3])
    s.px(15, 224, TERRA[2])
    s.line(15, 226, 16, 226, CAT[0])
    s.line(6, 224, 9, 225, CAT[0])
    s.line(6, 227, 9, 227, CAT[0])
    s.line(24, 224, 21, 225, CAT[0])
    s.line(24, 227, 21, 227, CAT[0])
    # paws, tucked in front of the chest
    s.ellipse(7, 240, 15, 248, CAT[1])
    s.ellipse(16, 240, 24, 248, CAT[1])
    s.rect(8, 241, 13, 244, CAT[2], only=CAT[1])
    s.rect(17, 241, 22, 244, CAT[2], only=CAT[1])
    s.line(11, 245, 11, 247, CAT[0])
    s.line(19, 245, 19, 247, CAT[0])
    s.line(7, 248, 24, 248, CAT[0])
    # tail, curling round the left of the loaf
    s.line(4, 236, 2, 242, CAT[1])
    s.line(2, 242, 3, 247, CAT[1])
    s.line(3, 247, 8, 249, CAT[2])
    s.rect(8, 248, 10, 249, CAT[3])
    s.dither(2, 249, 36, 253, CAT[0], WOOD[2], 0.5)
    s.dither(4, 251, 34, 254, CAT[0], WOOD[2], 0.5)

    # ============================================================== the lamp
    # ============================================================== the desk clutter
    # keyboard
    s.rect(48, 232, 118, 250, WOOD[0])
    s.rect(49, 233, 117, 249, '#3a2718', only=WOOD[0])
    s.rect(49, 233, 117, 234, '#4a3320', only='#3a2718')
    for row in range(3):
        for col in range(11):
            kx = 51 + col * 6
            ky = 235 + row * 4
            s.rect(kx, ky, kx + 4, ky + 2, CREAMS[1])
            s.rect(kx, ky, kx + 4, ky, CREAMS[2], only=CREAMS[1])
            s.px(kx + 4, ky + 2, CREAMS[0])
    s.rect(53, 247, 113, 249, CREAMS[0])
    s.dither(46, 250, 120, 255, "keep", INK, 0.5)
    s.dither(48, 251, 118, 255, "keep", INK, 0.5)
    # mouse and its cable
    s.ellipse(122, 236, 134, 246, CREAMS[1])
    s.ellipse(123, 235, 133, 242, CREAMS[2], only=CREAMS[1])
    s.rect(126, 237, 130, 239, CREAMS[0])
    s.line(134, 241, 142, 238, METAL[0])
    # mug
    s.rect(130, 224, 144, 240, CREAMS[1])
    s.rect(131, 224, 143, 238, CREAMS[2], only=CREAMS[1])
    s.rect(130, 224, 144, 226, CREAMS[3], only=CREAMS[2])
    s.rect(130, 230, 144, 233, TERRA[1], only=CREAMS[2])
    s.rect(130, 231, 144, 232, TERRA[2], only=TERRA[1])
    s.polygon([(145, 228), (149, 229), (149, 236), (145, 237)], CREAMS[1])
    s.rect(146, 230, 148, 235, CREAMS[0])
    s.dither(128, 241, 148, 243, "keep", WOOD[0], 0.5)
    s.rect(128, 243, 148, 244, mix(WOOD[2], INK, 0.30))
    # the hotspot under the shade, before the props that stand in it

    # an old mug ring on the wood
    ring = mix(WOOD[2], INK, 0.12)
    s.ellipse(104, 226, 118, 231, ring)
    s.ellipse(105, 227, 117, 230, WARM[1])
    s.ellipse(106, 228, 116, 229, ring)
    for sx, sy in ((134, 220), (137, 216), (133, 212)):
        s.px(sx, sy, CREAMS[3])
        s.px(sx + 1, sy - 1, CREAMS[3])
        s.px(sx - 1, sy - 2, CREAMS[2])
    # a pencil, a stray page
    s.dither(34, 250, 56, 256, "keep", WOOD[0], 0.35)
    s.line(36, 250, 50, 246, GOLD[2])
    s.line(36, 251, 50, 247, GOLD[1])
    s.px(51, 246, TERRA[2])
    s.px(52, 246, TERRA[1])
    s.dither(112, 244, 145, 251, "keep", WOOD[0], 0.4)
    s.polygon([(112, 246), (140, 242), (143, 251), (115, 254)], PAPER[1])
    s.polygon([(113, 245), (139, 242), (140, 248), (114, 251)], PAPER[3])
    s.line(116, 248, 136, 245, WALL[2])
    s.line(116, 250, 130, 248, WALL[2])

    LAX = 160
    s.rect(150, 236, 172, 241, METAL[1])
    s.rect(150, 236, 172, 237, METAL[3])
    s.rect(148, 241, 174, 243, METAL[0])
    s.rect(LAX, 214, LAX + 1, 238, METAL[1])
    s.rect(LAX + 2, 214, LAX + 3, 238, METAL[2])
    s.rect(LAX + 1, 214, LAX + 2, 238, METAL[0])
    s.polygon([(LAX - 12, 214), (LAX + 12, 214), (LAX + 6, 192), (LAX - 6, 192)], METAL[1])
    s.polygon([(LAX - 11, 213), (LAX + 11, 213), (LAX + 5, 193), (LAX - 5, 193)], METAL[2])
    s.polygon([(LAX - 9, 212), (LAX + 9, 212), (LAX + 4, 195), (LAX - 4, 195)], LAMPW[0])
    s.rect(LAX - 10, 213, LAX + 10, 215, METAL[3])
    s.rect(LAX - 8, 212, LAX + 8, 213, LAMPW[1])
    s.rect(LAX - 1, 215, LAX + 1, 235, METAL[1])
    s.rect(LAX + 1, 215, LAX + 2, 235, METAL[2])


    # ============================================================== the floor
    s.rect(0, 262, W - 1, H - 1, WOOD[0])
    s.rect(0, 262, W - 1, 266, '#241a12')
    for gy in range(268, H, 8):
        s.rect(0, gy, W - 1, gy, '#3a2417')
        for x0 in range(6, W, 29):
            s.rect(x0, gy, x0 + 7, gy, WOOD[1], only='#3a2417')
    # rug
    s.ellipse(16, 276, 164, 312, RUG[0])
    s.ellipse(18, 278, 162, 310, RUG[1], only=RUG[0])
    s.ellipse(22, 280, 158, 307, RUG[2], only=RUG[1])
    s.ellipse(26, 283, 154, 303, RUG[1], only=RUG[2])
    s.ellipse(30, 285, 150, 299, RUG[2], only=RUG[1])
    for i in range(7):
        s.rect(40 + i * 15, 288, 46 + i * 15, 296, RUG[3], only=RUG[2])
        s.rect(40 + i * 15, 293, 46 + i * 15, 295, RUG[1], only=RUG[3])
    s.rect(16, 308, 164, 310, RUG[0])
    # book stack and a box on the floor
    for i, (bx, by, bc) in enumerate(((4, 288, TERRA), (3, 282, OLIVE), (6, 276, CREAMS))):
        s.rect(bx, by, bx + 26, by + 6, bc[1])
        s.rect(bx, by, bx + 26, by + 1, bc[2], only=bc[1])
        s.rect(bx, by + 5, bx + 26, by + 6, bc[0], only=bc[1])
        s.rect(bx + 3, by + 2, bx + 10, by + 4, bc[3], only=bc[2])
        s.rect(bx + 26, by + 2, bx + 28, by + 6, bc[0])
    s.dither(2, 294, 36, 300, "keep", INK, 0.4)
    s.rect(166, 262, 178, 288, OLIVE[1])
    s.rect(167, 263, 177, 287, OLIVE[2], only=OLIVE[1])
    s.rect(168, 270, 176, 271, OLIVE[0], only=OLIVE[2])
    s.rect(164, 288, 180, 292, METAL[1])
    s.rect(164, 288, 180, 289, METAL[3])
    # cables from the foot, across the floor
    s.line(90, 211, 90, 258, INK)
    s.line(91, 211, 91, 258, '#2b303a')
    s.line(91, 258, 118, 268, INK)
    s.line(118, 268, 126, 296, INK)
    s.line(126, 296, 152, 300, INK)
    s.line(152, 300, 166, 292, INK)
    s.line(92, 258, 119, 269, '#2b303a')
    s.line(119, 269, 127, 297, '#2b303a')
    s.line(127, 297, 153, 301, '#2b303a')
    # a slipper, because nobody is wearing them
    s.ellipse(20, 296, 44, 306, TERRA[1])
    s.ellipse(21, 296, 43, 302, TERRA[2], only=TERRA[1])
    s.ellipse(24, 297, 38, 300, TERRA[3], only=TERRA[2])
    return s
