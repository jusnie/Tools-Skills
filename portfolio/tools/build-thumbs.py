#!/usr/bin/env python3
"""Builds the four project thumbnails: 96 x 64 pixel covers, one per project.

Same palette family as the room, so the cards below the hero do not read as a
different site. Each cover is a small composition, not an icon: a horizon, a
subject, and a light that explains the subject.

Run:  python3 tools/build-thumbs.py
"""
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent.parent / 'skills/pixel-art-studio/scripts'))

import pixelsvg  # noqa: E402
from pixelstudio import Sprite, mix  # noqa: E402

W, H = 96, 64

SKY = ['#0f1622', '#182234', '#233047', '#32445e', '#4a6379', '#75919c']
GOLD = ['#8a6220', '#c08f34', '#e8b95f', '#ffe3a2']
CREAM = ['#8e8468', '#b6ab8c', '#d6cdb2', '#eee7d2']
GREEN = ['#1f3330', '#29453c', '#37604c', '#4b7d5c']
WOOD = ['#2a1b12', '#3d2617', '#54351f', '#70482a']
TERRA = ['#5e2a20', '#8c3f2e', '#b5563c', '#d4794f']
BONDI = ['#2c5f5c', '#3f8079', '#5aa79c', '#7cc4b4']
STEEL = ['#232a34', '#333d4a', '#485566', '#65728a']


def sky(s, tones=SKY, horizon=40):
    s.rect(0, 0, W - 1, H - 1, tones[0])
    for i, tone in enumerate(tones):
        y = i * (horizon // len(tones))
        s.rect(0, y, W - 1, H - 1, tone)
    for i in range(len(tones) - 1):
        y = (i + 1) * (horizon // len(tones))
        s.dither(0, y - 2, W - 1, y + 1, tones[i], tones[i + 1], 0.5)


def stars(s, seed=3):
    for i in range(26):
        x = (i * 37 + seed * 11) % W
        y = (i * 13 + seed * 7) % 26
        s.px(x, y, '#cfd9e6' if i % 4 else '#8e9db5')


def meadowlight():
    s = Sprite(W, H)
    sky(s, SKY, 44)
    stars(s, 1)
    s.circle(70, 14, 8, '#e9dfbc', fill=True)
    s.circle(72, 13, 7, '#fff4d8', fill=True)
    s.dither(60, 5, 82, 24, 'keep', '#e9dfbc', 0.25)
    s.polygon([(0, 44), (16, 38), (34, 42), (52, 37), (72, 41), (96, 38), (96, 64), (0, 64)], GREEN[1])
    s.polygon([(0, 50), (22, 46), (44, 50), (68, 46), (96, 49), (96, 64), (0, 64)], GREEN[2])
    s.line(0, 50, 22, 46, GREEN[3])
    s.line(22, 46, 44, 50, GREEN[3])
    s.line(44, 50, 68, 46, GREEN[3])
    s.rect(24, 34, 26, 50, WOOD[1])
    s.ellipse(16, 26, 36, 40, GREEN[0])
    s.ellipse(18, 25, 33, 36, GREEN[1], only=GREEN[0])
    s.ellipse(21, 24, 29, 31, GREEN[2], only=GREEN[1])
    for fx, fy in ((14, 46), (40, 43), (62, 52), (80, 41), (30, 56)):
        s.px(fx, fy, GOLD[3])
    s.rect(0, 60, W - 1, 63, GREEN[0])
    return s


def signal():
    s = Sprite(W, H)
    sky(s, ['#0c1220', '#141d2e', '#1e2b40', '#2a3a53'], 52)
    stars(s, 5)
    s.polygon([(0, 52), (18, 46), (40, 50), (62, 45), (96, 49), (96, 64), (0, 64)], STEEL[0])
    s.line(0, 52, 18, 46, STEEL[2])
    s.line(18, 46, 40, 50, STEEL[2])
    s.line(40, 50, 62, 45, STEEL[2])
    # the mast, its guy wires, and three arcs of signal
    s.rect(47, 12, 48, 50, STEEL[2])
    s.rect(53, 12, 54, 50, STEEL[2])
    for i in range(14):
        s.px(49 + i // 2, 14 + i * 2, STEEL[1])
        s.px(52 - i // 2, 14 + i * 2, STEEL[1])
    s.rect(46, 11, 55, 13, TERRA[2])
    s.px(51, 8, GOLD[3])
    for r, tone in ((16, GOLD[0]), (22, GOLD[1]), (28, GOLD[2])):
        for a in range(-60, 61, 4):
            import math
            x = 51 + int(r * math.cos(math.radians(a)))
            y = 20 + int(r * 0.9 * math.sin(math.radians(a)))
            if 0 <= x < W and 0 <= y < H and abs(a) < 70:
                s.px(x, y, tone)
    s.rect(0, 60, W - 1, 63, STEEL[0])
    return s


def lantern():
    s = Sprite(W, H)
    s.rect(0, 0, W - 1, H - 1, '#12161f')
    # a panel floating in the dark, lit by the lamp beside it
    s.rect(10, 12, 74, 54, '#0a0d13')
    s.rect(12, 14, 72, 52, '#1b2430')
    s.rect(12, 14, 72, 19, '#242f3e')
    s.rect(13, 15, 39, 17, '#e2d8c0', only='#242f3e')
    s.rect(13, 15, 39, 16, '#e2d8c0')
    for i in range(3):
        s.px(64 + i * 3, 16, '#7b8592')
    s.rect(16, 23, 52, 25, '#2c3646')
    for row in range(4):
        s.rect(17, 27 + row * 6, 40 + (row % 2) * 8, 28 + row * 6, '#485566')
        s.rect(17, 30 + row * 6, 30, 31 + row * 6, '#65728a')
    s.rect(58, 47, 70, 51, TERRA[2])
    s.rect(58, 47, 70, 48, TERRA[3], only=TERRA[2])
    # the lantern itself, and the light it throws across the panel
    s.rect(82, 22, 84, 26, STEEL[2])
    s.rect(78, 26, 88, 38, STEEL[1])
    s.rect(79, 27, 87, 36, GOLD[2])
    s.rect(80, 28, 86, 34, GOLD[3])
    s.rect(82, 29, 84, 33, '#fffbe8')
    s.rect(77, 38, 89, 40, STEEL[2])
    s.dither(60, 22, 76, 40, 'keep', GOLD[2], 0.16)
    s.dither(64, 24, 74, 38, 'keep', GOLD[3], 0.12)
    return s


def notes():
    s = Sprite(W, H)
    s.rect(0, 0, W - 1, H - 1, WOOD[0])
    for y in range(0, H, 6):
        s.rect(0, y, W - 1, y, WOOD[1])
    # an open notebook: two pages, a spine, a sketch on the right
    s.rect(8, 10, 88, 56, CREAM[1])
    s.rect(9, 11, 87, 55, CREAM[2], only=CREAM[1])
    s.rect(9, 11, 87, 13, CREAM[3], only=CREAM[2])
    s.rect(45, 11, 48, 55, CREAM[0])
    s.rect(46, 12, 47, 54, mix(CREAM[0], '#000000', 0.15))
    for i in range(9):
        y = 18 + i * 4
        s.rect(12, y, 40 - (i % 3) * 5, y, CREAM[0])
    # the sketch: the same lane, in miniature
    s.polygon([(52, 40), (62, 34), (72, 38), (84, 33), (84, 44), (52, 44)], GREEN[1])
    s.line(52, 40, 62, 34, GREEN[2])
    s.line(62, 34, 72, 38, GREEN[2])
    s.circle(78, 26, 4, CREAM[1], fill=True)
    s.rect(52, 44, 84, 46, '#8e8468')
    s.rect(60, 40, 61, 50, WOOD[2])
    s.rect(57, 41, 64, 42, WOOD[3])
    # a pencil across the page
    s.rect(20, 48, 44, 50, GOLD[1])
    s.rect(20, 48, 44, 48, GOLD[2])
    s.rect(44, 48, 48, 50, CREAM[3])
    s.px(48, 49, '#12141c')
    s.dither(8, 56, 90, 62, 'keep', WOOD[0], 0.45)
    return s


COVERS = (
    ('thumb-meadowlight', meadowlight, 'A meadow at dusk under a big moon'),
    ('thumb-signal', signal, 'A radio mast on a ridge sending three arcs of signal'),
    ('thumb-lantern', lantern, 'A dark interface panel lit by a lantern'),
    ('thumb-notes', notes, 'An open notebook with a sketch of the lane'),
)

if __name__ == '__main__':
    for name, fn, label in COVERS:
        sprite = fn()
        paths, stats = pixelsvg.to_paths(sprite)
        body = pixelsvg.group(paths)
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
               f'viewBox="0 0 {W} {H}" role="img" aria-label="{label}">{body}</svg>\n')
        (ROOT / 'assets/svg' / f'{name}.svg').write_text(svg)
        print(f'{name}.svg {W}x{H} {stats["rects"]} rects {len(svg) // 1024}kb')
