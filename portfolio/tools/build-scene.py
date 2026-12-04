"""Emits the home-screen wallpaper as pixelfont-style path runs (preview.py can read it)."""
import sys

W, H = 144, 84
INK = '#16181f'; PAPER = '#f4efe4'; PAPER_HI = '#fbf7ec'
GOLD = '#c99a2e'; SUN = '#e2b54a'; SUN_C = '#f0c070'
SKY_1 = '#f7eeda'; SKY_2 = '#f4e6c8'; SKY_3 = '#f0dcb2'; SKY_4 = '#ecd3a4'
HILL_B = '#6d8a6a'; HILL_B_D = '#5c7a5c'
HILL_M = '#557759'; HILL_M_D = '#476a4e'
HILL_F = '#456349'; HILL_F_D = '#395641'
MOSS = '#356049'; MOSS_L = '#4d7856'; MOSS_M = '#2d5340'; MOSS_D = '#24422f'
BARK = '#4a3a2c'; LEAF = '#2c4a38'; LEAF_L = '#466f52'
PATH = '#c9b083'; PATH_D = '#a8925f'
FENCE = '#3c4450'; FENCE_L = '#586170'

runs = []


def rect(x, y, w, h, f):
    if w <= 0 or h <= 0:
        return
    runs.append(f'<path d="M{x} {y}h{w}v{h}h-{w}z" fill="{f}"/>')


def disc(cx, cy, r, f):
    for dy in range(-r, r + 1):
        half = int((r * r - dy * dy) ** 0.5)
        rect(cx - half, cy + dy, half * 2 + 1, 1, f)


def hill(cx, base, rx, ry, f, rim=None):
    for dx in range(-rx, rx + 1):
        k = 1 - (dx * dx) / float(rx * rx)
        if k <= 0:
            continue
        top = base - int(round(ry * (k ** 0.5)))
        rect(cx + dx, top, 1, base - top, f)
        if rim:
            rect(cx + dx, top, 1, 1, rim)


# sky, banded the way a 16-bit background does it: four flat steps, no gradient
rect(0, 0, W, H, SKY_4)
rect(0, 0, W, 12, SKY_1)
rect(0, 12, W, 12, SKY_2)
rect(0, 24, W, 10, SKY_3)
rect(0, 34, W, 12, SKY_4)

# sun, high right, its rays stepping out one pixel at a time
disc(116, 16, 7, SUN)
disc(116, 16, 4, SUN_C)
rect(114, 14, 3, 2, PAPER_HI)
for x, y, w, h in ((115, 3, 2, 3), (115, 26, 2, 3), (103, 15, 3, 2), (127, 15, 3, 2),
                   (107, 7, 2, 2), (124, 7, 2, 2), (107, 23, 2, 2), (124, 23, 2, 2)):
    rect(x, y, w, h, GOLD)

# clouds: a lit top, a flat body, a cool underside
for cx, cy, cw in ((8, 13, 24), (44, 6, 18), (26, 23, 12), (84, 19, 10)):
    rect(cx + 3, cy - 3, cw - 6, 3, PAPER_HI)
    rect(cx + 1, cy, cw - 2, 3, PAPER_HI)
    rect(cx, cy + 1, cw, 2, PAPER_HI)
    rect(cx + 2, cy + 3, cw - 4, 1, SKY_3)

# hazy hills standing on the horizon, back to front
hill(16, 47, 24, 8, HILL_B, rim=HILL_B_D)
hill(132, 47, 22, 7, HILL_B, rim=HILL_B_D)
hill(56, 47, 28, 11, HILL_M, rim=HILL_M_D)
hill(94, 47, 28, 12, HILL_M, rim=HILL_M_D)
hill(30, 48, 22, 7, HILL_F, rim=HILL_F_D)

# field, four bands of moss
rect(0, 46, W, 1, '#1e3a2b')
rect(0, 47, W, H - 47, MOSS)
rect(0, 47, W, 8, MOSS_L)
rect(0, 55, W, 3, MOSS_M)
rect(0, 64, W, 6, MOSS_M)
rect(0, 70, W, 7, MOSS_D)
rect(0, 77, W, 7, MOSS_D)

# trodden path, 2px steps down to the viewer's feet
for i, y in enumerate(range(48, 84, 2)):
    half = 1 + i // 3
    cx = 60 + i
    rect(cx - half, y, half * 2 + 1, 2, PATH)
    rect(cx - half, y + 1, half * 2 + 1, 1, PATH_D)

# fence along the near edge of the hills
for x in range(3, W - 2, 16):
    rect(x, 47, 2, 8, FENCE)
    rect(x, 47, 1, 8, FENCE_L)
rect(3, 49, W - 6, 1, FENCE)
rect(3, 53, W - 6, 1, FENCE)

# two trees standing in the field
for tx, base in ((13, 60), (118, 62)):
    rect(tx + 2, base - 11, 2, 11, BARK)
    rect(tx - 3, base - 14, 11, 6, LEAF)
    rect(tx - 2, base - 18, 9, 5, LEAF)
    rect(tx + 1, base - 21, 4, 4, LEAF)
    rect(tx - 3, base - 14, 4, 2, LEAF_L)
    rect(tx + 4, base - 17, 2, 2, LEAF_L)
    rect(tx + 1, base - 21, 2, 1, LEAF_L)

# tufts and stones, so the grass is not a flat wash
for x, y in ((4, 64), (9, 59), (19, 68), (27, 62), (36, 72), (41, 66), (48, 74),
             (70, 69), (78, 63), (86, 71), (95, 66), (104, 73), (117, 68), (128, 64),
             (134, 72), (58, 58)):
    rect(x, y, 1, 3, MOSS_D)
    rect(x + 1, y + 1, 1, 3, MOSS_D)
    rect(x + 2, y, 1, 3, MOSS_D)
for x, y in ((8, 57), (30, 56), (64, 58), (96, 57), (122, 56), (54, 60), (140, 58)):
    rect(x, y, 2, 1, MOSS_D)
for x, y in ((62, 78), (24, 80), (88, 79), (110, 77)):
    rect(x, y, 3, 2, MOSS_D)
    rect(x, y, 2, 1, MOSS_M)

# two birds, far off
for bx, by in ((34, 18), (42, 14)):
    rect(bx, by, 2, 1, FENCE)
    rect(bx + 2, by - 1, 2, 1, FENCE)
svg = (
    '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" '
    'shape-rendering="crispEdges" role="presentation">%s</svg>\n' % (W, H, W, H, ''.join(runs))
)
open(sys.argv[1], 'w').write(svg)
print('wrote', sys.argv[1], len(runs), 'runs')
