#!/usr/bin/env python3
"""Draws the four project thumbnails as pixel art, one SVG per card.

Each canvas is 96 x 64 pixels and is shown at 3x, so every edge lands on a
whole pixel. They are deliberately illustration-first: a night farm, a
lighthouse, a menu kit, a notebook. Run from the portfolio folder:

    python3 tools/build-thumbs.py
"""
import pathlib

W, H = 96, 64

INK = '#16181f'
PAPER = '#f4efe4'


class G:
    def __init__(self, w=W, h=H):
        self.w, self.h = w, h
        self.runs = []

    def r(self, x, y, w, h, f):
        if w <= 0 or h <= 0:
            return
        self.runs.append((f, f'M{int(x)} {int(y)}h{int(w)}v{int(h)}h-{int(w)}z'))

    def dot(self, x, y, f):
        self.r(x, y, 1, 1, f)

    def disc(self, cx, cy, rad, f):
        for dy in range(-int(rad), int(rad) + 1):
            half = int((rad * rad - dy * dy) ** 0.5)
            self.r(cx - half, cy + dy, half * 2 + 1, 1, f)

    def line(self, x0, y0, x1, y1, f):
        """A one-pixel line, Bresenham, for ropes and beams."""
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        while True:
            self.dot(x0, y0, f)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy

    def svg(self):
        out, fill, buf = [], None, []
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
                % (self.w, self.h, self.w, self.h, ''.join(out)))


# --------------------------------------------------------------- 01 Meadowlight
def meadowlight():
    g = G()
    # night sky, darker overhead
    for i, band in enumerate(('#141d33', '#182240', '#1d2a4c', '#233257', '#2b3b62')):
        g.r(0, i * 6, W, 6, band)
    for i in range(16):
        x = (i * 37) % W
        y = (i * 13) % 26
        g.dot(x, y, '#8f9dc4' if i % 3 else '#e8e3c8')
    # moon with a halo and one crater
    g.disc(74, 13, 7, '#2f3f68')
    g.disc(74, 13, 6, '#e6e0c4')
    g.disc(72, 11, 2, '#d3ccb0')
    g.dot(74, 14, '#c9c2a6')
    g.dot(76, 15, '#c9c2a6')
    # far hills, then the valley floor
    for x in range(W):
        top = 30 - int(6 * abs(((x + 6) % 40) - 20) / 20)
        g.r(x, top, 1, 34 - top, '#1b2740')
    for x in range(W):
        top = 34 - int(4 * abs(((x + 26) % 52) - 26) / 26)
        g.r(x, top, 1, 40 - top, '#22303a')
    g.r(0, 38, W, 26, '#2b4032')
    g.r(0, 38, W, 2, '#35503c')
    # crop rows running away from us
    for i, y in enumerate(range(42, 64, 4)):
        g.r(0, y, W, 1, '#25402f')
        for x in range((i * 5) % 7, W, 9):
            g.r(x, y - 2, 1, 2, '#3d5b42')
    # a farmhouse with one lit window
    g.r(16, 30, 24, 12, '#5d4433')
    g.r(16, 30, 24, 1, '#6f523d')
    g.r(13, 26, 30, 5, '#7a3f31')
    g.r(13, 26, 30, 1, '#8f4b38')
    g.r(37, 20, 4, 7, '#4a3627')
    g.r(37, 20, 4, 1, '#5c4433')
    g.r(20, 33, 6, 6, '#f0c070')
    g.r(20, 33, 6, 1, '#f7dfa4')
    g.r(21, 36, 4, 1, '#c99a2e')
    g.r(31, 34, 5, 8, '#3b2b1f')
    # a fence in front, and fireflies
    for x in range(0, W, 12):
        g.r(x, 44, 1, 6, '#4a5a4a')
    g.r(0, 45, W, 1, '#4a5a4a')
    for fx, fy in ((8, 52), (44, 49), (78, 56), (60, 46)):
        g.dot(fx, fy, '#f2e39a')
        g.dot(fx + 1, fy, '#8f8a55')
        g.dot(fx - 1, fy + 1, '#8f8a55')
    # the front of the frame falls into shadow
    g.r(0, 60, W, 4, '#1f3327')
    return g


# --------------------------------------------------------------- 02 Signal Deep
def signaldeep():
    g = G()
    for i, band in enumerate(('#0f1522', '#141c2c', '#1a2436', '#202c42', '#26334c', '#2b3a54')):
        g.r(0, i * 5, W, 6, band)
    g.r(0, 30, W, 5, '#30405c')
    for i in range(22):
        g.dot((i * 29) % W, (i * 11) % 30, '#7f8db2' if i % 4 else '#dfe4f0')
    # a crescent moon, and two banks of cloud drifting under it
    g.disc(16, 11, 6, '#d9dcc8')
    g.disc(19, 9, 5, '#141c2c')
    for cx, cy, cw in ((34, 8, 20), (60, 13, 16), (24, 16, 12), (46, 20, 10)):
        g.r(cx, cy, cw, 2, '#2b374f')
        g.r(cx + 2, cy - 1, cw - 5, 1, '#334158')
    # the sea, with a pale reflection under the light
    for i, band in enumerate(('#1c3a4a', '#224654', '#27505e', '#2c5a68', '#316472')):
        g.r(0, 34 + i * 6, W, 6, band)
    for i in range(9):
        y = 36 + i * 3
        g.r(64 - i, y, 14 + i * 2, 1, '#3f6f7c' if i % 2 else '#35606d')
    for i, (x, y) in enumerate(((6, 37), (22, 41), (40, 38), (12, 45), (32, 48),
                                (52, 43), (8, 52), (26, 55), (46, 52), (60, 57))):
        g.r(x, y, 3, 1, '#5d8f9c')
        g.dot(x + 1, y - 1, '#7fadb9')
    # the cliff, rising to the right of the frame
    cliff = [(58, 62), (58, 44), (60, 40), (63, 36), (66, 33), (70, 31), (74, 30), (80, 28),
             (88, 27), (96, 26)]
    for i in range(len(cliff) - 1):
        x0, y0 = cliff[i]
        x1, y1 = cliff[i + 1]
        for x in range(int(x0), int(x1) + 1):
            t = (x - x0) / max(1, (x1 - x0))
            y = int(round(y0 + (y1 - y0) * t))
            g.r(x, y, 1, H - y, '#262c36')
            g.r(x, y, 1, 2, '#39414f')
    for rx, ry, rw in ((62, 44, 8), (72, 38, 10), (84, 34, 8), (66, 52, 12), (80, 48, 10)):
        g.r(rx, ry, rw, 2, '#303845')
        g.r(rx + 1, ry, rw - 4, 1, '#3d4657')
    # the lighthouse: bands, gallery, lantern, and a roof
    g.r(66, 12, 11, 18, '#e8e2d2')
    g.r(66, 12, 3, 18, '#f4efe4')
    for y in (15, 19, 23):
        g.r(66, y, 11, 3, '#a9503a')
        g.r(66, y, 3, 3, '#b9664f')
    g.r(64, 10, 15, 2, '#3b4150')
    g.r(64, 10, 15, 1, '#596174')
    g.r(68, 4, 7, 6, '#f4d98a')
    g.r(68, 4, 7, 1, '#fbeeba')
    g.r(70, 5, 3, 4, '#fff8d8')
    g.r(67, 3, 9, 1, '#3b4150')
    g.r(70, 1, 3, 2, '#3b4150')
    g.dot(71, 2, '#c8603f')
    # the beam: two wedges of light, thinning as they go
    for i in range(26):
        tall = max(1, 3 - i // 9)
        g.r(61 - i, 5 + i // 9, 1, tall, '#8e8659')
        g.r(82 + i, 5 + i // 9, 1, tall, '#8e8659')
        if i < 10:
            g.r(61 - i, 5, 1, 1, '#c2b47c')
            g.r(82 + i, 5, 1, 1, '#c2b47c')
    # a radio mast on the cliff top, and one gull
    g.r(88, 14, 1, 14, '#4a5162')
    g.r(86, 18, 5, 1, '#4a5162')
    g.r(87, 22, 3, 1, '#4a5162')
    g.dot(88, 13, '#c8603f')
    g.dot(30, 28, '#93a0b8')
    g.dot(31, 27, '#93a0b8')
    g.dot(32, 28, '#93a0b8')
    return g


# ----------------------------------------------------------------- 03 Lantern UI
def lanternui():
    g = G()
    g.r(0, 0, W, H, '#1a1d24')
    for y in range(0, H, 4):
        g.r(0, y, W, 1, '#1e222a')
    for x in range(0, W, 4):
        g.r(x, 0, 1, H, '#1e222a')
    # the nine-slice frame: outer iron, inner cream, corner studs
    g.r(8, 6, 80, 52, '#0f1218')
    g.r(9, 7, 78, 50, '#4a3a2c')
    g.r(11, 9, 74, 46, '#6b5236')
    g.r(12, 10, 72, 44, PAPER)
    g.r(12, 10, 72, 2, '#fffdf6')
    for cx, cy in ((11, 9), (82, 9), (11, 52), (82, 52)):
        g.r(cx, cy, 3, 3, '#8a6b45')
        g.dot(cx + 1, cy + 1, '#c9a55c')
    # the title bar: a lantern, and a rule
    g.r(16, 14, 8, 9, '#c99a2e')
    g.r(17, 15, 6, 7, '#f7dfa4')
    g.r(18, 17, 4, 3, '#c8603f')
    g.r(16, 13, 8, 1, '#6b5236')
    g.r(16, 23, 8, 1, '#6b5236')
    g.r(28, 15, 26, 2, '#3b2416')
    g.r(28, 19, 18, 1, '#8a5a3b')
    g.r(28, 22, 22, 1, '#c9b083')
    # three menu rows, the middle one focused
    for i, y in enumerate((28, 38, 48)):
        g.r(16, y, 64, 7, '#e6dcc6' if i != 1 else '#f7dfa4')
        g.r(16, y, 64, 1, '#f2ead6')
        g.r(16, y + 6, 64, 1, '#c9b083')
        g.r(20, y + 2, 22 - i * 3, 3, '#3b2416')
    g.r(15, 37, 66, 1, '#c8603f')
    g.r(15, 44, 66, 1, '#c8603f')
    g.r(13, 38, 1, 5, '#c8603f')
    g.r(84, 38, 1, 5, '#c8603f')
    # the focus cursor, sitting on the row
    g.r(66, 39, 6, 5, '#f4efe4')
    g.r(67, 40, 4, 3, '#16181f')
    g.r(67, 40, 2, 2, '#f4efe4')
    # two stray pixels of glow, and the corner ticks
    g.dot(9, 57, '#c99a2e')
    g.dot(86, 59, '#c99a2e')
    for x, y, dx, dy in ((3, 3, 1, 1), (92, 3, -1, 1), (3, 60, 1, -1), (92, 60, -1, -1)):
        g.r(x, y, 2, 1, '#3b4150')
        g.r(x, y, 1, 2, '#3b4150')
    return g


# ---------------------------------------------------------------- 04 Field Notes
def fieldnotes():
    g = G()
    # the desk
    g.r(0, 0, W, H, '#8a5a3b')
    for y in range(0, H, 6):
        g.r(0, y, W, 1, '#7a4a2e')
    g.r(0, 0, W, 2, '#6b4226')
    # the open notebook, two pages on a soft shadow
    g.r(9, 5, 78, 55, '#d8cdb4')
    g.r(10, 6, 76, 53, PAPER)
    g.r(48, 6, 1, 53, '#c9bda2')
    g.r(12, 8, 34, 49, '#fbf7ec')
    g.r(50, 8, 34, 49, '#fbf7ec')
    # the ruling on both pages
    for y in range(12, 56, 4):
        g.r(13, y + 3, 32, 1, '#e2d8c0')
        g.r(51, y + 3, 32, 1, '#e2d8c0')
    g.r(13, 11, 20, 1, '#c9b083')
    # left page: a sprite grid and a sketch on it
    g.r(14, 14, 28, 24, '#efe6d2')
    for x in range(14, 43, 2):
        g.r(x, 14, 1, 24, '#e0d5bd')
    for y in range(14, 39, 2):
        g.r(14, y, 28, 1, '#e0d5bd')
    body = '#5f8a4a'; body_d = '#42663a'; eye = '#16181f'; hi = '#8fbb6a'
    g.disc(27, 26, 6, body)
    g.r(22, 30, 11, 5, body)
    g.r(22, 33, 11, 2, body_d)
    g.r(24, 20, 3, 2, hi)
    g.dot(24, 25, eye); g.dot(30, 25, eye)
    g.r(25, 28, 5, 1, body_d)
    g.dot(20, 28, body_d); g.dot(34, 28, body_d)
    # a palette strip of eight swatches
    for i, f in enumerate(('#16181f', '#4a3a2c', '#a9503a', '#c9a55c', '#6f7a45',
                           '#356049', '#8aa8c0', '#f4efe4')):
        g.r(14 + i * 4, 42, 3, 4, f)
    g.r(14, 47, 27, 1, '#c9b083')
    # right page: notes, a bullet list, a tiny island sketch
    g.r(52, 13, 14, 2, '#3b2416')
    for i, y in enumerate(range(18, 34, 4)):
        g.dot(53, y, '#a9503a')
        g.r(55, y, 16 + (i * 3) % 11, 1, '#8a7a62')
    g.r(52, 35, 30, 1, '#c9b083')
    g.r(52, 39, 20, 12, '#dfe7ea')
    g.r(52, 49, 20, 2, '#b9c9b4')
    g.r(56, 45, 6, 4, '#c9a55c')
    g.r(58, 43, 2, 2, '#6f7a45')
    g.r(63, 47, 6, 2, '#b9c9b4')
    g.dot(70, 42, '#8aa8c0')
    # the spiral binding
    for y in range(8, 58, 6):
        g.r(8, y, 3, 3, '#8a8f98')
        g.r(8, y, 3, 1, '#b9bdc4')
    # a pencil lying on the right, and a paperclip on the left
    g.r(56, 58, 30, 3, '#c9a55c')
    g.r(56, 58, 30, 1, '#dcbc72')
    g.r(84, 58, 4, 3, '#e8a08a')
    g.r(84, 58, 1, 3, '#3b4150')
    g.r(13, 6, 3, 7, '#b9bdc4')
    g.r(15, 8, 1, 4, '#8a8f98')
    return g


root = pathlib.Path(__file__).resolve().parent.parent
for name, fn in (('thumb-meadowlight', meadowlight), ('thumb-signal', signaldeep),
                 ('thumb-lantern', lanternui), ('thumb-notes', fieldnotes)):
    g = fn()
    out = root / 'assets/svg' / f'{name}.svg'
    out.write_text(g.svg())
    print(f'{name}.svg  {g.w}x{g.h}  {len(g.runs)} runs  {len(out.read_text()) // 1024}kb')
