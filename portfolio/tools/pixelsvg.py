#!/usr/bin/env python3
"""Turn a pixel-art-studio Sprite into SVG that stays crisp at any zoom.

The room is painted with `skills/pixel-art-studio` (Pillow), where every pixel
is a decision the artist (or the build script) made. That is the right tool for
the painting, but the site needs vectors: the hero zooms into the monitor, so a
raster would turn to mush. This module closes the gap.

Because the art is already quantised to the pixel grid, the conversion is
lossless: `to_paths()` merges same-coloured pixels into rectangles (greedy,
largest-first) and emits one `<path>` per colour, so 57k pixels become a few
thousand `h`/`v` run commands instead of 57k elements.

    paths, stats = to_paths(sprite, order='paint')
    svg = f'<g shape-rendering="crispEdges">{paths}</g>'
"""
from __future__ import annotations

import tempfile


def _pixels(sprite):
    """The Sprite's pixels as (w, h, [[(r, g, b), ...]]) — read back through PNG
    so we never touch Pillow internals that the skill is free to change."""
    import os
    from PIL import Image

    with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as fh:
        tmp = fh.name
    try:
        sprite.save_png(tmp, scale=1)
        im = Image.open(tmp).convert('RGBA')
    finally:
        os.unlink(tmp)
    w, h = im.size
    px = im.load()
    return w, h, px


def to_paths(sprite, precision=0, skip=None):
    """Emit one <path> per colour. `skip` is a colour ('#rrggbb') to leave out."""
    w, h, px = _pixels(sprite)
    used = bytearray(w * h)
    runs = {}                                   # hex -> list of (x, y, rw, rh)

    for y in range(h):
        row = y * w
        for x in range(w):
            if used[row + x]:
                continue
            r, g, b, a = px[x, y]
            if a < 128:
                used[row + x] = 1
                continue
            key = '#%02x%02x%02x' % (r, g, b)
            if skip and key == skip:
                used[row + x] = 1
                continue
            # widen: same colour to the right
            rw = 1
            while x + rw < w and not used[row + x + rw] and px[x + rw, y][:3] == (r, g, b):
                rw += 1
            # heighten: the whole width must still match
            rh = 1
            while y + rh < h:
                ok = True
                base = (y + rh) * w
                for i in range(rw):
                    if used[base + x + i] or px[x + i, y + rh][:3] != (r, g, b):
                        ok = False
                        break
                if not ok:
                    break
                rh += 1
            for j in range(rh):
                base = (y + j) * w
                for i in range(rw):
                    used[base + x + i] = 1
            runs.setdefault(key, []).append((x, y, rw, rh))

    fmt = f'{{:.{precision}f}}' if precision else '{:g}'
    out = {}
    for key, rs in runs.items():
        d = []
        for x, y, rw, rh in rs:
            d.append(f'M{fmt.format(x)} {fmt.format(y)}h{fmt.format(rw)}v{fmt.format(rh)}'
                     f'h-{fmt.format(rw)}z')
        out[key] = f'<path fill="{key}" d="{"".join(d)}"/>'
    stats = {'colors': len(runs), 'rects': sum(len(v) for v in runs.values()),
             'px': w * h}
    return out, stats


def group(paths, order=None, crisp=True):
    """Join the per-colour paths in paint order (largest area first is a safe
    default; overlaps are impossible because every pixel belongs to one colour)."""
    keys = order or list(paths)
    sr = ' shape-rendering="crispEdges"' if crisp else ''
    body = '\n'.join(paths[k] for k in keys if k in paths)
    return f'<g{sr}>\n{body}\n</g>'
