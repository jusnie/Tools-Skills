#!/usr/bin/env python3
"""Draws the three layers of the walk that happens inside the monitor.

They are separate files because they move at different speeds once the hero has
zoomed in: the sky is painted on the screen, the hills drift slowly behind, and
the ground carries the road (and the mailbox, which is drawn in build-room.py so
it can be clicked).

Everything is authored at two pixels per screen unit -- the monitor's picture is
72 x 42 units, so the field is 576 x 84 pixels and stays sharp when the zoom
lands. Draw calls are in units; one unit is one 2x2 block. Run from the
portfolio folder:

    python3 tools/build-scene.py
"""
import math
import pathlib

PAPER_HI = '#fbf7ec'
GOLD = '#c99a2e'
SUN = '#e2b54a'; SUN_C = '#f2c96a'; SUN_HI = '#f7dfa4'
SKY_1 = '#f9f2e2'; SKY_2 = '#f6ecda'; SKY_3 = '#f1e4ca'; SKY_4 = '#ecd9bb'
CLOUD = '#f7f0e0'; CLOUD_HI = '#fffdf6'; CLOUD_SH = '#e2d0ae'
HILL_FAR = '#8aa37c'; HILL_FAR_D = '#7b9571'; HILL_FAR_L = '#9db48a'
CROP_A = '#b9bc80'; CROP_B = '#cabd84'; CROP_C = '#9fae72'
HILL_MID = '#5c7f62'; HILL_MID_D = '#4d7054'; HILL_MID_L = '#6f9173'; HILL_MID_HI = '#84a487'
MOSS = '#356049'; MOSS_L = '#43704f'; MOSS_M = '#2d5340'; MOSS_D = '#24422f'; MOSS_INK = '#1b3325'
BARK = '#4a3a2c'; BARK_L = '#5f4934'; BARK_D = '#33261b'
LEAF = '#2c4a38'; LEAF_L = '#436c50'; LEAF_HI = '#5b8862'; LEAF_D = '#20372a'
PATH = '#c9b083'; PATH_D = '#a8925f'; PATH_L = '#dcc59a'; PATH_DD = '#93805a'
FENCE = '#3c4450'; FENCE_L = '#586170'; FENCE_D = '#2b323c'
FLOWER_W = '#fbf7ec'; FLOWER_G = '#e8c069'; FLOWER_T = '#c8603f'
FLOWER_B = '#8aa8c0'; FLOWER_P = '#d99aa0'
TERRA = '#a9503a'; TERRA_L = '#c8603f'; ROOF_D = '#8a3f2e'
WALL = '#d0a271'; WALL_L = '#e6bc8b'; WOODD = '#8a5a3b'

PX = 2          # pixels per screen unit
H = 42 * PX     # every layer is the height of the screen


class Layer:
    """A pixel canvas addressed in screen units, emitted as one SVG."""

    def __init__(self, w):
        self.w_units = w
        self.w = w * PX
        self.runs = []          # [(fill, path)]

    # ---- pixel coordinates
    def p(self, x, y, w, h, f):
        if w <= 0 or h <= 0:
            return
        self.runs.append((f, f'M{x} {y}h{w}v{h}h-{w}z'))

    # ---- unit coordinates
    def r(self, x, y, w, h, f):
        self.p(int(round(x * PX)), int(round(y * PX)), int(round(w * PX)), int(round(h * PX)), f)

    def dot(self, x, y, f, s=1):
        self.r(x, y, s, s, f)

    def disc(self, cx, cy, rad, f):
        R = int(round(rad * PX))
        C = int(round(cx * PX)); D = int(round(cy * PX))
        for dy in range(-R, R + 1):
            half = int((R * R - dy * dy) ** 0.5)
            self.p(C - half, D + dy, half * 2 + 1, 1, f)

    def svg(self):
        out = []
        fill = None
        buf = []
        for f, d in self.runs:
            if f != fill:
                if buf:
                    out.append(f'<path d="{"".join(buf)}" fill="{fill}"/>')
                fill, buf = f, [d]
            else:
                buf.append(d)
        if buf:
            out.append(f'<path d="{"".join(buf)}" fill="{fill}"/>')
        return ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" '
                'shape-rendering="crispEdges" role="presentation">%s</svg>\n'
                % (self.w, H, self.w, H, ''.join(out)))


# ------------------------------------------------------------------- skylines
def mound_top(mounds, x):
    """The crest of a run of mounds at column x (units); 0 where there is none."""
    best = 0
    for cx, base, rx, ry in mounds:
        dx = x - cx
        if abs(dx) < rx:
            k = 1 - (dx * dx) / float(rx * rx)
            best = max(best, base - ry * (k ** 0.5))
    return best


def mound(layer, cx, base, rx, ry, fill, rim=None):
    """One rounded hill, drawn as a column of runs with a lit crest."""
    for x in range(int(cx - rx), int(cx + rx) + 1):
        dx = x - cx
        if abs(dx) >= rx:
            continue
        k = 1 - (dx * dx) / float(rx * rx)
        top = int(round(base - ry * (k ** 0.5)))
        layer.r(x, top, 1, base - top + 2, fill)
        if rim:
            layer.p(x * PX, top * PX, PX, PX, rim)


def crops(layer, x0, w, y0, h, colour, step=2):
    """A worked strip: alternating rows of crop, only where the ground is."""
    for y in range(y0, y0 + h):
        for x in range(x0, x0 + w):
            if (x + y) % step == 0:
                layer.r(x, y, 1, 1, colour)


# ----------------------------------------------------------------------- props
_seed = 20251115


def rnd():
    """A tiny deterministic generator, so the grass is scattered the same way
    every build and the SVG stays diffable."""
    global _seed
    _seed = (_seed * 1103515245 + 12345) & 0x7FFFFFFF
    return _seed / float(0x7FFFFFFF)


def cloud(x, y, w, h):
    """A cloud built from discs, then lit from the top and shaded underneath."""
    cells = set()
    lobes = ((0.22, 0.62, 0.62), (0.45, 0.42, 0.85), (0.68, 0.55, 0.7), (0.86, 0.7, 0.45))
    for fx, fy, fr in lobes:
        cx, cy, rad = x + w * fx, y + h * fy, h * fr
        for dy in range(-int(round(rad)) - 1, int(round(rad)) + 2):
            for dx in range(-int(round(rad)) - 1, int(round(rad)) + 2):
                if dx * dx + dy * dy <= rad * rad:
                    cells.add((int(round(cx + dx)), int(round(cy + dy))))
    if not cells:
        return
    ys = [c[1] for c in cells]
    lo, hi = min(ys), max(ys)
    rows = {}
    for (cx, cy) in cells:
        rows.setdefault(cy, []).append(cx)
    for cy in sorted(rows):
        xs = sorted(rows[cy])
        k = (cy - lo) / max(1, hi - lo)
        f = CLOUD_HI if k < 0.34 else (CLOUD if k < 0.85 else CLOUD_SH)
        start = prev = xs[0]
        for cx in xs[1:] + [None]:
            if cx is not None and cx == prev + 1:
                prev = cx
                continue
            sky.r(start, cy, prev - start + 1, 1, f)
            if cx is not None:
                start = prev = cx


def pine(layer, x, base, h=9):
    """A conifer: three tiers of needles over a trunk, read at a glance."""
    layer.r(x, base - 3, 1, 3, BARK_D)
    tiers = ((6, 3), (4, 3), (2, 3))
    top = base - 3
    for half, tall in tiers:
        layer.r(x - half // 1, top - tall, half * 2 + 1, tall, LEAF)
        layer.r(x - half, top - tall, half + 1, 1, LEAF_L)
        top -= tall - 1
    layer.r(x, top, 1, 1, LEAF_D)


def tree(layer, x, base, w=13, h=11, shadow=True):
    """A broadleaf: an ellipse of leaves, lit top left, dark underneath."""
    layer.r(x - 1, base - 4, 2, 4, BARK)
    layer.r(x - 1, base - 4, 1, 4, BARK_L)
    layer.dot(x, base - 2, BARK_D)
    mid = (h - 1) / 2.0
    for i in range(h):
        dy = (i - mid) / max(0.5, mid)
        tw = int(round(w * max(0.0, 1 - dy * dy) ** 0.5))
        if tw < 2:
            continue
        y = base - 4 - h + i
        layer.r(x - tw // 2, y, tw, 1, LEAF)
        if dy > 0.3:
            layer.r(x - tw // 2, y, max(1, int(tw * 0.45)), 1, LEAF_D)
        if dy < -0.35:
            layer.r(x - tw // 2 + 1, y, max(1, tw - 4), 1, LEAF_L)
    layer.r(x - w // 4, base - 4 - h + 3, 2, 1, LEAF_HI)
    if shadow:
        layer.r(x - w // 2 + 2, base - 1, w - 4, 1, MOSS_INK)


def bush(layer, x, y, w=7):
    layer.r(x, y, w, 2, LEAF)
    layer.r(x + 1, y - 1, w - 2, 1, LEAF)
    layer.r(x + 1, y - 2, w - 4, 1, LEAF_L)
    layer.r(x, y + 2, w, 1, MOSS_INK)
    layer.dot(x + 2, y - 1, FLOWER_W)
    layer.dot(x + w - 2, y, FLOWER_P)


def hay(layer, x, y):
    layer.r(x, y, 9, 6, '#c9a55c')
    layer.r(x, y, 9, 1, '#dcbc72')
    layer.r(x, y + 5, 9, 1, '#a8863f')
    layer.r(x + 2, y + 1, 1, 5, '#dcbc72')
    layer.r(x + 6, y + 1, 1, 5, '#a8863f')
    layer.r(x, y + 6, 9, 1, MOSS_INK)


def tuft(layer, x, y, tall=3, f=MOSS_D, g=MOSS_M):
    layer.r(x, y, 1, tall, f)
    layer.r(x + 2, y + 1, 1, tall - 1, g)
    layer.r(x + 4, y, 1, tall, f)


def flower(layer, x, y, petal):
    layer.r(x, y + 1, 1, 2, MOSS_D)
    layer.r(x, y, 2, 1, petal)
    layer.dot(x, y + 1, FLOWER_G if petal != FLOWER_G else FLOWER_W)


def butterfly(layer, x, y, f=FLOWER_G):
    layer.dot(x, y, f)
    layer.dot(x + 1, y - 1, f)
    layer.dot(x + 2, y, f)
    layer.dot(x + 1, y + 1, f)


# ------------------------------------------------------------------------- sky
sky = Layer(72)
sky.r(0, 0, 72, 42, SKY_4)
sky.r(0, 0, 72, 10, SKY_1)
sky.r(0, 10, 72, 6, SKY_2)
sky.r(0, 16, 72, 6, SKY_3)

# the sun: a core, a cooler rim, and a ring of light thrown off it
sky.disc(57, 10, 4.6, SUN)
sky.disc(57, 10, 3.4, SUN_C)
sky.disc(56.2, 9.2, 1.8, SUN_HI)
for dx, dy, w, h in ((0, -7, 1, 2), (0, 7, 1, 2), (-8, 0, 2, 1), (7, 0, 2, 1),
                     (-6, -6, 1, 1), (5, -6, 1, 1), (-6, 6, 1, 1), (5, 6, 1, 1)):
    sky.r(57 + dx, 10 + dy, w, h, SUN_HI)
for dx, dy in ((-3, -9), (3, -9), (-10, -3), (9, -3), (-4, 8), (4, 8)):
    sky.dot(57 + dx, 10 + dy, SUN_HI)

cloud(2, 7, 16, 5)
cloud(22, 4, 13, 5)
cloud(8, 13, 10, 3)
cloud(30, 10, 9, 3)
cloud(41, 6, 10, 4)
cloud(61, 5, 13, 5)
cloud(50, 15, 9, 3)
cloud(13, 18, 7, 2)

# two birds, and nothing else up here
for bx, by in ((36, 9), (40, 6)):
    sky.dot(bx, by, '#a2947c')
    sky.dot(bx + 1, by - 1, '#a2947c')
    sky.dot(bx + 2, by, '#a2947c')

# ----------------------------------------------------------------------- hills
hills = Layer(176)
# the far ridge: soft, pale, and mostly hidden behind the next one
for cx, base, rx, ry in ((4, 24, 26, 10), (44, 24, 30, 12), (86, 24, 26, 9),
                         (126, 24, 32, 13), (166, 24, 26, 11), (196, 24, 22, 10)):
    mound(hills, cx, base, rx, ry, HILL_FAR, HILL_FAR_L)
for cx, base, rx, ry in ((24, 24, 14, 5), (104, 24, 16, 6), (150, 24, 12, 5)):
    mound(hills, cx, base, rx, ry, HILL_FAR_D, HILL_FAR_L)

# worked fields on the far slope, kept inside the hill
crops(hills, 16, 20, 19, 5, CROP_A, 2)
crops(hills, 54, 24, 18, 5, CROP_B, 2)
crops(hills, 120, 22, 18, 6, CROP_C, 3)

# the middle ridge, darker, with hedgerows on its shoulder
for cx, base, rx, ry in ((-6, 28, 26, 10), (30, 28, 30, 11), (70, 28, 26, 9),
                         (108, 28, 32, 12), (146, 28, 26, 10), (180, 28, 24, 11)):
    mound(hills, cx, base, rx, ry, HILL_MID, HILL_MID_L)
for x in range(4, 176, 11):
    top = int(round(mound_top([(-6, 28, 26, 9), (30, 28, 30, 10), (70, 28, 26, 8),
                               (108, 28, 32, 11), (146, 28, 26, 9), (180, 28, 24, 10)], x)))
    if 15 < top < 26:
        hills.r(x, top - 1, 5, 2, HILL_MID_D)
        hills.r(x + 1, top - 2, 3, 1, HILL_MID)

# conifers along the ridge line
for tx, ty, h in ((12, 19, 9), (36, 18, 11), (60, 20, 8), (88, 18, 10), (112, 20, 8),
                  (140, 18, 11), (164, 20, 9)):
    pine(hills, tx, ty, h)

# a farmhouse with smoke, a barn beside it, a fence round the yard, and a windmill
BASE = 21                       # the ground line the buildings stand on
hx = 66
# the yard, with a hedge instead of a second fence across the view
hills.r(hx - 4, BASE, 40, 1, CROP_C)
for x in range(hx - 4, hx + 36, 5):
    hills.r(x, BASE - 3, 4, 2, '#3f6146')
    hills.r(x + 1, BASE - 4, 2, 1, '#4d7a58')
# the house
hills.r(hx, BASE - 8, 16, 8, WALL)
hills.r(hx, BASE - 8, 16, 1, WALL_L)
hills.r(hx, BASE - 8, 2, 8, '#e6bc8b')
hills.r(hx, BASE - 1, 16, 1, '#cfa67c')
hills.r(hx - 2, BASE - 12, 20, 4, ROOF_D)
hills.r(hx - 2, BASE - 12, 20, 1, TERRA_L)
hills.r(hx + 11, BASE - 17, 3, 6, WOODD)
hills.r(hx + 11, BASE - 17, 3, 1, '#a9744f')
hills.r(hx + 2, BASE - 5, 3, 5, '#3b2416')
hills.r(hx + 7, BASE - 6, 3, 3, GOLD)
hills.r(hx + 7, BASE - 6, 3, 1, FLOWER_G)
hills.r(hx + 12, BASE - 6, 3, 3, GOLD)
hills.r(hx + 12, BASE - 6, 3, 1, FLOWER_G)
hills.r(hx + 7, BASE - 3, 1, 2, '#3b2416')
hills.r(hx + 12, BASE - 3, 1, 2, '#3b2416')
hills.r(hx + 8, BASE - 1, 6, 1, '#8a6b45')
# the barn: taller, with a big door and a cross-braced gable
bx = hx + 21
hills.r(bx, BASE - 11, 14, 11, '#b5563c')
hills.r(bx, BASE - 11, 14, 1, '#c9684a')
hills.r(bx, BASE - 11, 2, 11, '#c9684a')
hills.r(bx - 1, BASE - 15, 16, 4, ROOF_D)
hills.r(bx - 1, BASE - 15, 16, 1, TERRA_L)
hills.r(bx + 4, BASE - 6, 7, 6, '#7a3128')
hills.r(bx + 7, BASE - 6, 1, 6, '#5c2018')
hills.r(bx + 4, BASE - 3, 7, 1, '#5c2018')
hills.r(bx + 2, BASE - 12, 3, 1, '#c9684a')
# smoke, drifting off the chimney
for sx, sy, sw in ((12, -20, 3), (14, -22, 2), (11, -24, 2), (15, -25, 1)):
    hills.r(hx + sx, BASE + sy, sw, 2, '#e0d5c0')

# the windmill, forty units further along the road
wx, wy = 124, 21
hills.r(wx - 3, wy - 12, 7, 12, '#d8c7a6')
hills.r(wx - 3, wy - 12, 2, 12, '#eee0c4')
hills.r(wx + 2, wy - 12, 2, 12, '#bfae8d')
hills.r(wx - 5, wy - 14, 11, 2, WOODD)
hills.r(wx - 5, wy - 14, 11, 1, '#a9744f')
hills.r(wx - 1, wy - 9, 3, 2, '#5b4a35')
hills.r(wx - 1, wy - 5, 3, 2, '#5b4a35')
for i in range(1, 7):
    for sx, sy in ((i, -i), (i, i), (-i, -i), (-i, i)):
        hills.r(wx + sx, wy - 14 + sy, 1, 1, '#6b5236')
    if i % 2 == 0:
        hills.r(wx + i, wy - 14 - i, 2, 1, '#8a7350')
        hills.r(wx - i, wy - 14 - i, 2, 1, '#8a7350')
hills.disc(wx, wy - 14, 1, '#5b4a35')

# the shoulder the field slides over
hills.r(0, 24, 176, 18, HILL_MID_D)

# ----------------------------------------------------------------------- field
field = Layer(288)
field.r(0, 21, 288, 21, MOSS)
field.r(0, 21, 288, 2, MOSS_L)
field.r(0, 24, 288, 3, MOSS)

# grass on the far bank, in front of the fence
for x in range(2, 288, 4):
    field.r(x, 21 + (x % 3), 1, 2, MOSS_D)
    field.r(x + 2, 21 + (x % 2), 1, 1, MOSS_L)

# ---- the fence: posts with caps and shadows, two rails between them
for x in range(0, 288, 16):
    field.r(x, 20, 2, 8, BARK)
    field.r(x, 20, 1, 8, BARK_L)
    field.r(x - 0.5, 19, 3, 1, '#6b5236')
    field.r(x - 1, 27, 4, 1, MOSS_INK)
    span = min(14, 288 - x - 2)
    field.r(x + 2, 21, span, 1, '#8a5a3b')
    field.r(x + 2, 21, span, 1, '#a9744f')
    field.r(x + 2, 25, span, 1, '#6b5236')
    field.r(x + 2, 25, span, 1, '#8a5a3b')

# ---- the road
field.r(0, 28, 288, 6, PATH)
field.r(0, 28, 288, 1, PATH)
field.r(0, 33, 288, 1, PATH_D)
field.r(0, 34, 288, 1, PATH)
# two dark wheel tracks with a strip of grass still growing between them
field.r(0, 30, 288, 1, PATH_D)
field.r(0, 32, 288, 1, PATH_D)
field.r(0, 31, 288, 1, PATH)
for x in range(0, 288, 12):
    field.r(x, 31, 5, 1, PATH_L)
for x in range(0, 288, 16):
    field.r(x, 31, 2, 1, MOSS_M)
    field.r(x + 1, 30, 1, 1, MOSS_D)
for x in range(0, 288, 5):
    if (x // 5) % 3 == 0:
        field.r(x, 30, 2, 1, PATH_DD)
for i in range(26):
    x = int(2 + rnd() * 284)
    y = 28 + int(rnd() * 4)
    field.r(x, y, 1, 1, PATH_DD if i % 2 else PATH_L)
# one puddle, catching the sky
field.r(61, 31, 6, 2, '#93a597')
field.r(62, 31, 4, 1, '#c2cfc2')
field.r(63, 32, 2, 1, '#cfdacc')

# ---- the near grass
field.r(0, 34, 288, 2, MOSS_M)
field.r(0, 36, 288, 6, MOSS_D)
for x in range(0, 288, 2):
    if rnd() > 0.55:
        field.r(x, 34, 1, 2, MOSS_D)
# the near verge pokes up unevenly, so the front of the frame is not a ruler
for x in range(0, 288, 3):
    if rnd() > 0.62:
        field.r(x, 33, 1, 1, MOSS_M)
    if rnd() > 0.86:
        field.r(x, 32, 1, 1, MOSS_M)

# a track forks off the road and runs to where the mailbox stands
for i, x in enumerate(range(248, 288)):
    field.r(x, 34, 1, 1 + (i // 5), PATH)
    field.r(x, 34 + (i // 5), 1, 1, PATH_D)

# weeds spilling over both road edges
for x in range(0, 288, 7):
    if (x // 7) % 2:
        field.r(x, 26, 1, 1, MOSS_M)
        field.r(x + 2, 26, 1, 2, MOSS_D)
    else:
        field.r(x + 1, 32, 1, 1, MOSS_M)
        field.r(x + 3, 32, 1, 2, MOSS_D)

# ---- the trees, standing behind the road
for tx, base, w, h in ((38, 27, 13, 11), (150, 27, 14, 12), (268, 27, 13, 11)):
    tree(field, tx, base, w, h)
for tx in (96, 208):
    pine(field, tx, 27, 12)

# ---- bushes, stones, hay
for bx, by in ((20, 24), (78, 25), (132, 24), (206, 25), (250, 24)):
    bush(field, bx, by, 7)
for i in range(7):
    rx = int(4 + rnd() * 278)
    ry = 34 + int(rnd() * 5)
    field.r(rx, ry, 2, 1, '#7a7264')
    field.dot(rx, ry, '#918a7a')
    field.dot(rx + 2, ry + 1, '#585349')
hay(field, 84, 33)
hay(field, 93, 34)
hay(field, 260, 34)
for mx, my in ((150, 39), (153, 40), (147, 41)):
    field.r(mx, my, 2, 2, '#e6d9c0')
    field.r(mx, my, 2, 1, TERRA)

# ---- tufts and flowers, kept off the road
for i in range(34):
    x = int(rnd() * 286)
    if rnd() > 0.45:
        tuft(field, x, 21 + int(rnd() * 5), 2 + int(rnd() * 2), MOSS_M, MOSS_L)
    else:
        tuft(field, x, 34 + int(rnd() * 6), 3 + int(rnd() * 3), MOSS_INK, MOSS_D)
palette = (FLOWER_W, FLOWER_G, FLOWER_T, FLOWER_B, FLOWER_P)
for i in range(16):
    x = int(rnd() * 284)
    if rnd() > 0.4:
        flower(field, x, 21 + int(rnd() * 4), palette[int(rnd() * 5)])
    else:
        flower(field, x, 34 + int(rnd() * 6), palette[int(rnd() * 5)])

# ---- two butterflies, and a bee
butterfly(field, 56, 38, FLOWER_G)
butterfly(field, 172, 39, FLOWER_B)
field.r(224, 25, 1, 1, '#3b2f22')
field.dot(225, 24, '#e8d9b0')
field.r(226, 25, 1, 1, '#3b2f22')

root = pathlib.Path(__file__).resolve().parent.parent
for name, layer in (('desk-sky', sky), ('desk-hills', hills), ('desk-field', field)):
    out = root / 'assets/svg' / f'{name}.svg'
    out.write_text(layer.svg())
    print(f'{name}.svg  {layer.w}x{H}  {len(layer.runs)} runs  {len(out.read_text()) // 1024}kb')
