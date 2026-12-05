#!/usr/bin/env python3
"""Draws the four project thumbnails as cel-shaded cartoons, one SVG per card.

Each canvas is 96 x 64 units and is shown at about 3x, so the outline weight is
fine but still reads. They are illustration-first: a night farm, a lighthouse, a
menu kit, a notebook. Same grammar as the room -- smooth shapes, one warm
outline, shading in single hard steps. Run from the portfolio folder:

    python3 tools/build-thumbs.py
"""
import math
import pathlib

W, H = 96, 64

OUT = '#2b1a10'          # the outline, a shade deeper than the room's, so the
                         # cards hold their own against the cream page
SW = 1.15

out = []


# ------------------------------------------------------------------ primitives
def path(d, fill='none', stroke=OUT, sw=SW, opacity=None):
    o = f' opacity="{opacity}"' if opacity is not None else ''
    out.append(f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw:g}" '
               f'stroke-linecap="round" stroke-linejoin="round"{o}/>')


def flat(d, fill, opacity=None):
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


def _loop(pts):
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
    if close:
        return _loop(pts)
    d = f'M{pts[0][0]:.2f} {pts[0][1]:.2f}'
    for i in range(len(pts) - 1):
        p0 = pts[i - 1] if i > 0 else pts[0]
        p1, p2 = pts[i], pts[i + 1]
        p3 = pts[i + 2] if i + 2 < len(pts) else pts[-1]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d += f'C{c1[0]:.2f} {c1[1]:.2f} {c2[0]:.2f} {c2[1]:.2f} {p2[0]:.2f} {p2[1]:.2f}'
    return d


def blob(cx, cy, rx, ry, fill, jitter=0.14, n=9, seed=1, stroke=OUT, sw=SW):
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        k = 1 + jitter * (_seed(seed * 31 + i) - 0.5) * 2
        pts.append((cx + math.cos(a) * rx * k, cy + math.sin(a) * ry * k))
    path(_loop(pts), fill, stroke, sw)


def cluster(shapes, fill, sw=SW, ink=OUT):
    """Overlapping lobes as one silhouette, so the inside has no web of lines."""
    for cx, cy, rx, ry, seed in shapes:
        blob(cx, cy, rx + sw * 0.55, ry + sw * 0.55, ink, 0.08, 10, seed, 'none', 0)
    for cx, cy, rx, ry, seed in shapes:
        blob(cx, cy, rx, ry, fill, 0.08, 10, seed, 'none', 0)


def moon(cx, cy, r, bite_dx, bite_dy, bite_r, fill, sky, sw=SW):
    """A crescent: the disc, a bite out of it, and ink left on both edges."""
    disc(cx, cy, r + sw * 0.9, OUT, 'none', 0)
    disc(cx + bite_dx, cy + bite_dy, bite_r + sw * 0.35, OUT, 'none', 0)
    disc(cx, cy, r, fill, 'none', 0)
    disc(cx + bite_dx, cy + bite_dy, bite_r, sky, 'none', 0)


def ridge(pts, bottom, fill, sw=SW):
    path(through(pts) + f'L{pts[-1][0]:.2f} {bottom:g}L{pts[0][0]:.2f} {bottom:g}Z',
         fill, OUT, sw)


def star(x, y, r=1.6, f='#f4efd6'):
    k = 0.3
    path(f'M{x:.2f} {y - r:.2f}L{x + r * k:.2f} {y - r * k:.2f}L{x + r:.2f} {y:.2f}'
         f'L{x + r * k:.2f} {y + r * k:.2f}L{x:.2f} {y + r:.2f}'
         f'L{x - r * k:.2f} {y + r * k:.2f}L{x - r:.2f} {y:.2f}'
         f'L{x - r * k:.2f} {y - r * k:.2f}Z', f, 'none', 0)


def tufts(x0, x1, y, h, step, colour, seed=0):
    x = x0
    i = 0
    while x < x1:
        hh = h * (0.7 + _seed(seed + i * 3) * 0.8)
        path(f'M{x:.2f} {y:.2f}q{hh * 0.3:.2f} {-hh * 0.7:.2f} {hh * 0.55:.2f} {-hh:.2f}',
             'none', colour, SW * 0.85)
        x += step * (0.75 + _seed(seed + i * 7) * 0.7)
        i += 1


def emit(name):
    body = ''.join(out)
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
           f'viewBox="0 0 {W} {H}" role="presentation" preserveAspectRatio="xMidYMid slice">'
           f'{body}</svg>\n')
    p = root / 'assets/svg' / f'{name}.svg'
    p.write_text(svg)
    print(f'{name}.svg  {W}x{H}  {len(out)} shapes  {len(svg) // 1024}kb')


root = pathlib.Path(__file__).resolve().parent.parent

# ============================================================== 01 Meadowlight
# a night farm: the only thing awake is a window
SKY_N, SKY_ND, SKY_NL = '#22304c', '#161d31', '#2b3a58'
FIELD_N, FIELD_ND = "#2f4838", '#263c2e'
out.append(f'<rect width="{W}" height="{H}" fill="{SKY_ND}"/>')
flat('M0 0H96V30Q48 27 0 31Z', SKY_N)

for sx, sy, sr in ((9, 8, 1.5), (23, 5, 1.0), (37, 11, 1.3), (52, 6, 1.0),
                   (88, 15, 1.2), (66, 4, 1.0), (44, 21, 0.9)):
    star(sx, sy, sr)

# the moon, half eaten so the sky reads through it
moon(74, 14, 7.4, 4.6, -3.2, 6.0, '#f6efd2', SKY_N)

# two low clouds, darker than the sky
for cx, cy, sc, sd in ((22, 16, 1.0, 3), (56, 19, 0.72, 8)):
    cluster([(cx - 3.4 * sc, cy + 0.4 * sc, 3.6 * sc, 2.2 * sc, sd),
             (cx, cy - 1.0 * sc, 4.4 * sc, 2.8 * sc, sd + 1),
             (cx + 3.8 * sc, cy + 0.6 * sc, 3.0 * sc, 2.0 * sc, sd + 2)], SKY_NL, SW * 0.9)

# the far ridge, the valley, and the rows running away from us
ridge([(-4, 34), (16, 26), (34, 32), (54, 24), (74, 31), (100, 25)], 50, '#22303a')
ridge([(-4, 40), (18, 34), (44, 38), (68, 33), (100, 37)], 64, FIELD_N)
flat('M-4 44Q24 40 50 44T100 42V64H-4Z', FIELD_ND)
for i, (x, w) in enumerate(((-2, 30), (28, 34), (64, 32), (4, 44))):
    path(f'M{x} {41 + i * 3.4:.1f}Q{x + w / 2:.1f} {37.6 + i * 3.4:.1f} '
         f'{x + w} {41.4 + i * 3.4:.1f}', 'none', '#22362a', SW)
for i, (x, w) in enumerate(((2, 30), (30, 34), (64, 32))):
    path(f'M{x} {52 + i * 4}Q{x + w / 2:.1f} {48 + i * 4} {x + w} {52.5 + i * 4}',
         'none', '#22362a', SW)

# the farmhouse, one window lit
rr(17, 30, 24, 12, 1.2, '#c19a72')
flat('M18.4 30.6H39.6V34.4H18.4Z', '#d0a97f', 0.55)
path('M13 30.4L29 22.6L45 30.4Z', '#8e3c2b')
flat('M13.6 30Q29 24 44.4 30L44 31.6Q29 26 14 31.6Z', '#a9503a', 0.7)
rr(33, 16.6, 4.2, 6.4, 0.8, '#5d4130')
blob(35.2, 14.6, 2.4, 1.8, '#8e93a8', 0.12, 8, 5, OUT, SW * 0.8)
blob(34.2, 11.4, 1.8, 1.4, '#a3a7b8', 0.12, 8, 6, OUT, SW * 0.8)
rr(21, 33.4, 7, 6.4, 0.9, '#f3c669')
flat('M21.6 34H27.4V36.4H21.6Z', '#fae3a6')
line(24.5, 33.6, 24.5, 39.6, '#b4791f', 0.7)
line(21.2, 36.4, 27.8, 36.4, '#b4791f', 0.7)
rr(31.6, 35, 6, 7, 0.8, '#3a2b20')
disc(35.4, 38.6, 0.5, '#d9a548', 'none', 0)
rr(15.4, 40.4, 27, 2.4, 1, '#a8895f', 'none', 0)

# the fence along the lane, and fireflies over the rows
for x in range(2, 96, 13):
    rr(x, 44, 1.6, 7.4, 0.7, '#8d7f62')
    flat(f'M{x + 0.3:.1f} 45H{x + 0.9:.1f}V50.4H{x + 0.3:.1f}Z', '#a99a79')
path(through([(0, 46), (30, 47), (62, 46), (96, 47)]), 'none', '#8d7f62', 1.3)
path(through([(0, 49.6), (30, 50.6), (62, 49.6), (96, 50.6)]), 'none', '#7a6c52', 1.2)
for fx, fy in ((9, 55), (26, 50), (45, 58), (63, 52), (80, 57), (36, 60)):
    flat(f'M{fx - 2.4:.1f} {fy:.1f}a2.4 2.4 0 1 0 4.8 0a2.4 2.4 0 1 0 -4.8 0Z',
         '#f3c669', 0.16)
    disc(fx, fy, 0.75, '#f8e3a2', '#c99a2e', 0.5)

# the near ground falls into shadow
flat('M-4 58Q26 55 56 58T100 56V64H-4Z', '#1d3128')
tufts(0, 96, 62.4, 3.4, 5.2, '#2c4a38', 4)
emit('thumb-meadowlight')

# =============================================================== 02 Signal Deep
out.clear()
SKY_D, SKY_DD = '#39456a', '#2b3554'
SEA, SEA_D, SEA_L = '#27505e', '#1e4351', '#3d7b88'
out.append(f'<rect width="{W}" height="{H}" fill="{SKY_DD}"/>')
flat('M0 0H96V26Q50 23 0 27Z', SKY_D)
# the last warm light along the horizon
flat('M0 29Q26 26 52 29T100 28V34H0Z', '#b5734f', 0.85)
flat('M0 32Q26 29.4 52 32T100 31V34H0Z', '#d08f5c', 0.55)
for sx, sy, sr in ((11, 9, 1.4), (28, 5, 1.0), (46, 12, 1.2), (58, 7, 0.9), (6, 18, 1.0)):
    star(sx, sy, sr)
moon(20, 12, 6.4, 4.0, -2.8, 5.2, '#f6efd2', SKY_D)
for cx, cy, sc, sd in ((42, 16, 0.9, 3), (68, 21, 0.7, 8)):
    cluster([(cx - 3.2 * sc, cy + 0.4 * sc, 3.4 * sc, 2.0 * sc, sd),
             (cx, cy - 0.8 * sc, 4.2 * sc, 2.6 * sc, sd + 1),
             (cx + 3.6 * sc, cy + 0.6 * sc, 2.8 * sc, 1.8 * sc, sd + 2)],
            '#45527a', SW * 0.9)

# the sea: flat bands of swell, and the light coming off the tower
flat('M0 34H96V64H0Z', SEA)
flat('M0 44Q24 41 48 44T100 43V50Q70 47 44 50T0 49Z', SEA_D)
for i, (x, w, y) in enumerate(((2, 18, 37), (30, 14, 40), (6, 12, 46), (26, 16, 49),
                                (2, 20, 53), (34, 12, 55), (12, 18, 59), (44, 16, 60))):
    path(f'M{x} {y}Q{x + w / 2:.1f} {y - 1.6} {x + w} {y}', 'none', SEA_L, 1.1)
for i in range(4):
    path(f'M{58 - i * 2.4:.1f} {38 + i * 5:.1f}Q{64 - i * 2:.1f} {37 + i * 5:.1f} '
         f'{70 - i * 2.4:.1f} {38 + i * 5:.1f}', 'none', '#7a8f6a', 0.9 - i * 0.12)

# the cliff, on the right, with its own hard shadow
path('M56 64L58 46Q60 38 66 34Q74 29 84 27Q90 25.6 98 25.4V64Z', '#39404b')
flat('M58.6 48Q60.4 40 66.6 35.8Q74 31.6 84 29.6V34Q72 36 65 42Q60 46.6 59.4 50Z',
     '#4d5563')
for rx, ry, rw in ((61, 41, 9), (72, 36, 11), (84, 32, 12), (64, 50, 14), (78, 46, 12)):
    path(f'M{rx} {ry}Q{rx + rw / 2:.1f} {ry - 2.2} {rx + rw} {ry}', 'none', '#2c323c', 1.0)
flat('M56 60Q66 57 78 60T100 58V64H56Z', '#2a303a')

# the lighthouse: bands, gallery, lantern, and the beam
TOWER = 'M65 36L67.4 20H76.4L78.8 36Z'


def tower_x(y):
    """The two walls of the tower at a height, so bands can be painted inside it."""
    t = (y - 20) / 16.0
    return 67.4 - 2.4 * t, 76.4 + 2.4 * t


path(TOWER, '#efe6d2')
flat('M65.1 35.2L67.5 20.6H69.4L67.4 35.2Z', '#fdf6e4')
for y0, y1 in ((22.6, 25.8), (28.2, 31.4), (33.6, 36)):
    l0, r0 = tower_x(y0)
    l1, r1 = tower_x(y1)
    path(f'M{l0 - 0.3:.2f} {y0:.1f}H{r0 + 0.3:.2f}L{r1 + 0.5:.2f} {y1:.1f}'
         f'H{l1 - 0.5:.2f}Z', '#c05f45')
    path(f'M{l0 - 0.3:.2f} {y0:.1f}H{l0 + 1.4:.2f}L{l1 + 0.6:.2f} {y1:.1f}'
         f'H{l1 - 0.5:.2f}Z', '#d9755a', 0.8)
path(TOWER, 'none')
rr(64.4, 36, 15, 2.4, 0.9, '#5b6273')
rr(65.6, 17.6, 12.6, 2.4, 0.9, '#5b6273')
rr(68, 12.4, 8, 5.4, 0.8, '#f3c669')
flat('M68.6 13H72.4V17.4H68.6Z', '#fdf3c4')
disc(72, 15, 1.5, '#fff8d8', 'none', 0)
path('M66.6 12.6L72 8.6L77.4 12.6Z', '#8e3c2b')
line(72, 8.6, 72, 6.6, '#5b6273', 0.9)
disc(72, 6.2, 0.7, '#d9a548', 'none', 0)
# the beam: two wedges, tapering away from the lantern
path('M67.4 15.6L34 8.4Q34 15.4 68.2 17.6Z', '#f3c669', 'none', 0, 0.34)
path('M77.6 15.4L96 9.6V17.4L77.8 17.4Z', '#f3c669', 'none', 0, 0.3)
path('M67.6 15.8L40 10Q40 14.6 67.8 17.2Z', '#fae3a6', 'none', 0, 0.3)
# a mast on the headland, and one gull
line(88, 13, 88, 25.4, '#6b7285', 1.1)
line(85.4, 17, 90.6, 17, '#6b7285', 0.9)
line(86.4, 21, 89.6, 21, '#6b7285', 0.9)
disc(88, 12.4, 0.7, '#c8603f', 'none', 0)
path('M31 26.6q1.4 -1.8 2.8 0q1.4 -1.8 2.8 0', 'none', '#aab6cc', 0.85)
emit('thumb-signal')

# ================================================================ 03 Lantern UI
out.clear()
BG, BG_L = '#1a1d24', '#232833'
out.append(f'<rect width="{W}" height="{H}" fill="{BG}"/>')
for i in range(1, 12):
    line(i * 8, 0, i * 8, 64, BG_L, 0.5)
    line(0, i * 8, 96, i * 8, BG_L, 0.5)
# the panel: a shadow, an iron edge, a cream face
rr(11, 8, 74, 48, 4, '#0e1116', 'none', 0)
rr(9, 6, 78, 48, 4.4, '#6b4226')
rr(11, 8, 74, 44, 3.2, '#fbf0d8')
flat('M11.6 8.6H84.4V13H11.6Z', '#fffdf4')
for cx, cy in ((11.6, 8.6), (82.4, 8.6), (11.6, 49.4), (82.4, 49.4)):
    disc(cx, cy, 1.1, '#d9a548', '#8a5a3b', 0.6)
# the title: a lantern mark and two rules of type
rr(16, 12, 9, 11, 2, '#f3c669')
flat('M17.4 13.4H23.6V20.6H17.4Z', '#fdf3c4')
disc(20.5, 17, 1.9, '#c05f45', 'none', 0)
rr(16, 10.6, 9, 1.6, 0.7, '#8a5a3b')
rr(16, 23, 9, 1.6, 0.7, '#8a5a3b')
rr(29, 13, 30, 2.6, 1.2, '#3b2416', 'none', 0)
rr(29, 18, 20, 2, 1, '#8a5a3b', 'none', 0)
rr(29, 22.4, 24, 1.8, 0.9, '#c9b083', 'none', 0)
line(16, 27, 80, 27, '#e0d5bd', 1)
rr(72, 12.4, 7, 6.4, 1.6, '#ecdfc6', OUT, 0.7)
line(73.6, 14, 77.4, 17.4, '#7a5b40', 1.1)
line(77.4, 14, 73.6, 17.4, '#7a5b40', 1.1)
# three rows, the middle one holding focus
for i, y in enumerate((30, 38, 46)):
    hot = i == 1
    rr(16, y, 64, 6.6, 2, '#f3c669' if hot else '#ecdfc6')
    if hot:
        flat('M17 31H79V32.6H17Z', '#fae3a6')
        rr(15, y - 0.9, 1.9, 8.4, 0.9, '#c05f45', 'none', 0)
        rr(79.2, y - 0.9, 1.9, 8.4, 0.9, '#c05f45', 'none', 0)
    else:
        flat('M17 31H79V32H17Z', '#f6eeda', 0.6)
    rr(19.4, y + 2.2, 16 - i * 3, 2.2, 1, '#3b2416' if hot else '#7a5b40', 'none', 0)
    rr(40, y + 2.4, 12, 1.8, 0.9, '#8a5a3b' if hot else '#d3c6ac', 'none', 0)
    disc(75.4, y + 3.3, 1.1, '#c05f45' if hot else '#d3c6ac', 'none', 0)
# a pointer resting on the focused row, and a little progress at the foot
path('M63 42.4L63 50.4L65.2 48.6L67 51.6L68.6 50.8L66.8 47.8L69.4 47.8Z',
     '#fbf0d8', '#3b2416', 1)
rr(16, 54.4, 40, 2.4, 1.2, '#2e3441', 'none', 0)
rr(16, 54.4, 26, 2.4, 1.2, '#f3c669', 'none', 0)
for k in range(3):
    disc(66 + k * 4.4, 55.6, 1.1, '#4a5364', 'none', 0)
emit('thumb-lantern')

# ================================================================ 04 Field Notes
out.clear()
DESK, DESK_D, DESK_L = '#8a5a3b', '#6b4226', '#a9744f'
out.append(f'<rect width="{W}" height="{H}" fill="{DESK}"/>')
for i in range(7):
    y = 4 + i * 9
    path(f'M-2 {y}Q24 {y - 2.4:.1f} 50 {y}Q72 {y + 2} 98 {y - 1}', 'none', DESK_D, 1.1)
flat('M0 0H96V3.2H0Z', DESK_D)
flat('M0 60H96V64H0Z', '#7a4a2e')
# the notebook, on its own shadow
flat('M13 7.6L86 6.4L88 60L14 61Z', OUT, 0.14)
rr(9.4, 5, 78, 55, 3, '#d8cdb4')
rr(10.6, 6, 74.5, 53, 2.6, '#fbf0d8')
flat('M12.4 8H83.4V12H12.4Z', '#fffdf4')
line(47.6, 7, 47.6, 58, '#d8cdb4', 1.6)
flat('M47.2 8H48.6V58H47.2Z', '#efe4cb')
# the left page: a grid, a sprite drawn on it, and a palette row
rr(14, 13, 29, 24, 1.6, '#efe6d2')
for i in range(1, 7):
    line(14 + i * 4.2, 13, 14 + i * 4.2, 37, '#dfd3bb', 0.6)
for i in range(1, 6):
    line(14, 13 + i * 4, 43, 13 + i * 4, '#dfd3bb', 0.6)
blob(28, 25, 6, 5.6, '#5f8a4a', 0.05, 10, 3, OUT, 1)
path('M24.2 21.4L25 17.6L27.6 20.6Z', '#5f8a4a', OUT, 0.9)
path('M32 21.4L31.4 17.6L29 20.6Z', '#5f8a4a', OUT, 0.9)
path('M24.6 24.4q1.2 1.4 2.4 0', 'none', OUT, 0.9)
path('M29.6 24.4q1.2 1.4 2.4 0', 'none', OUT, 0.9)
flat('M26.4 28Q28 29.2 29.6 28Q28 29.8 26.4 28Z', '#3b2416')
flat('M25 20.6Q28 18.4 31 20.6Q28 22 25 20.6Z', '#7fa85e', 0.8)
for i, f in enumerate(('#2b1a10', '#4a3a2c', '#a9503a', '#d9a548', '#7f9455',
                       '#4e8b5f', '#8aa8c0', '#fbf0d8')):
    rr(14 + i * 3.7, 43, 3.0, 4.4, 0.8, f, OUT, 0.5)
line(14, 49.4, 41, 49.4, '#c9b083', 0.9)
# the right page: a heading, bullets, and a tiny island
rr(51, 12.6, 18, 2.6, 1.2, '#3b2416', 'none', 0)
for i, y in enumerate((18.4, 22.4, 26.4, 30.4)):
    disc(52.4, y + 0.6, 0.9, '#a9503a', 'none', 0)
    rr(55, y, 14 + (i * 4) % 12, 1.8, 0.9, '#a58f74', 'none', 0)
line(51, 34.4, 82, 34.4, '#e0d5bd', 1)
rr(51, 37.6, 31, 17, 2, '#dfe7ea')
flat('M51.6 44.4Q60 42.6 70 44.6T82.4 44V54.6H51.6Z', '#b9c9b4')
blob(62, 47.6, 5.4, 3.4, '#c9a55c', 0.1, 9, 6, OUT, 0.9)
blob(60.4, 44.4, 2.6, 2.2, '#6f7a45', 0.12, 8, 7, OUT, 0.8)
flat('M68 50Q72 49 75.6 50.4Q72 51.4 68 50Z', '#b9c9b4')
path('M74 40.4q1.2 -1.4 2.4 0q1.2 -1.4 2.4 0', 'none', '#8aa8c0', 0.8)
# the spiral binding down the spine, and a pencil in the gutter
for y in (8, 13.4, 18.8, 24.2, 29.6, 35, 40.4, 45.8, 51.2):
    rr(8.6, y, 2.6, 3.4, 1.2, '#b9bdc4')
    flat(f'M8.9 {y + 0.5:.1f}H10.6V{y + 1.4:.1f}H8.9Z', '#e6e9ee')
rr(52, 57.4, 32, 3.4, 1.6, '#d9a548')
path('M84 57.4L88.4 59.1L84 60.8Z', '#e8a08a')
flat('M85.4 58.4L87.4 59.1L85.4 59.8Z', '#3b2416')
rr(52, 57.4, 5, 3.4, 1.4, '#b9bdc4')
# a curl of shavings, and a corner of the desk mat
path('M20 62.4q3 -2 5.4 0.4', 'none', '#c9a55c', 1.2)
path('M74 4.4q2.4 -1.6 4.4 0.6', 'none', '#efe6d2', 1.0)
emit('thumb-notes')
