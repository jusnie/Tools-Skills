#!/usr/bin/env python3
"""Builds the three lane layers inside the monitor, in the room's pixel language.

The lane keeps the dimensions the walk was built on — sky 72, hills 176, field
288 units wide, 42 tall, the field panning a full unit per unit walked — so
`main.js` needs no new maths. What changes is the grammar: these are painted
with `skills/pixel-art-studio` and emitted as SVG by `pixelsvg`, in the same
dusk palette as the room (cool sky, warm lit windows, four-tone ramps, dither
only at seams).

Run:  python3 tools/build-scene.py
"""
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent.parent / 'skills/pixel-art-studio/scripts'))

import pixelsvg  # noqa: E402
from pixelstudio import Sprite, ramp, mix  # noqa: E402

H = 42
INK = '#101720'

# dusk, from the top of the sky down to the verge
SKY = ['#101725', '#182238', '#22314a', '#2f4560', '#436378', '#6d8f9b', '#b6bfa8', '#e8c894']
CLOUD = ['#243348', '#33465e', '#4d6480']
MOON = ['#f2e8c8', '#fff6df']
FAR = ['#1b2a3a', '#24384a', '#2e4657']
NEAR = ['#182a2c', '#20383a', '#294a44', '#38604f']
GRASS = ['#1f2f2b', '#283d36', '#334e42', '#41614f', '#54745a']
ROAD = ['#332f2a', '#3f3a32', '#4c4639', '#5a5344']
WOOD = ['#2a1b12', '#3d2617', '#54351f', '#70482a']
LIT = ['#f0c070', '#ffe3a2']
GOLD = ['#8a6220', '#c08f34', '#e8b95f']
PLANT = ['#26422c', '#39643c', '#4f8850']
FLOWER = ['#b5563c', '#d4794f', '#e8b95f']


def ridge(s, pts, tones, top_tone=None):
    """A landform: solid body, then a lit crest one pixel thick."""
    s.polygon(pts, tones[0])
    for i in range(1, len(tones)):
        s.polygon([(x, y + i * 2) for x, y in pts], tones[i], only=tones[i - 1])
    if top_tone:
        for i in range(len(pts) - 1):
            x0, y0 = pts[i]
            x1, y1 = pts[i + 1]
            s.line(x0, y0, x1, y1, top_tone)


def tree(s, x, base, h, tones, wide=3):
    """A round-crowned tree, clustered so it reads as one mass."""
    s.rect(x, base - h // 2, x, base, tones[0])
    s.polygon([(x - wide, base - h // 2), (x, base - h), (x + wide, base - h // 2),
               (x + wide - 1, base - h // 2 + 2), (x - wide + 1, base - h // 2 + 2)], tones[0])
    s.polygon([(x - wide + 1, base - h // 2 - 2), (x, base - h + 2),
               (x + wide - 2, base - h // 2 - 2)], tones[1], only=tones[0])
    s.px(x - 1, base - h + 2, tones[2])


def fir(s, x, base, h, tones):
    for i in range(h // 2):
        w = i // 2
        s.rect(x - w, base - h + i * 2, x + w, base - h + i * 2 + 1, tones[0])
    s.rect(x, base - 2, x, base, tones[0])


def tuft(s, x, y, tones, tall=2):
    s.px(x, y, tones[2])
    s.px(x, y - 1, tones[2])
    s.px(x - 1, y, tones[1])
    s.px(x + 1, y, tones[1])
    if tall > 2:
        s.px(x + 1, y - 1, tones[2])


# ===================================================================== the sky
def sky():
    s = Sprite(72, H)
    for i, tone in enumerate(SKY):
        y0 = i * 5
        s.rect(0, y0, 71, H, tone)
    for i in range(len(SKY) - 1):
        s.dither(0, (i + 1) * 5 - 2, 71, (i + 1) * 5 + 1, SKY[i], SKY[i + 1], 0.5)
    # stars: sparse, only the ones a dusk sky would still show
    for sx, sy in ((6, 3), (19, 6), (33, 2), (44, 7), (58, 4), (65, 9), (12, 11), (50, 12)):
        s.px(sx, sy, '#cfd9e6' if (sx + sy) % 3 else '#8e9db5')
    # a low moon, half hidden by the ridge later
    s.circle(60, 9, 3, MOON[0], fill=True)
    s.circle(61, 8, 2, MOON[1], fill=True)
    s.dither(57, 6, 64, 13, 'keep', MOON[0], 0.22)
    # two flat clouds, wide and slow
    for cx, cy, cw in ((3, 6, 24), (34, 13, 17), (50, 19, 18)):
        s.rect(cx + 2, cy, cx + cw - 2, cy, CLOUD[1])
        s.rect(cx, cy + 1, cx + cw, cy + 1, CLOUD[0])
        s.rect(cx + 3, cy + 2, cx + cw - 3, cy + 2, CLOUD[1], only=CLOUD[0])
        s.dither(cx + 1, cy + 3, cx + cw - 1, cy + 3, CLOUD[0], SKY[4], 0.5)
        s.rect(cx + 4, cy + 2, cx + cw - 4, cy + 2, mix(CLOUD[1], SKY[6], 0.35), only=CLOUD[1])
    # birds, two of them, as dashes
    for bx, by in ((26, 9), (31, 7)):
        s.px(bx, by, SKY[1])
        s.px(bx + 1, by - 1, SKY[1])
        s.px(bx + 2, by, SKY[1])
    return s


# ==================================================================== the hills
def hills():
    s = Sprite(176, H)
    # the far ridge, cool and low-contrast
    ridge(s, [(0, 24), (14, 20), (30, 22), (46, 17), (62, 21), (78, 18), (96, 22),
              (112, 19), (128, 23), (146, 20), (162, 23), (176, 21), (176, 30), (0, 30)],
          FAR, FAR[2])
    # a windmill on the far ridge
    s.rect(84, 8, 85, 18, FAR[2])
    s.rect(80, 9, 89, 10, FAR[2])
    for i in range(4):
        s.line(81 + i * 2, 10, 78 + i * 3, 14, FAR[2])
    # the near ridge
    ridge(s, [(0, 28), (18, 25), (34, 27), (52, 23), (70, 26), (88, 24), (104, 27),
              (122, 25), (140, 27), (158, 24), (176, 26), (176, 34), (0, 34)],
          NEAR, NEAR[3])
    # a farmhouse with two lit windows
    hx = 108
    s.rect(hx, 18, hx + 15, 26, NEAR[1])
    s.rect(hx, 18, hx + 15, 19, NEAR[2], only=NEAR[1])
    s.polygon([(hx - 2, 18), (hx + 7, 12), (hx + 17, 18)], NEAR[1])
    s.line(hx - 1, 18, hx + 7, 13, NEAR[3])
    s.line(hx + 8, 13, hx + 16, 18, NEAR[3])
    s.rect(hx + 2, 21, hx + 4, 23, LIT[0])
    s.rect(hx + 10, 21, hx + 12, 23, LIT[1])
    s.rect(hx + 6, 23, hx + 9, 26, WOOD[1])
    s.dither(hx + 1, 24, hx + 16, 27, 'keep', LIT[0], 0.12)
    # trees along the ridge, in clusters
    for tx, th, tw in ((10, 9, 4), (22, 7, 3), (48, 10, 4), (58, 6, 3),
                       (132, 8, 3), (148, 10, 4), (164, 7, 3)):
        tree(s, tx, 26, th, NEAR, tw)
    # a barn further out
    s.rect(24, 17, 36, 26, WOOD[2])
    s.polygon([(23, 17), (30, 12), (37, 17)], WOOD[1])
    s.line(23, 17, 30, 12, WOOD[3])
    s.rect(27, 19, 33, 26, WOOD[0])
    s.rect(29, 19, 31, 21, GRASS[1])
    s.rect(27, 22, 33, 23, WOOD[1])
    return s


# ==================================================================== the field
def field():
    W = 288
    s = Sprite(W, H)
    # the ground itself, horizon at 24
    s.rect(0, 24, W - 1, H - 1, GRASS[2])
    s.dither(0, 24, W - 1, 27, GRASS[1], GRASS[2], 0.5)
    s.rect(0, 24, W - 1, 25, GRASS[3])
    for i in range(0, W, 6):
        s.rect(i, 27, i + 3, 29, GRASS[1], only=GRASS[2])
    s.rect(0, 38, W - 1, H - 1, GRASS[1])
    s.dither(0, 36, W - 1, 39, GRASS[2], GRASS[1], 0.5)
    # the road: a band with a crown, ruts and gravel
    s.rect(0, 29, W - 1, 37, ROAD[2])
    s.rect(0, 30, W - 1, 36, ROAD[3], only=ROAD[2])
    s.rect(0, 29, W - 1, 29, ROAD[1])
    s.dither(0, 37, W - 1, 38, ROAD[2], GRASS[1], 0.5)
    for i in range(0, W, 7):
        s.rect(i, 33, i + 3, 33, ROAD[1])
        s.px(i + 2, 31, ROAD[2])
        s.px(i + 5, 35, ROAD[1])
    # verge tufts, stones, flowers
    for i in range(0, W, 4):
        x = i + (i * 7) % 5
        if 26 < x < 276 or x > 282:
            tuft(s, x, 39, GRASS, 3 if (i % 12) else 2)
    for i in range(0, W, 9):
        s.rect(i, 28, i + 2, 28, GRASS[4])
    for i in range(2, W, 7):
        if not (232 < i < 280):
            tuft(s, i, 27, GRASS, 2)
    for sx, sy in ((18, 29), (74, 39), (120, 28), (190, 39), (238, 29), (270, 39)):
        s.rect(sx, sy, sx + 1, sy, GRASS[4])
    for fx, fy in ((40, 38), (96, 28), (150, 38), (206, 29), (252, 38)):
        s.px(fx, fy, FLOWER[1])
        s.px(fx + 1, fy, FLOWER[2])
    # a fence, in two stretches, on the far verge only
    for start, stop in ((0, 96), (150, 232)):
        for fx in range(start + 8, stop, 16):
            s.rect(fx, 24, fx, 27, WOOD[2])
            s.rect(fx - 7, 25, fx + 7, 25, WOOD[2])
            s.rect(fx - 7, 26, fx, 26, WOOD[1])
            s.px(fx, 23, WOOD[3])
    # telephone poles with a sagging wire
    for px_ in (52, 150, 236):
        s.rect(px_, 12, px_ + 1, 30, WOOD[1])
        s.rect(px_, 12, px_, 30, WOOD[2])
        s.rect(px_ - 3, 13, px_ + 4, 13, WOOD[1])
        s.rect(px_, 30, px_ + 1, 31, WOOD[0])
    for x0, x1 in ((53, 150), (151, 236), (237, 288)):
        span = x1 - x0
        for i in range(span):
            k = i / span
            y = 13 + int(3 * 4 * k * (1 - k))
            s.px(x0 + i, y, mix(WOOD[0], SKY[2], 0.25))
    # bushes and a hay bale
    for bx, bw in ((58, 11), (150, 13), (226, 10), (272, 11)):
        s.ellipse(bx, 25, bx + bw, 30, PLANT[0])
        s.ellipse(bx + 1, 24, bx + bw - 1, 28, PLANT[1], only=PLANT[0])
        s.ellipse(bx + 3, 24, bx + bw - 3, 26, PLANT[2], only=PLANT[1])
    s.rect(86, 26, 96, 31, GOLD[1])
    s.rect(87, 26, 95, 27, GOLD[2], only=GOLD[1])
    s.dither(86, 31, 96, 32, GOLD[0], GRASS[1], 0.5)
    # a signpost where the path leaves the road for the box
    s.rect(255, 22, 256, 33, WOOD[1])
    s.rect(251, 23, 259, 26, WOOD[2])
    s.rect(252, 24, 258, 25, GRASS[4], only=WOOD[2])
    # the worn patch that leads off the road to the mailbox
    s.polygon([(258, 36), (268, 36), (272, 41), (256, 41)], GRASS[4])
    s.polygon([(259, 37), (267, 37), (270, 40), (257, 40)], GRASS[3])
    # fireflies over the verge, the one warm thing out here at night
    for fx, fy in ((64, 33), (112, 30), (176, 34), (240, 31)):
        s.px(fx, fy, LIT[1])
        s.px(fx, fy - 1, LIT[0])
    return s


def emit(sprite, w, name, label):
    paths, stats = pixelsvg.to_paths(sprite)
    body = pixelsvg.group(paths)
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{H}" '
           f'viewBox="0 0 {w} {H}" role="img" aria-label="{label}">{body}</svg>\n')
    (ROOT / 'assets/svg' / f'{name}.svg').write_text(svg)
    print(f'{name}.svg {w}x{H} {stats["rects"]} rects {len(svg) // 1024}kb')


if __name__ == '__main__':
    emit(sky(), 72, 'lane-sky', 'Dusk sky with a low moon and slow cloud')
    emit(hills(), 176, 'lane-hills', 'Hills, a farmhouse, a barn, a windmill and trees')
    emit(field(), 288, 'lane-field', 'A lane at dusk with a fence, poles and a verge')
