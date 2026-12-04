"""Emits the home-screen wallpaper as pixelfont-style path runs (preview.py can read it)."""
import sys

W, H = 128, 96
INK = '#16181f'; PAPER = '#f4efe4'; PAPER_HI = '#fbf7ec'
GOLD = '#c99a2e'; GOLD_L = '#d9ab3c'; SUN = '#e2b54a'; SUN_C = '#f0c070'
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
            rect(cx + dx, top, 1, 1 + (0 if abs(dx) < rx - 2 else 1), rim)


# sky, banded the way a 16-bit background does it: four flat steps, no gradient
rect(0, 0, W, H, SKY_4)
rect(0, 0, W, 14, SKY_1)
rect(0, 14, W, 12, SKY_2)
rect(0, 26, W, 14, SKY_3)
rect(0, 40, W, 18, SKY_4)

# sun, high right, its rays stepping out one pixel at a time
disc(101, 19, 8, SUN)
disc(101, 19, 5, SUN_C)
rect(99, 16, 3, 2, PAPER_HI)
for x, y, w, h in ((100, 3, 2, 3), (100, 32, 2, 3), (86, 18, 3, 2), (113, 18, 3, 2),
                   (90, 8, 2, 2), (110, 8, 2, 2), (90, 28, 2, 2), (110, 28, 2, 2)):
    rect(x, y, w, h, GOLD)

# clouds: a lit top, a flat body, a cool underside
for cx, cy, cw in ((8, 16, 24), (44, 7, 18), (24, 27, 12), (74, 24, 10)):
    rect(cx + 3, cy - 3, cw - 6, 3, PAPER_HI)
    rect(cx + 1, cy, cw - 2, 3, PAPER_HI)
    rect(cx, cy + 1, cw, 2, PAPER_HI)
    rect(cx + 2, cy + 3, cw - 4, 1, SKY_3)

# three hazy hills standing on the horizon, back to front
hill(18, 59, 26, 9, HILL_B, rim=HILL_B_D)
hill(118, 59, 24, 8, HILL_B, rim=HILL_B_D)
hill(58, 60, 30, 12, HILL_M, rim=HILL_M_D)
hill(94, 60, 30, 13, HILL_M, rim=HILL_M_D)
hill(30, 61, 24, 8, HILL_F, rim=HILL_F_D)

# field, four bands of moss
rect(0, 58, W, 2, INK)
rect(0, 60, W, H - 60, MOSS)
rect(0, 60, W, 8, MOSS_L)
rect(0, 68, W, 3, MOSS_M)
rect(0, 78, W, 6, MOSS_M)
rect(0, 84, W, 6, MOSS_D)
rect(0, 90, W, 6, MOSS_D)

# trodden path, 2px steps down to the viewer's feet
for i, y in enumerate(range(60, 96, 2)):
    half = 1 + i // 3
    cx = 56 + i
    rect(cx - half, y, half * 2 + 1, 2, PATH)
    rect(cx - half, y + 1, half * 2 + 1, 1, PATH_D)

# fence along the near edge of the hills
for x in range(3, 127, 16):
    rect(x, 59, 2, 8, FENCE)
    rect(x, 59, 1, 8, FENCE_L)
rect(3, 61, 123, 1, FENCE)
rect(3, 65, 123, 1, FENCE)

# two trees standing in the field
for tx, base in ((13, 72), (112, 74)):
    rect(tx + 2, base - 11, 2, 11, BARK)
    rect(tx - 3, base - 14, 11, 6, LEAF)
    rect(tx - 2, base - 18, 9, 5, LEAF)
    rect(tx + 1, base - 21, 4, 4, LEAF)
    rect(tx - 3, base - 14, 4, 2, LEAF_L)
    rect(tx + 4, base - 17, 2, 2, LEAF_L)
    rect(tx + 1, base - 21, 2, 1, LEAF_L)

# tufts and stones, so the grass is not a flat wash
for x, y in ((4, 74), (9, 69), (19, 78), (27, 72), (36, 82), (41, 76), (48, 84),
             (70, 79), (78, 73), (86, 81), (95, 76), (104, 83), (117, 78), (124, 74)):
    rect(x, y, 1, 3, MOSS_D)
    rect(x + 1, y + 1, 1, 3, MOSS_D)
    rect(x + 2, y, 1, 3, MOSS_D)
for x, y in ((8, 67), (30, 66), (64, 68), (96, 67), (120, 66), (54, 70)):
    rect(x, y, 2, 1, MOSS_D)
for x, y in ((62, 88), (24, 92), (88, 90)):
    rect(x, y, 3, 2, MOSS_D)
    rect(x, y, 2, 1, MOSS_M)

# two birds, far off
for bx, by in ((36, 20), (44, 16)):
    rect(bx, by, 2, 1, FENCE)
    rect(bx + 2, by - 1, 2, 1, FENCE)

svg = (
    '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" '
    'shape-rendering="crispEdges" role="presentation">%s</svg>\n' % (W, H, W, H, ''.join(runs))
)
open(sys.argv[1], 'w').write(svg)
print('wrote', sys.argv[1], len(runs), 'runs')
