#!/usr/bin/env python3
"""Draws the three layers of the walk that happens inside the monitor.

They are separate files because they move at different speeds once the hero has
zoomed in: the sky is painted on the screen, the hills drift slowly behind, and
the ground carries the road (and the mailbox, which is drawn in build-room.py so
it can be clicked).

The grammar is the cartoon grammar: smooth curves, one warm outline, and shading
made of single hard steps. Everything is authored in screen units -- the monitor
shows 72 x 42 of the world at a time -- so one unit here is one unit in the room.
Run from the portfolio folder:

    python3 tools/build-scene.py
"""
import math
import pathlib

OUT = '#3a2418'          # the one outline colour, warm brown rather than black
SW = 0.78                # the one stroke weight out here

SKY = '#f9efdc'
SKY_LOW = '#fdf5e6'
CLOUD, CLOUD_SH = '#fffdf7', '#ecdfc6'
SUN, SUN_IN = '#f3c669', '#fae3a6'

FAR, FAR_SH = '#a9c08f', '#95ae7e'
CROP, CROP_SH = '#bcc78d', '#a8b67c'
MID, MID_SH = '#7ca883', '#669173'
GRASS, GRASS_SH, GRASS_D = '#6f9a6a', '#59855d', '#4b7452'
LEAF, LEAF_SH, LEAF_HI = '#4e8b5f', '#3a6f49', '#6ba97a'
TRUNK, TRUNK_SH = '#8a5a3b', '#6b4226'
ROAD, ROAD_SH, ROAD_HI = '#e6cda4', '#c9ad83', '#f4e4c4'
FENCE, FENCE_SH = '#a9744f', '#8a5a3b'
WALL, WALL_SH = '#f3dcb6', '#dcc09a'
ROOF, ROOF_SH = '#c05f45', '#9c4633'
BARN, BARN_SH = '#b0503a', '#8e3c2b'
GOLD, GOLD_SH = '#f3c669', '#d9a548'
WOOD, WOOD_SH = '#a9744f', '#8a5a3b'
CREAM = '#fbf0d8'
HAY, HAY_SH = '#e0bf7d', '#c6a25c'
STONE, STONE_SH = '#b9b2a2', '#8f8a7c'
PETAL_W, PETAL_G, PETAL_T, PETAL_B, PETAL_P = (
    '#fffdf6', '#f3c669', '#c8603f', '#8aa8c0', '#d99aa0')

out = []


# ------------------------------------------------------------------ primitives
def path(d, fill='none', stroke=OUT, sw=SW, opacity=None):
    o = f' opacity="{opacity}"' if opacity is not None else ''
    out.append(f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw:g}" '
               f'stroke-linecap="round" stroke-linejoin="round"{o}/>')


def flat(d, fill, opacity=None):
    """Fill only: shading steps, shadows, colour laid under a shape."""
    o = f' opacity="{opacity}"' if opacity is not None else ''
    out.append(f'<path d="{d}" fill="{fill}"{o}/>')


def rr(x, y, w, h, r, fill, stroke=OUT, sw=SW):
    out.append(f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{r:g}" ry="{r:g}" '
               f'fill="{fill}" stroke="{stroke}" stroke-width="{sw:g}"/>')


def disc(cx, cy, r, fill, stroke=OUT, sw=SW):
    out.append(f'<circle cx="{cx:g}" cy="{cy:g}" r="{r:g}" fill="{fill}" stroke="{stroke}" '
               f'stroke-width="{sw:g}"/>')


def line(x1, y1, x2, y2, stroke=OUT, sw=SW):
    path(f'M{x1:g} {y1:g}L{x2:g} {y2:g}', 'none', stroke, sw)


def _seed(n):
    return (math.sin(n * 12.9898) * 43758.5453) % 1.0


def blob(cx, cy, rx, ry, fill, jitter=0.14, n=9, seed=1, stroke=OUT, sw=SW):
    """A closed, wobbly, smooth loop: canopies, clouds, bushes, stones."""
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        k = 1 + jitter * (_seed(seed * 31 + i) - 0.5) * 2
        pts.append((cx + math.cos(a) * rx * k, cy + math.sin(a) * ry * k))
    path(_loop(pts), fill, stroke, sw)


def _loop(pts):
    """A closed Catmull-Rom loop through the given points."""
    n = len(pts)
    d = f'M{pts[0][0]:.2f} {pts[0][1]:.2f}'
    for i in range(n):
        p0, p1 = pts[i], pts[(i + 1) % n]
        p_1, p2 = pts[(i - 1) % n], pts[(i + 2) % n]
        c1 = (p0[0] + (p1[0] - p_1[0]) / 6, p0[1] + (p1[1] - p_1[1]) / 6)
        c2 = (p1[0] - (p2[0] - p0[0]) / 6, p1[1] - (p2[1] - p0[1]) / 6)
        d += f'C{c1[0]:.2f} {c1[1]:.2f} {c2[0]:.2f} {c2[1]:.2f} {p1[0]:.2f} {p1[1]:.2f}'
    return d + 'Z'


def through(pts, close=False):
    """A smooth open (or closed) line through a list of points."""
    n = len(pts)
    if close:
        return _loop(pts)
    d = f'M{pts[0][0]:.2f} {pts[0][1]:.2f}'
    for i in range(n - 1):
        p0 = pts[i - 1] if i > 0 else pts[0]
        p1, p2 = pts[i], pts[i + 1]
        p3 = pts[i + 2] if i + 2 < n else pts[-1]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d += f'C{c1[0]:.2f} {c1[1]:.2f} {c2[0]:.2f} {c2[1]:.2f} {p2[0]:.2f} {p2[1]:.2f}'
    return d + ('Z' if close else '')


def cluster(shapes, fill, sw=SW, stroke=OUT):
    """Overlapping lobes as one silhouette: a dark pass, then the fill over it.

    Drawing each lobe with its own outline leaves a web of lines inside the
    shape; drawing the dark pass a hair larger and the fill on top leaves a
    single outline round the outside, the way a cel is inked."""
    for cx, cy, rx, ry, seed, jit in shapes:
        blob(cx, cy, rx + sw * 0.55, ry + sw * 0.55, stroke, jit, 10, seed, 'none', 0)
    for cx, cy, rx, ry, seed, jit in shapes:
        blob(cx, cy, rx, ry, fill, jit, 10, seed, 'none', 0)


def ridge(pts, bottom, fill, stroke=OUT, sw=SW):
    """A hill line: smooth crest, then straight down to `bottom`."""
    path(through(pts) + f'L{pts[-1][0]:.2f} {bottom:g}L{pts[0][0]:.2f} {bottom:g}Z',
         fill, stroke, sw)


def svg(w, h, label, body, cls=''):
    c = f' class="{cls}"' if cls else ''
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w:g}" height="{h:g}" '
            f'viewBox="0 0 {w:g} {h:g}"{c} role="presentation" aria-label="{label}" '
            f'preserveAspectRatio="none">{body}</svg>\n')


def emit(w, name, label, extra=''):
    body = extra + ''.join(out)
    p = root / 'assets/svg' / f'{name}.svg'
    p.write_text(svg(w, 42, label, body))
    print(f'{name}.svg  {w:g}x42  {len(out)} shapes  {len(p.read_text()) // 1024}kb')


root = pathlib.Path(__file__).resolve().parent.parent

# =============================================================================
# the sky: one flat wash, a sun with a hot core, and clouds with shaded bellies
# =============================================================================
flat('M0 0H72V42H0Z', SKY)

# the sun sits high on the right, where the light in the room comes from
for i in range(8):
    a = i * math.pi / 4 + 0.35
    line(57 + math.cos(a) * 5.6, 10 + math.sin(a) * 5.6,
         57 + math.cos(a) * 7.2, 10 + math.sin(a) * 7.2, SUN, 1.1)
blob(57, 10, 4.6, 4.6, SUN, 0.03, 12, 7, OUT, 1)
blob(56.6, 9.5, 3.2, 3.2, SUN_IN, 0.03, 12, 8, 'none', 0)
flat('M60 12Q64 10 63 7Q60 8 60 12Z', SUN, 0.6)


def cloud(cx, cy, s=1, seed=3):
    """Lobes as one silhouette, with a hard shadow along the belly."""
    r = 3.1 * s
    lobes = [(-1.9 * r, 0.35 * r, 0.85), (-0.75 * r, -0.5 * r, 1.0),
             (0.55 * r, -0.15 * r, 0.95), (1.75 * r, 0.45 * r, 0.72)]
    shapes = [(cx + dx, cy + dy, rad * r, rad * r * 0.86, seed + i, 0.05)
              for i, (dx, dy, rad) in enumerate(lobes)]
    cluster(shapes, CLOUD, SW, OUT)
    # the belly: a hard step under the middle, kept inside the outline
    flat(f'M{cx - 1.55 * r:.2f} {cy + 1.02 * r:.2f}'
         f'L{cx - 1.55 * r:.2f} {cy + 0.42 * r:.2f}'
         f'Q{cx:.2f} {cy + 0.9 * r:.2f} {cx + 1.55 * r:.2f} {cy + 0.42 * r:.2f}'
         f'L{cx + 1.55 * r:.2f} {cy + 1.02 * r:.2f}Z', CLOUD_SH)
    # two strokes in the biggest lobe, so a cloud is never a flat lump
    for k in range(2):
        path(f'M{cx - 0.9 * r + k * 0.9 * r:.2f} {cy - 0.5 * r:.2f}'
             f'q{0.42 * r:.2f} {0.1 * r:.2f} {0.85 * r:.2f} {-0.1 * r:.2f}',
             'none', CLOUD_SH, SW * 0.9)


cloud(11, 9.5, 1.05, 1)
cloud(31, 6.5, 0.72, 2)
cloud(45, 12, 0.55, 3)
cloud(64, 6, 0.85, 4)
cloud(24, 15.5, 0.42, 5)
cloud(51, 17.5, 0.36, 6)

# three birds, and nothing else up here
for bx, by, s in ((35, 12.5, 1), (39, 9.6, 0.8), (33, 8.2, 0.7)):
    path(f'M{bx - 1.5 * s:.2f} {by:.2f}q{0.75 * s:.2f} {-0.9 * s:.2f} {1.5 * s:.2f} 0'
         f'q{0.75 * s:.2f} {-0.9 * s:.2f} {1.5 * s:.2f} 0', 'none', '#9c8a72', 0.55)

emit(72, 'lane-sky', 'Daylight sky with a low sun and slow clouds')

# =============================================================================
# the hills: two ridges, worked fields, and the farm that the road runs past
# =============================================================================
out = []

# the far ridge, pale and low
ridge([(-8, 21), (14, 13), (34, 18), (56, 11.5), (78, 17), (100, 12.5),
       (124, 18), (146, 12), (168, 17), (184, 13)], 34, FAR, OUT, SW)
# a second, slightly darker run of mounds poking through it
for cx, cy, rx, ry in ((30, 16, 12, 4.4), (92, 15.5, 14, 4.8), (152, 16, 12, 4.2)):
    blob(cx, cy, rx, ry, FAR_SH, 0.05, 10, int(cx), OUT, SW * 0.9)

# the worked fields: flat bands with a hard crest line, laid down the slope
flat('M-8 18Q20 15 46 18T96 17T146 18T184 17V34H-8Z', CROP)
for i, (x, w) in enumerate(((4, 26), (40, 34), (84, 30), (124, 36), (164, 18))):
    path(f'M{x} 19.4Q{x + w / 2:.1f} {17.6 + (i % 2) * 0.8:.1f} {x + w} 19.2',
         'none', CROP_SH, SW * 0.9)

# the middle ridge, darker, with hedgerows along its shoulder
ridge([(-8, 26), (16, 17.5), (40, 23), (66, 16), (92, 22), (118, 15.5),
       (144, 21), (168, 16.5), (184, 22)], 40, MID, OUT, SW)
for i, (x, w) in enumerate(((2, 22), (30, 26), (62, 30), (98, 24), (130, 28), (162, 20))):
    y = 20 + (i % 3) * 1.4
    path(f'M{x} {y:.1f}Q{x + w / 2:.1f} {y - 2.2:.1f} {x + w} {y:.1f}', 'none', MID_SH, SW)

# conifers standing along the ridge line
for tx, ty, s in ((14, 17.5, 0.42), (44, 14.5, 0.5), (74, 18, 0.38), (108, 14, 0.46),
                  (140, 17, 0.4), (166, 14.5, 0.44)):
    h = 9 * s
    path(f'M{tx:.2f} {ty - h:.2f}L{tx + h * 0.5:.2f} {ty:.2f}L{tx - h * 0.5:.2f} {ty:.2f}Z',
         LEAF, OUT, SW)
    flat(f'M{tx:.2f} {ty - h + 0.6:.2f}L{tx + h * 0.22:.2f} {ty - 0.4:.2f}'
         f'L{tx - h * 0.12:.2f} {ty - 0.4:.2f}Z', LEAF_SH)

# ---------------------------------------------------------------- the farmyard
BASE = 21
hx = 62

# the yard: a hedge, so the fence inside does not fight the fence outside
flat(f'M{hx - 8} {BASE}Q{hx + 10} {BASE - 3.4} {hx + 34} {BASE}Z', CROP_SH)
for i in range(9):
    x = hx - 6 + i * 4.6
    blob(x, BASE - 1.6, 2.6, 2.2, LEAF, 0.18, 8, 60 + i, OUT, SW * 0.85)

# the cottage: walls, a pitched roof, a door, two lit windows, a chimney
rr(hx, BASE - 8, 16, 8, 0.9, WALL)
path(f'M{hx - 3} {BASE - 8}L{hx + 8} {BASE - 13.6}L{hx + 19} {BASE - 8}Z', ROOF)
flat(f'M{hx - 3.4} {BASE - 8.2}Q{hx + 8} {BASE - 11.6} {hx + 19.4} {BASE - 8.2}'
     f'L{hx + 19.4} {BASE - 7.2}Q{hx + 8} {BASE - 10.6} {hx - 3.4} {BASE - 7.2}Z', ROOF_SH)
rr(hx + 11.4, BASE - 15, 2.6, 5.4, 0.7, WOOD, OUT, SW)
rr(hx + 1.8, BASE - 5.4, 3.2, 5.4, 0.6, '#5b3a26', OUT, SW * 0.9)
for wx in (hx + 6.4, hx + 11.6):
    rr(wx, BASE - 6, 3.2, 3.2, 0.6, GOLD, OUT, SW * 0.9)
    line(wx + 1.6, BASE - 6, wx + 1.6, BASE - 2.8, OUT, SW * 0.7)
    line(wx, BASE - 4.4, wx + 3.2, BASE - 4.4, OUT, SW * 0.7)
rr(hx - 3.4, BASE - 1.4, 22.8, 1.5, 0.7, WALL_SH, 'none', 0)

# smoke, drifting off the chimney
for i, (dx, dy, r) in enumerate(((0.4, -2.4, 1.5), (2.2, -4.6, 1.2), (0.6, -6.6, 0.9))):
    blob(hx + 12.6 + dx, BASE - 15 + dy, r, r * 0.9, '#f0e7d6', 0.12, 8, 70 + i, OUT, SW * 0.8)

# the barn: taller, a big cross-braced door, a cupola on the ridge
bx = hx + 21
rr(bx, BASE - 11, 14, 11, 0.9, BARN)
path(f'M{bx - 2.4} {BASE - 11}L{bx + 7} {BASE - 16.4}L{bx + 16.4} {BASE - 11}Z', ROOF)
flat(f'M{bx - 2.8} {BASE - 11.2}Q{bx + 7} {BASE - 14.4} {bx + 16.8} {BASE - 11.2}'
     f'L{bx + 16.8} {BASE - 10.2}Q{bx + 7} {BASE - 13.4} {bx - 2.8} {BASE - 10.2}Z', BARN_SH)
rr(bx + 3.8, BASE - 6.6, 6.4, 6.6, 0.6, '#7a3128', OUT, SW * 0.9)
line(bx + 4.2, BASE - 6.2, bx + 9.8, BASE - 0.6, '#5c2018', SW * 0.9)
line(bx + 9.8, BASE - 6.2, bx + 4.2, BASE - 0.6, '#5c2018', SW * 0.9)
rr(bx + 5.6, BASE - 13.4, 2.8, 2.4, 0.6, WALL_SH, OUT, SW * 0.8)
for i in range(3):
    line(bx + 1.2, BASE - 9 + i * 2.4, bx + 3, BASE - 9 + i * 2.4, BARN_SH, SW * 0.8)

# the windmill, forty units further along the road
wx, wy = 122, BASE
path(f'M{wx - 3.4} {wy}L{wx - 2} {wy - 13}H{wx + 2}L{wx + 3.4} {wy}Z', '#efe2c8')
flat(f'M{wx - 2.6} {wy - 0.6}L{wx - 1.8} {wy - 12.4}H{wx - 0.4}L{wx - 0.8} {wy - 0.6}Z',
     '#fbf4e0')
flat(f'M{wx + 0.6} {wy - 0.6}L{wx + 1} {wy - 12.4}H{wx + 2}L{wx + 2.8} {wy - 0.6}Z', '#dccdad')
path(f'M{wx - 4.6} {wy - 13}L{wx} {wy - 16}L{wx + 4.6} {wy - 13}Z', WOOD)
rr(wx - 1.4, wy - 9.4, 2.8, 2.2, 0.4, '#5b4a35', OUT, SW * 0.7)
rr(wx - 1.4, wy - 5.6, 2.8, 2.2, 0.4, '#5b4a35', OUT, SW * 0.7)
disc(wx, wy - 14.2, 0.9, '#5b4a35', OUT, SW * 0.7)
HUBX, HUBY, ARM = wx, wy - 14.2, 6.6
for i in range(4):
    a = math.pi / 4 + i * math.pi / 2
    dx, dy = math.cos(a), math.sin(a)
    nx, ny = -dy, dx
    tipx, tipy = HUBX + dx * ARM, HUBY + dy * ARM
    line(HUBX, HUBY, tipx, tipy, WOOD_SH, 0.9)
    midx, midy = HUBX + dx * ARM * 0.44, HUBY + dy * ARM * 0.44
    path(f'M{midx + nx * 1.0:.2f} {midy + ny * 1.0:.2f}'
         f'L{tipx + nx * 1.0:.2f} {tipy + ny * 1.0:.2f}'
         f'L{tipx - nx * 0.42:.2f} {tipy - ny * 0.42:.2f}'
         f'L{midx - nx * 0.42:.2f} {midy - ny * 0.42:.2f}Z', WOOD, OUT, 0.7)
    line(tipx, tipy, tipx + nx * 1.0, tipy + ny * 1.0, OUT, 0.7)

# a scatter of sheep in the far field, because a hillside with nothing on it
# is a hillside nobody believes
for sx, sy, s in ((96, 19.4, 1), (101.5, 20.2, 0.85), (91, 20.6, 0.9)):
    blob(sx, sy, 1.5 * s, 1.05 * s, CREAM, 0.16, 8, int(sx * 3), OUT, SW * 0.8)
    disc(sx + 1.3 * s, sy + 0.1, 0.42 * s, '#5b4a3c', 'none', 0)

# the shoulder the field slides over
flat('M-8 23.6Q40 22.4 90 23.4T184 23H184V42H-8Z', MID_SH)

emit(176, 'lane-hills', 'Cartoon hills, a farm, a barn and a windmill')

# =============================================================================
# the field: grass, a fence, the road, and everything the road runs past
# =============================================================================
out = []
W = 288

flat(f'M0 21H{W}V42H0Z', GRASS)
# the far bank, a shade darker, with a hard edge so it reads as a step
flat('M0 21H288V24.4Q236 25.4 180 24.4T0 25.2Z', GRASS_SH)
for i in range(96):
    x = 1.2 + i * 3.0
    h = 0.9 + (_seed(i) * 1.4)
    path(f'M{x:.2f} {21.4:.2f}q0.5 {-h:.2f} {0.9:.2f} {-h * 0.4:.2f}', 'none',
         GRASS_D, SW * 0.8)

# ------------------------------------------------- two poles and a slack wire
for px_ in (62, 234):
    path(f'M{px_ - 0.8:.2f} {21.4:.2f}L{px_ - 0.55:.2f} {9.6:.2f}'
         f'L{px_ + 0.55:.2f} {9.6:.2f}L{px_ + 0.8:.2f} {21.4:.2f}Z', WOOD, OUT, SW)
    flat(f'M{px_ - 0.55:.2f} {10.4:.2f}H{px_ - 0.2:.2f}V{20.6:.2f}H{px_ - 0.55:.2f}Z', WOOD_SH)
    rr(px_ - 1.9, 10, 3.8, 0.8, 0.3, WOOD_SH, OUT, SW * 0.8)
    rr(px_ - 1.5, 11.6, 3.0, 0.62, 0.3, WOOD_SH, OUT, SW * 0.7)
for a, b in ((11.6, 12.1), (13.1, 13.5)):
    mid = (a + b) / 2 + 1.7
    path(f'M62 {a:.2f}Q148 {mid:.2f} 234 {b:.2f}', 'none', '#6b5a46', 0.55)

# ------------------------------------------------------------------- the fence
for x in range(0, W + 1, 16):
    rr(x, 19.8, 1.2, 7.0, 0.5, FENCE)
    flat(f'M{x + 0.2:.2f} 20.6V26.2', FENCE_SH, 1)
    rr(x - 0.45, 19.1, 2.1, 0.9, 0.4, WOOD, OUT, SW * 0.7)
for y, sag in ((21.6, 0.9), (25.2, 1.1)):
    seg = [(-8, y), (24, y - sag * 0.4), (52, y + sag * 0.5), (80, y - sag * 0.3),
           (108, y + sag * 0.4), (136, y - sag * 0.5), (164, y + sag * 0.3),
           (192, y - sag * 0.4), (220, y + sag * 0.5), (248, y - sag * 0.3),
           (276, y + sag * 0.4), (296, y)]
    path(through(seg), 'none', WOOD, 1.15)
    path(through([(p[0], p[1] - 0.4) for p in seg]), 'none', '#c08b60', 0.5)

# a milestone where the lane bends, and a bench someone left facing the view
rr(112, 26.4, 3.4, 3.2, 1.0, '#e9e0cc')
flat('M113 26.8H115.9V27.6H113Z', '#c9c0aa')
for k in range(2):
    path(f'M113.4 {28.2 + k * 0.9:.1f}H115.4', 'none', '#b3a992', 0.4)
path('M116.6 24.4Q119 23 121.4 28.6', 'none', GRASS_SH, 0.6)
rr(198, 24.4, 8.2, 1.3, 0.5, '#c08b60')
for by in (25.7, 26.0):
    path(f'M199 {by:.1f}Q202 {by + 0.9:.1f} 205.4 {by:.1f}', 'none', '#c08b60', 1.0)
for lx in (199, 205.6):
    path(f'M{lx:.1f} 24.2V27.4', 'none', WOOD_SH, 0.9)

# a scarecrow in the far field, cheerful rather than spooky
path('M178.6 21L178.4 14.4H179.4L179.6 21Z', WOOD, OUT, SW * 0.9)
line(174.4, 16.4, 183.6, 16.4, WOOD, 0.9)
flat('M176.6 15.9Q179 14.8 181.4 15.9L182 19.4Q179 20.2 176 19.4Z', '#c8674f')
flat('M176.6 15.9Q179 14.8 181.4 15.9L181.6 17Q179 16 176.9 17Z', '#a9503a')
rr(177.9, 12.6, 2.4, 1.8, 0.6, HAY, OUT, SW * 0.7)
rr(177.2, 11.6, 3.8, 1.0, 0.4, WOOD, OUT, SW * 0.7)
disc(178.4, 14.4, 0.22, OUT, 'none', 0)
disc(179.9, 14.4, 0.22, OUT, 'none', 0)
for k in range(2):
    path(f'M{176 + k * 3.4:.2f} 17.4q1 {0.7} {1.8} {-0.2:.1f}', 'none', HAY_SH, 0.5)
for k in range(3):
    path(f'M{176.4 + k * 1.4:.2f} 19.6q0.4 0.7 0 1.3', 'none', HAY_SH, 0.5)

# ---------------------------------------------------------------------- the road
road_top = [(-8, 29.6), (30, 28.6), (72, 29.4), (114, 28.4), (156, 29.4),
            (198, 28.6), (240, 29.2), (296, 28.4)]
road_bot = [(-8, 34.6), (30, 35.4), (72, 34.6), (114, 35.6), (156, 34.8),
            (198, 35.4), (240, 34.6), (296, 35.2)]
path(through(road_top) + through(road_bot)[1:].replace('M', 'L', 1) + 'Z', ROAD, OUT, SW)
path(through([(p[0], p[1] + 0.7) for p in road_top]), 'none', ROAD_HI, 1.5)
path(through([(p[0], p[1] - 0.6) for p in road_bot]), 'none', ROAD_SH, 1.4)
# two wheel tracks with a strip of grass growing between them
for dy in (2.0, 4.4):
    tr = [(p[0], p[1] + dy) for p in road_top]
    path(through(tr), 'none', ROAD_SH, 1.1)
path(through([(p[0], p[1] + 3.2) for p in road_top]), 'none', GRASS_D, 1.2)
for i in range(26):
    x = 2 + _seed(i * 5 + 1) * (W - 6)
    y = 29.6 + _seed(i * 7 + 3) * 5
    blob(x, y, 0.7 + _seed(i) * 0.5, 0.42, ROAD_SH if i % 3 else ROAD_HI, 0.2, 6, i, 'none', 0)
# one puddle, catching the sky
blob(62, 32.8, 2.8, 1.3, '#a8bdb0', 0.1, 9, 12, OUT, SW * 0.8)
flat('M60.8 32.4Q62 31.7 64.4 32.4Q62.4 33.3 60.8 32.4Z', '#d3e0d4')

# -------------------------------------------------------------------- the verge
verge = [(-8, 35.2), (26, 35.8), (60, 35.0), (96, 35.8), (132, 35.0),
         (168, 35.8), (204, 35.0), (240, 35.6), (296, 34.8)]
path(through(verge) + f'L296 42L-8 42Z', GRASS_D, OUT, SW)
for i in range(58):
    x = -4 + i * 5.1 + _seed(i * 3) * 2.4
    y = 36.4 + _seed(i * 5 + 2) * 4.4
    h = 2.0 + _seed(i * 7) * 2.6
    path(f'M{x:.2f} {y:.2f}q0.5 {-h * 0.6:.2f} {1.2:.2f} {-h:.2f}', 'none', GRASS_SH, SW * 0.9)
    path(f'M{x + 1.2:.2f} {y:.2f}q0.7 {-h * 0.5:.2f} {1.8:.2f} {-h * 0.8:.2f}',
         'none', GRASS_SH, SW * 0.8)

# ------------------------------------------------------------- trees, standing
# behind the road, so the fence still reads in front of them


def broadleaf(x, base, s=1.0, seed=2):
    """A round tree: a forked trunk, three lobes of leaf as one silhouette."""
    path(f'M{x - 1.5 * s:.2f} {base:.2f}'
         f'Q{x - 1.1 * s:.2f} {base - 4 * s:.2f} {x - 0.9 * s:.2f} {base - 7.2 * s:.2f}'
         f'L{x + 0.5 * s:.2f} {base - 7.2 * s:.2f}'
         f'Q{x + 1.2 * s:.2f} {base - 4 * s:.2f} {x + 1.7 * s:.2f} {base:.2f}Z',
         TRUNK, OUT, SW)
    flat(f'M{x - 0.9 * s:.2f} {base - 0.5:.2f}'
         f'Q{x - 0.6 * s:.2f} {base - 4 * s:.2f} {x - 0.4 * s:.2f} {base - 6.4 * s:.2f}'
         f'L{x + 0.1 * s:.2f} {base - 6.4 * s:.2f}'
         f'Q{x + 0.2 * s:.2f} {base - 4 * s:.2f} {x + 0.4 * s:.2f} {base - 0.5:.2f}Z', TRUNK_SH)
    line(x - 0.4 * s, base - 4.6 * s, x - 3.4 * s, base - 8.6 * s, TRUNK, SW * 0.9)
    line(x + 0.4 * s, base - 4.4 * s, x + 3.2 * s, base - 8.4 * s, TRUNK, SW * 0.9)
    cluster([(x - 4.4 * s, base - 10.2 * s, 4.2 * s, 3.4 * s, seed, 0.12),
             (x + 4.2 * s, base - 10.6 * s, 4.0 * s, 3.2 * s, seed + 1, 0.12),
             (x, base - 13.4 * s, 5.4 * s, 4.2 * s, seed + 2, 0.1),
             (x - 0.6 * s, base - 9.6 * s, 4.6 * s, 3.2 * s, seed + 3, 0.1)], LEAF)
    # the shaded underside, then two leaves catching light on top
    flat(f'M{x - 7.4 * s:.2f} {base - 9.4 * s:.2f}'
         f'Q{x:.2f} {base - 6.4 * s:.2f} {x + 7.2 * s:.2f} {base - 9.6 * s:.2f}'
         f'Q{x:.2f} {base - 8.2 * s:.2f} {x - 7.4 * s:.2f} {base - 9.4 * s:.2f}Z', LEAF_SH)
    blob(x - 2.4 * s, base - 14.6 * s, 2.0 * s, 1.3 * s, LEAF_HI, 0.16, 7, seed + 5, 'none', 0)
    blob(x + 2.8 * s, base - 12.6 * s, 1.6 * s, 1.0 * s, LEAF_HI, 0.16, 7, seed + 6, 'none', 0)
    disc(x + 4.6 * s, base - 11.4 * s, 0.6 * s, PETAL_T, 'none', 0)
    disc(x - 5.2 * s, base - 11.2 * s, 0.55 * s, PETAL_G, 'none', 0)
    disc(x - 1.2 * s, base - 8.4 * s, 0.5 * s, PETAL_T, 'none', 0)


def fir(x, base, s=1.0):
    """A conifer: three tiers, the top two stepped back in shade."""
    for i, (wid, top) in enumerate(((3.6, 1.0), (2.9, 0.62), (2.1, 0.24))):
        y = base - 11 * s * top
        w = 2.0 * s * wid * 0.42
        path(f'M{x:.2f} {y - 4.6 * s * top:.2f}L{x + w:.2f} {y + 1.6 * s:.2f}'
             f'L{x - w:.2f} {y + 1.6 * s:.2f}Z', LEAF, OUT, SW * 0.9)
        flat(f'M{x:.2f} {y - 4.2 * s * top:.2f}L{x + w * 0.42:.2f} {y + 1.2 * s:.2f}'
             f'L{x - w * 0.1:.2f} {y + 1.2 * s:.2f}Z', LEAF_SH)
    flat(f'M{x - 0.45 * s:.2f} {base - 1.6 * s:.2f}H{x + 0.55 * s:.2f}V{base:.2f}'
         f'H{x - 0.45 * s:.2f}Z', TRUNK, 1)


broadleaf(38, 27.4, 0.8, 3)
broadleaf(150, 27.8, 0.88, 9)
broadleaf(238, 27.4, 0.76, 15)
fir(96, 27.2, 0.7)
fir(208, 27.6, 0.78)

# bushes and hedgerow, dotting the far bank
for bx, by, s in ((20, 24.8, 0.82), (78, 25.1, 0.7), (132, 24.6, 0.76),
                  (206, 25.1, 0.72), (250, 24.8, 0.82)):
    blob(bx, by, 3.5 * s, 2.0 * s, LEAF, 0.16, 9, int(bx))
    flat(f'M{bx - 2.6 * s:.2f} {by + 0.6 * s:.2f}Q{bx:.2f} {by + 1.6 * s:.2f} '
         f'{bx + 2.4 * s:.2f} {by + 0.4 * s:.2f}Z', LEAF_SH)
    disc(bx - 1.4, by - 0.9, 0.42, PETAL_W, 'none', 0)
    disc(bx + 1.9, by - 0.4, 0.36, PETAL_P, 'none', 0)

# hay bales, milk churns, stones
for hx_, hy_, s in ((86, 33.8, 0.82), (94.4, 34.6, 0.74), (196, 34.4, 0.78)):
    rr(hx_, hy_, 6.4 * s, 4.4 * s, 1.9 * s, HAY)
    flat(f'M{hx_ + 0.4:.2f} {hy_ + 1.2 * s:.2f}H{hx_ + 6 * s:.2f}V{hy_ + 2.4 * s:.2f}'
         f'H{hx_ + 0.4:.2f}Z', HAY_SH, 0.5)
    for k in range(3):
        path(f'M{hx_ + 1.2 + k * 1.8:.2f} {hy_ + 0.5:.2f}V{hy_ + 3.8 * s:.2f}',
             'none', HAY_SH, 0.6 * s)
for mx, my in ((148, 38.4), (151.4, 39.6), (145, 40.2)):
    rr(mx, my, 1.9, 2.4, 0.5, '#efe3cb')
    flat(f'M{mx + 0.2:.2f} {my + 0.2:.2f}H{mx + 1.7:.2f}V{my + 0.8:.2f}'
         f'H{mx + 0.2:.2f}Z', BARN, 0.9)
for i in range(7):
    x = 6 + _seed(i * 11) * 276
    y = 36.2 + _seed(i * 13 + 1) * 4.2
    blob(x, y, 0.9, 0.5, STONE, 0.2, 7, i, OUT, SW * 0.7)
    flat(f'M{x - 0.5:.2f} {y - 0.2:.2f}Q{x:.2f} {y - 0.7:.2f} {x + 0.5:.2f} {y - 0.2:.2f}Z',
         STONE_SH)

# a worn patch of dirt where the path leaves the road for the mailbox
blob(268, 35.2, 7.2, 3.0, ROAD, 0.1, 10, 33, OUT, SW)
flat('M263 36.6Q268 37.4 273 36Q269 35.4 263 36.6Z', ROAD_SH, 0.7)
for sx_, sy_ in ((263.4, 33.4), (271.6, 33), (267.4, 37.6)):
    blob(sx_, sy_, 0.9, 0.62, STONE, 0.18, 7, int(sx_ * 2), OUT, SW * 0.6)

# flowers, in clusters rather than a scatter, so they read as planted
for cx_, cy_, n, petal in ((10, 25.4, 3, PETAL_W), (52, 24.8, 4, PETAL_G),
                           (118, 25.2, 3, PETAL_T), (176, 24.6, 4, PETAL_B),
                           (232, 25.4, 5, PETAL_P), (34, 38.6, 4, PETAL_W),
                           (110, 39.4, 3, PETAL_G), (190, 40, 4, PETAL_W),
                           (246, 38.8, 3, PETAL_T)):
    for k in range(n):
        fx = cx_ + k * 2.6 + _seed(k + cx_) * 1.4
        fy = cy_ + (k % 2) * 1.1
        path(f'M{fx:.2f} {fy + 1.3:.2f}V{fy + 0.3:.2f}', 'none', GRASS_SH, 0.6)
        for a in range(5):
            ang = a * 2 * math.pi / 5 - 0.5
            disc(fx + 0.33 * math.cos(ang), fy + 0.33 * math.sin(ang), 0.31, petal, 'none', 0)
        disc(fx, fy, 0.25, GOLD_SH, 'none', 0)

# two butterflies, and a bee
for bx, by, petal in ((56, 38.4, PETAL_G), (172, 39.6, PETAL_B)):
    disc(bx - 0.5, by, 0.6, petal, OUT, 0.4)
    disc(bx + 0.5, by, 0.6, petal, OUT, 0.4)
    flat(f'M{bx:.2f} {by - 0.55:.2f}V{by + 0.55:.2f}', OUT, 0.35)
for k in range(3):
    path(f'M224 {25:.2f}q{k * 0.6:.1f} {-1:.1f} {k * 1.2:.1f} 0', 'none', '#3b2f22', 0.8)

# two birds on the top rail, and a log someone rolled off the lane
for bx in (46.4, 50.6):
    blob(bx, 21.2, 1.0, 0.8, '#6d7b90', 0.14, 8, int(bx * 3), OUT, SW * 0.7)
    disc(bx + 0.85, 20.8, 0.4, '#6d7b90', OUT, SW * 0.6)
    flat(f'M{bx + 1.2:.2f} 20.8L{bx + 1.9:.2f} 20.6L{bx + 1.2:.2f} 21.1Z', GOLD_SH)
    disc(bx + 0.95, 20.7, 0.12, OUT, 'none', 0)
blob(58, 39.2, 4.6, 1.5, TRUNK, 0.1, 9, 91, OUT, SW)
flat('M56.4 38.4Q58 37.8 59.8 38.4Q58 38.9 56.4 38.4Z', TRUNK_SH)
blob(58.6, 38.9, 1.2, 0.55, '#d9c3a4', 0.2, 7, 92, OUT, SW * 0.6)
disc(61.8, 39.4, 0.32, '#7e8f66', 'none', 0)

emit(W, 'lane-field', 'A cartoon lane, fence, field and verge')
