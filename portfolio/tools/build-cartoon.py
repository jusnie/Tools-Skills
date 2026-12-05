#!/usr/bin/env python3
"""A style test: the same roadside scene, drawn as a cel-shaded cartoon.

Nothing here is a photo or a brush: it is still generated, still SVG, still a
handful of flat fills. What changes is the grammar -- smooth curves instead of a
pixel grid, one dark outline instead of a one-pixel border, and shading that is
one hard step darker rather than a dithered ramp.

Run from the portfolio folder:

    python3 tools/build-cartoon.py
"""
import math
import pathlib

W, H = 480, 280
OUT = '#3a2418'          # the one outline colour, warm rather than black
SKY = '#f9efdc'
CLOUD, CLOUD_SH = '#fffdf9', '#e7d9bf'
SUN, SUN_IN = '#f3c669', '#fae3a6'
FAR, FAR_SH = '#a9c08f', '#8fae7c'
MID, MID_SH = '#86b389', '#6c9a74'
GRASS, GRASS_SH = '#6f9a6a', '#59855d'
ROAD, ROAD_SH, ROAD_HI = '#e2c9a1', '#c9ad83', '#f0ddba'
LEAF, LEAF_SH, LEAF_HI = '#4e8b5f', '#3a6f49', '#6ba97a'
TRUNK, TRUNK_SH = '#7a4f33', '#5d3a25'
WALL, WALL_SH = '#f3dcb6', '#dcc09a'
ROOF, ROOF_SH = '#c05f45', '#9c4633'
BARN, BARN_SH = '#b0503a', '#8e3c2b'
GOLD, GOLD_SH = '#f3c669', '#d9a548'
WOOD, WOOD_SH = '#a9744f', '#8a5a3b'

out = []


def path(d, fill='none', stroke=OUT, sw=3, extra=''):
    out.append(f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" '
               f'stroke-linejoin="round" stroke-linecap="round"{extra}/>')


def rrect(x, y, w, h, r, fill, sw=3):
    out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" ry="{r}" '
               f'fill="{fill}" stroke="{OUT}" stroke-width="{sw}"/>')


def _seed(n):
    return (math.sin(n * 12.9898) * 43758.5453) % 1.0


def blob(cx, cy, rx, ry, fill, jitter=0.16, n=9, seed=1, sw=3):
    """A closed, wobbly, smooth loop -- canopies, bushes, clouds, hills."""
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
    path(d + 'Z', fill, sw=sw)


def cloud(cx, cy, s, seed=3):
    """Three lobes in one silhouette, with a shadow along the underside."""
    lobes = [(-1.0, 0.15, 0.62), (-0.1, -0.35, 0.85), (0.85, 0.1, 0.66), (0.1, 0.3, 0.7)]
    body = []
    for dx, dy, r in lobes:
        body.append((cx + dx * 46 * s, cy + dy * 30 * s, r * 34 * s, r * 24 * s))
    d = ''
    for i, (x, y, rx, ry) in enumerate(body):
        if i == 0:
            d += f'M{x - rx:.1f} {y:.1f}'
        d += f'A{rx:.1f} {ry:.1f} 0 0 1 {x + rx:.1f} {y:.1f}'
    d += f'L{body[-1][0] + body[-1][2]:.1f} {cy + 26 * s:.1f}'
    d += f'L{body[0][0] - body[0][2]:.1f} {cy + 26 * s:.1f}Z'
    path(d, CLOUD, sw=3)
    # the shaded belly: a second, flatter shape sitting inside the outline
    path(f'M{body[0][0] - body[0][2] + 6:.1f} {cy + 20 * s:.1f}'
         f'Q{cx:.1f} {cy + 34 * s:.1f} {body[-1][0] + body[-1][2] - 6:.1f} {cy + 20 * s:.1f}'
         f'L{body[-1][0] + body[-1][2] - 6:.1f} {cy + 24 * s:.1f}'
         f'Q{cx:.1f} {cy + 30 * s:.1f} {body[0][0] - body[0][2] + 6:.1f} {cy + 24 * s:.1f}Z',
         CLOUD_SH, stroke='none', sw=0)


def tree(x, base, s=1.0, seed=2):
    path(f'M{x - 7 * s:.1f} {base:.1f}'
         f'Q{x - 5 * s:.1f} {base - 26 * s:.1f} {x - 2 * s:.1f} {base - 40 * s:.1f}'
         f'L{x + 2 * s:.1f} {base - 40 * s:.1f}'
         f'Q{x + 4 * s:.1f} {base - 24 * s:.1f} {x + 8 * s:.1f} {base:.1f}Z', TRUNK, sw=2.5)
    path(f'M{x - 2 * s:.1f} {base - 30 * s:.1f}L{x + 2 * s:.1f} {base - 30 * s:.1f}', 'none', sw=0)
    blob(x, base - 54 * s, 38 * s, 30 * s, LEAF, 0.14, 10, seed)
    path(f'M{x - 26 * s:.1f} {base - 44 * s:.1f}'
         f'Q{x - 6 * s:.1f} {base - 30 * s:.1f} {x + 26 * s:.1f} {base - 46 * s:.1f}'
         f'Q{x + 4 * s:.1f} {base - 38 * s:.1f} {x - 26 * s:.1f} {base - 44 * s:.1f}Z',
         LEAF_SH, stroke='none', sw=0)


def pine(x, base, s=1.0):
    d = (f'M{x:.1f} {base - 96 * s:.1f}'
         f'L{x + 26 * s:.1f} {base - 44 * s:.1f}L{x + 10 * s:.1f} {base - 46 * s:.1f}'
         f'L{x + 30 * s:.1f} {base - 10 * s:.1f}L{x - 30 * s:.1f} {base - 10 * s:.1f}'
         f'L{x - 10 * s:.1f} {base - 46 * s:.1f}L{x - 26 * s:.1f} {base - 44 * s:.1f}Z')
    path(d, LEAF, sw=2.5)
    path(f'M{x:.1f} {base - 78 * s:.1f}L{x - 14 * s:.1f} {base - 40 * s:.1f}'
         f'L{x - 4 * s:.1f} {base - 40 * s:.1f}Z', LEAF_SH, stroke='none', sw=0)


# ------------------------------------------------------------------ the sky
out.append(f'<rect width="{W}" height="{H}" fill="{SKY}"/>')
# sun: a flat disc with a paler core and a ring of light
blob(366, 62, 34, 34, SUN, jitter=0.02, n=12, seed=7)
blob(366, 62, 21, 21, SUN_IN, jitter=0.02, n=12, seed=8)
for i in range(8):
    a = i * math.pi / 4 + 0.2
    x0, y0 = 366 + math.cos(a) * 44, 62 + math.sin(a) * 44
    x1, y1 = 366 + math.cos(a) * 54, 62 + math.sin(a) * 54
    path(f'M{x0:.1f} {y0:.1f}L{x1:.1f} {y1:.1f}', 'none', stroke=SUN, sw=3.5)

cloud(96, 58, 1.0, 1)
cloud(212, 34, 0.72, 2)
cloud(300, 96, 0.55, 3)

# --------------------------------------------------------------- the distance
blob(60, 214, 150, 96, FAR, 0.05, 12, 4)
blob(250, 222, 190, 92, FAR, 0.04, 12, 5)
blob(430, 216, 150, 90, FAR, 0.05, 12, 6)
# the fields, as flat bands laid over the far hill
path('M-10 196Q80 176 190 194T500 190L500 250L-10 250Z', '#b9c58c', sw=2.2)
path('M-10 212Q120 196 260 210T500 204', 'none', stroke=FAR_SH, sw=2.2)

# the middle ground, one shade darker
blob(40, 248, 170, 78, MID, 0.04, 12, 11)
blob(220, 252, 190, 70, MID, 0.035, 12, 12)
blob(420, 246, 170, 78, MID, 0.04, 12, 13)
path('M-10 236Q90 220 200 234T500 228L500 300L-10 300Z', GRASS, sw=2.4)
path('M-10 250Q110 236 230 248T500 244', 'none', stroke=GRASS_SH, sw=2.4)

# the farm: a cottage and a barn, both resting on the same line
rrect(150, 196, 74, 44, 4, WALL)
path('M144 198L187 174L230 198Z', ROOF)
path('M144 198L187 178L230 198', 'none', stroke=ROOF_SH, sw=2)
rrect(160, 216, 16, 24, 2, WOOD)
rrect(196, 210, 16, 14, 2, GOLD, 2.5)
for i in range(2):
    path(f'M{196} {217 + i * 6}L{212} {217 + i * 6}', 'none', sw=2)
rrect(206, 168, 10, 18, 2, WOOD_SH)
for i, (dx, dy, r) in enumerate(((2, -12, 9), (10, -22, 7), (4, -31, 5))):
    blob(212 + dx, 172 + dy, r, r * 0.8, '#efe6d6', 0.12, 8, 20 + i, 2)

rrect(250, 186, 86, 54, 4, BARN)
path('M242 190L293 158L344 190Z', ROOF)
rrect(276, 208, 34, 32, 3, '#7a3128', 2.5)
path('M276 208L310 240M310 208L276 240', 'none', stroke='#5c2018', sw=2.2)

# the windmill, further along
rrect(392, 150, 30, 90, 3, '#efe2c8')
path('M382 152L407 132L432 152Z', WOOD)
for i in range(4):
    a = math.pi / 4 + i * math.pi / 2
    x1, y1 = 407 + math.cos(a) * 54, 134 + math.sin(a) * 54
    path(f'M407 134L{x1:.1f} {y1:.1f}', 'none', stroke=WOOD_SH, sw=4)
    path(f'M{x1:.1f} {y1:.1f}L{x1 + 12:.1f} {y1 + 6:.1f}', 'none', stroke=WOOD, sw=6)

# ------------------------------------------------------------------- the road
path('M-10 244Q120 232 250 242T500 238L500 272L-10 272Z', ROAD, sw=2.4)
path('M-10 250Q130 242 260 250T500 246', 'none', stroke=ROAD_HI, sw=3.4)
path('M-10 264Q140 258 270 264T500 260', 'none', stroke=ROAD_SH, sw=2.6)
for x, y, r in ((56, 258, 3.2), (150, 262, 2.6), (232, 256, 3), (318, 264, 2.6), (410, 257, 3)):
    blob(x, y, r * 1.8, r, '#bda07a', 0.12, 7, x, 2)

# ------------------------------------------------------------------ roadside
tree(44, 240, 0.92, 3)
tree(462, 238, 0.88, 9)
pine(122, 240, 0.78)
pine(352, 242, 0.7)
for bx, by, s in ((176, 238, 0.5), (332, 240, 0.44)):
    blob(bx, by, 30 * s, 20 * s, LEAF, 0.15, 9, int(bx))
    blob(bx + 6, by + 6, 22 * s, 12 * s, LEAF_SH, 0.1, 8, int(bx) + 1, 0)

# the verge the road runs past, and the fence standing on it
path('M-10 270Q120 264 250 270T500 266L500 300L-10 300Z', GRASS, sw=2.6)
for x in range(0, W + 1, 58):
    path(f'M{x} 224L{x} 258', 'none', stroke=WOOD_SH, sw=5)
for y in (230, 245):
    path(f'M-10 {y}Q120 {y - 6} 250 {y}T500 {y}', 'none', stroke=WOOD, sw=4)

# ------------------------------------------------------------------- foreground
for x, s in ((26, 1.0), (92, 0.7), (154, 0.9), (266, 0.8), (326, 1.0), (416, 0.7)):
    for i, (dx, h) in enumerate(((-8, 24), (0, 32), (8, 22))):
        path(f'M{x + dx * s:.1f} 284Q{x + dx * s + 3:.1f} {284 - h * s * 0.6:.1f} '
             f'{x + dx * s + 1:.1f} {284 - h * s:.1f}', 'none', stroke=GRASS_SH, sw=2.6)
for fx, fy in ((66, 276), (196, 278), (288, 274), (366, 279), (440, 275)):
    for i in range(5):
        a = i * 2 * math.pi / 5
        blob(fx + math.cos(a) * 5, fy + math.sin(a) * 5, 3.4, 3.4, '#fff2d8', 0.1, 6, i + 1, 1.4)
    blob(fx, fy, 2.6, 2.6, GOLD_SH, 0.05, 6, 2, 1.2)

svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
       f'role="img" aria-label="A cel-shaded cartoon of a country road past a farm, a barn and a '
       f'windmill, ending at nothing in particular">{"".join(out)}</svg>\n')

root = pathlib.Path(__file__).resolve().parent.parent
(root / 'assets/svg/cartoon-test.svg').write_text(svg)
print(f'cartoon-test.svg  {W}x{H}  {len(out)} shapes  {len(svg) // 1024}kb')
