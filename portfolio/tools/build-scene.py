#!/usr/bin/env python3
"""Draws the three layers of the walk that happens inside the monitor.

They are separate files because they move at different speeds once the hero has
zoomed in: the sky is painted on the screen, the hills drift slowly behind, and
the field carries the road (and the mailbox, which is drawn in build-room.py so
it can be clicked).

Everything is authored at two pixels per screen unit — the monitor's picture is
72 x 42 units, so the field is 576 x 84 pixels and stays sharp when the zoom
lands. Run from the portfolio folder:

    python3 tools/build-scene.py
"""
import pathlib

INK = '#16181f'
PAPER_HI = '#fbf7ec'
GOLD = '#c99a2e'; SUN = '#e2b54a'; SUN_C = '#f0c070'
SKY_1 = '#f7eeda'; SKY_2 = '#f4e6c8'; SKY_3 = '#f0dcb2'; SKY_4 = '#ecd3a4'
HILL_B = '#7c9771'; HILL_B_D = '#6d8a6a'
HILL_M = '#557759'; HILL_M_D = '#476a4e'
HILL_F = '#456349'
MOSS = '#356049'; MOSS_L = '#4d7856'; MOSS_M = '#2d5340'; MOSS_D = '#24422f'
BARK = '#4a3a2c'; LEAF = '#2c4a38'; LEAF_L = '#466f52'
PATH = '#c9b083'; PATH_D = '#a8925f'; PATH_L = '#dcc59a'
FENCE = '#3c4450'; FENCE_L = '#586170'

PX = 2          # pixels per screen unit
H = 42 * PX     # every layer is the height of the screen


class Layer:
    def __init__(self, w):
        self.w = w
        self.runs = []

    def rect(self, x, y, w, h, f):
        if w <= 0 or h <= 0:
            return
        self.runs.append(f'<path d="M{x} {y}h{w}v{h}h-{w}z" fill="{f}"/>')

    def disc(self, cx, cy, r, f):
        for dy in range(-r, r + 1):
            half = int((r * r - dy * dy) ** 0.5)
            self.rect(cx - half, cy + dy, half * 2 + 1, 1, f)

    def hill(self, cx, base, rx, ry, f, rim=None):
        for dx in range(-rx, rx + 1):
            k = 1 - (dx * dx) / float(rx * rx)
            if k <= 0:
                continue
            top = base - int(round(ry * (k ** 0.5)))
            self.rect(cx + dx, top, 1, base - top + 2, f)
            if rim:
                self.rect(cx + dx, top, 1, 1, rim)

    def svg(self):
        return ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" '
                'shape-rendering="crispEdges" role="presentation">%s</svg>\n'
                % (self.w, H, self.w, H, ''.join(self.runs)))


# ------------------------------------------------------------------ sky
# Painted on the screen: it never moves, because it is the furthest thing there.
sky = Layer(72 * PX)
sky.rect(0, 0, sky.w, H, SKY_4)
sky.rect(0, 0, sky.w, 12 * PX, SKY_1)
sky.rect(0, 12 * PX, sky.w, 8 * PX, SKY_2)
sky.rect(0, 20 * PX, sky.w, 6 * PX, SKY_3)

sky.disc(58 * PX, 10 * PX, 8, SUN)
sky.disc(58 * PX, 10 * PX, 5, SUN_C)
sky.rect(57 * PX - 2, 9 * PX - 2, 4, 3, PAPER_HI)
for x, y, w, h in ((58, 2, 2, 5), (58, 18, 2, 5), (47, 9, 5, 2), (68, 9, 5, 2),
                   (50, 4, 3, 3), (65, 4, 3, 3), (50, 15, 3, 3), (65, 15, 3, 3)):
    sky.rect(x * PX, y * PX, w, h, GOLD)

for cx, cy, cw in ((6, 8, 26), (30, 4, 18), (20, 15, 14), (46, 12, 12), (64, 5, 14)):
    x, y = cx * PX, cy * PX
    sky.rect(x + 4, y - 4, cw - 8, 4, PAPER_HI)
    sky.rect(x + 2, y, cw - 4, 4, PAPER_HI)
    sky.rect(x, y + 2, cw, 3, PAPER_HI)
    sky.rect(x + 3, y + 5, cw - 6, 2, SKY_3)

# ------------------------------------------------------------------ hills
# The middle distance: a long ridge, a few trees and one very small house.
hills = Layer(176 * PX)
# no sky fill here: the layer has to stay transparent above the ridge so the
# painted sky (and its sun) shows through
hills.rect(0, 18 * PX, hills.w, H, HILL_B)
for cx, base, rx, ry in ((6, 26, 22, 7), (42, 26, 26, 9), (78, 26, 24, 6),
                         (112, 26, 28, 10), (150, 26, 26, 8)):
    hills.hill(cx * PX, base * PX, rx * 2, ry * 2, HILL_B, rim=HILL_B_D)
for cx, base, rx, ry in ((20, 28, 24, 8), (60, 28, 26, 7), (96, 28, 22, 9),
                         (132, 28, 26, 8), (166, 28, 22, 7)):
    hills.hill(cx * PX, base * PX, rx * 2, ry * 2, HILL_M, rim=HILL_M_D)

# trees on the ridge line
for tx, ty, s in ((14, 22, 1), (34, 20, 1), (56, 22, 1), (88, 21, 1), (104, 23, 1),
                  (126, 20, 1), (146, 22, 1), (168, 21, 1)):
    x, y = tx * PX, ty * PX
    hills.rect(x + 3, y + 10, 2, 8, BARK)
    hills.rect(x - 2, y + 4, 12, 7, LEAF)
    hills.rect(x, y, 8, 5, LEAF)
    hills.rect(x - 2, y + 4, 5, 2, LEAF_L)

# a house with a chimney, far off
hx, hy = 84 * PX, 20 * PX
hills.rect(hx, hy, 26, 14, '#c8915f')
hills.rect(hx, hy, 26, 2, '#e0ac78')
hills.rect(hx - 3, hy - 7, 32, 7, '#a9503a')
hills.rect(hx - 3, hy - 7, 32, 2, '#c8603f')
hills.rect(hx + 19, hy - 12, 4, 6, '#8a5a3b')
hills.rect(hx + 4, hy + 5, 5, 9, '#2b1a10')
hills.rect(hx + 15, hy + 4, 6, 5, GOLD)

# keep the bottom filled so the field can slide over it without a seam
hills.rect(0, 28 * PX, hills.w, H - 28 * PX, HILL_F)

# ------------------------------------------------------------------ field
# The near ground: fence, road, tufts, trees. This is the layer you walk on.
field = Layer(288 * PX)
field.rect(0, 24 * PX, field.w, H - 24 * PX, MOSS)
field.rect(0, 24 * PX, field.w, 8, MOSS_L)
field.rect(0, 26 * PX + 4, field.w, 6, MOSS_M)
field.rect(0, 32 * PX, field.w, H - 32 * PX, MOSS_M)
field.rect(0, 36 * PX, field.w, H - 36 * PX, MOSS_D)

# fence along the horizon, two rails, posts every 18 units
for x in range(4, field.w, 18 * PX):
    field.rect(x, 24 * PX - 2, 3, 26, FENCE)
    field.rect(x, 24 * PX - 2, 2, 26, FENCE_L)
field.rect(0, 24 * PX + 2, field.w, 2, FENCE)
field.rect(0, 24 * PX + 16, field.w, 2, FENCE)

# the road: dirt, two wheel ruts, a lighter crown
field.rect(0, 29 * PX, field.w, 6 * PX, PATH)
field.rect(0, 29 * PX, field.w, 2, PATH_D)
field.rect(0, 35 * PX - 2, field.w, 2, PATH_D)
field.rect(0, 30 * PX, field.w, 2, PATH_L)
for i, x in enumerate(range(6, field.w, 26)):
    field.rect(x + (i % 3) * 5, 31 * PX + (i % 2) * 5, 5, 2, PATH_D)
    field.rect(x + 12, 33 * PX + (i % 2) * 3, 3, 2, PATH_D)
for i, x in enumerate(range(16, field.w, 34)):
    field.rect(x, 30 * PX + (i % 3) * 3, 3, 2, '#dcc59a')

# tufts and stones, so the grass is not a flat wash
for i, x in enumerate(range(5, field.w, 23)):
    y = 25 * PX + (i % 4) * 7 + 8
    field.rect(x, y, 1, 6, MOSS_D)
    field.rect(x + 2, y + 3, 1, 5, MOSS_D)
    field.rect(x + 4, y, 1, 6, MOSS_D)
for i, x in enumerate(range(12, field.w, 31)):
    y = 37 * PX + (i % 3) * 6
    field.rect(x, y, 3, 3, MOSS_D)
    field.rect(x, y, 2, 1, MOSS_M)
for i, x in enumerate(range(9, field.w, 47)):
    field.rect(x, 38 * PX + (i % 2) * 4, 6, 2, MOSS_D)

# trees standing in the grass, on the far side of the road
for tx, base, s in ((46, 27, 1), (150, 26, 1), (232, 27, 1), (268, 26, 1)):
    x, y = tx * PX, base * PX
    field.rect(x + 4, y - 4, 3, 14, BARK)
    field.rect(x - 4, y - 14, 20, 8, LEAF)
    field.rect(x - 2, y - 20, 16, 7, LEAF)
    field.rect(x + 2, y - 24, 8, 5, LEAF)
    field.rect(x - 4, y - 14, 6, 3, LEAF_L)
    field.rect(x + 8, y - 19, 4, 3, LEAF_L)
    field.rect(x + 2, y - 24, 4, 2, LEAF_L)

# a few flowers by the roadside
for i, x in enumerate(range(24, field.w, 38)):
    y = 36 * PX + (i % 3) * 5
    field.rect(x, y, 2, 2, '#f6e3c5')
    field.rect(x + 1, y + 2, 1, 3, MOSS_D)

root = pathlib.Path(__file__).resolve().parent.parent
for name, layer in (('desk-sky', sky), ('desk-hills', hills), ('desk-field', field)):
    out = root / 'assets/svg' / f'{name}.svg'
    out.write_text(layer.svg())
    print(f'{name}.svg  {layer.w}x{H}  {len(layer.runs)} runs')
