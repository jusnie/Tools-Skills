#!/usr/bin/env python3
"""Builds the 9:16 pixel room and splices it into index.html.

The painting lives in `room_art.py` (drawn with `skills/pixel-art-studio`); this
file is the site-side half: it turns the Sprite into SVG (`pixelsvg`), drops the
interactive layers on top (the walkable lane inside the CRT, the mailbox at the
end of it, the pointer, the clock digits) and rewrites the scene between
`<!-- scene:start -->` and `<!-- scene:end -->`.

The screen is a hole: 72 x 42 art pixels at (54, 122), the same box the old room
used, so the three lane layers keep their dimensions, their parallax and their
walk maths.

Run:  python3 tools/build-room.py        # SVG + index.html
      python3 tools/build-room.py --png  # also refresh the PNG preview
"""
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))

import pixelsvg  # noqa: E402
from room_art import draw  # noqa: E402

W, H = 180, 320
SCENE = (0, 0, W, H)                 # what the stage frames when it is zoomed out
SCREEN = (54, 122, 72, 42)           # the CRT's picture, and where the zoom ends
CREAM, GOLD, TERRA = '#e2d8c0', '#e8b95f', '#b5563c'

# the 5x7 pixel font the clock, the hints and the wordmark are drawn with
G = {
    'A': '01110 10001 10001 11111 10001 10001 10001',
    'M': '10001 11011 10101 10101 10001 10001 10001', 'S': '01111 10000 10000 01110 00001 00001 11110',
    'C': '01111 10000 10000 10000 10000 10000 01111',
    'D': '11110 10001 10001 10001 10001 10001 11110', 'E': '11111 10000 10000 11110 10000 10000 11111',
    'H': '10001 10001 10001 11111 10001 10001 10001', 'T': '11111 00100 00100 00100 00100 00100 00100',
    'B': '11110 10001 10001 11110 10001 10001 11110', 'F': '11111 10000 10000 11110 10000 10000 10000',
    'G': '01111 10000 10000 10111 10001 10001 01111', 'P': '11110 10001 10001 11110 10000 10000 10000',
    'V': '10001 10001 10001 10001 10001 01010 00100', 'X': '10001 10001 01010 00100 01010 10001 10001',
    'Z': '11111 00001 00010 00100 01000 10000 11111', 'Q': '01110 10001 10001 10001 10101 10010 01101',
    '0': '01110 10001 10011 10101 11001 10001 01110', '1': '00100 01100 00100 00100 00100 00100 01110',
    '2': '01110 10001 00001 00010 00100 01000 11111', '3': '11110 00001 00001 01110 00001 00001 11110',
    '4': '00010 00110 01010 10010 11111 00010 00010', '5': '11111 10000 11110 00001 00001 10001 01110',
    '6': '00110 01000 10000 11110 10001 10001 01110', '7': '11111 00001 00010 00100 01000 01000 01000',
    '8': '01110 10001 10001 01110 10001 10001 01110', '9': '01110 10001 10001 01111 00001 00010 01100',
    ':': '00000 00100 00100 00000 00100 00100 00000',
    ' ': '00000 00000 00000 00000 00000 00000 00000',
    '.': '00000 00000 00000 00000 00000 00110 00110',
}


SCENE_STYLE = (
    '<style>'
    '.ui{user-select:none;pointer-events:none}'
    '.mailbox{cursor:pointer}'
    '.mailbox .flag{transform-box:fill-box;transform-origin:left bottom}'
    '#cursor{transition:transform .3s cubic-bezier(.3,1.4,.6,1)}'
    '.blink{animation:blink 1s steps(1) infinite}'
    '.mailbox:hover{filter:brightness(1.12)}'
    '.mailbox:focus-visible{filter:brightness(1.2)}'
    '.flag-lift{animation:lift .5s steps(1) forwards}'
    '@keyframes blink{50%{opacity:0}}'
    '@keyframes lift{to{transform:rotate(-18deg)}}'
    '@media (prefers-reduced-motion:reduce){.blink{animation:none}}'
    '</style>'
)


def px_path(text, x=0, y=0):
    d = ''
    for i, ch in enumerate(text.upper()):
        for r, row in enumerate(G.get(ch, '').split(' ')):
            for c, bit in enumerate(row):
                if bit == '1':
                    d += f'M{x + i * 6 + c} {y + r}h1v1h-1z'
    return d


def px_width(text):
    return len(text) * 6


CURSOR = [
    'X.......',
    'XX......',
    'X.X.....',
    'X..X....',
    'X...X...',
    'X....X..',
    'X.....X.',
    'X..XXX..',
    'X..X....',
    'X.X.....',
]


def mailbox(mb=262.5):
    """The box at the end of the lane, in lane units: 11 wide, 15 tall."""
    o = ['<g id="mailbox" class="mailbox" role="button" tabindex="0" aria-haspopup="dialog" '
         'aria-expanded="false" aria-label="Open the mailbox">']
    o.append(f'<rect x="{mb + 1}" y="40.2" width="11" height="1.8" fill="#20281f" opacity=".7"/>')
    # the post
    o.append(f'<rect x="{mb + 5}" y="33" width="2" height="8" fill="#2a1b12"/>')
    o.append(f'<rect x="{mb + 5}" y="33" width="1" height="8" fill="#54351f"/>')
    # the body: stepped top, flat faces, no strokes
    o.append(f'<path fill="#5e2a20" d="M{mb} 30.4h11v4.4h-11z"/>')
    o.append(f'<path fill="#8c3f2e" d="M{mb} 29h11v3.2h-11z"/>')
    o.append(f'<path fill="#b5563c" d="M{mb + 1} 27.8h9v1.6h-9z"/>')
    o.append(f'<path fill="#d4794f" d="M{mb + 2} 27h7v1.2h-7z"/>')
    o.append(f'<path fill="#3d1a13" d="M{mb + 2} 30.6h7v1.2h-7z"/>')
    o.append(f'<path fill="#d4794f" d="M{mb + 2.4} 29.4h6v0.9h-6z"/>')
    o.append(f'<path fill="{GOLD}" d="M{mb + 8.4} 33.6h1.6v1.4h-1.6z"/>')
    # the flag, which the page raises when the letters open
    o.append('<g class="flag">')
    o.append(f'<rect x="{mb + 9}" y="23.6" width="1" height="8.4" fill="#3d1a13"/>')
    o.append(f'<path fill="{GOLD}" d="M{mb + 9.8} 23.6h3.4v3.6h-3.4z"/>')
    o.append(f'<path fill="#ffe3a2" d="M{mb + 9.8} 23.6h3.4v1h-3.4z"/>')
    o.append('</g>')
    o.append('</g>')
    return '\n'.join(o)


def pointer():
    """A pixel arrow with a one-pixel dark edge, so it reads on any ground."""
    cw, ch = len(CURSOR[0]), len(CURSOR)
    cells = {(x, y) for y, row in enumerate(CURSOR) for x, c in enumerate(row) if c == 'X'}
    edge = set()
    for x, y in cells:
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (x + dx, y + dy)
            if n not in cells:
                edge.add(n)
    out = ['<g id="cursor" transform="translate(30 32)">']
    for x, y in sorted(edge):
        out.append(f'<rect x="{x}" y="{y}" width="1" height="1" fill="#12141c" opacity=".85"/>')
    for x, y in sorted(cells):
        out.append(f'<rect x="{x}" y="{y}" width="1" height="1" fill="{CREAM}"/>')
    out.append('</g>')
    return '\n'.join(out)


def glyph_defs():
    o = ['<g id="px-glyphs">']
    for ch in G:
        o.append(f'<g id="px-{ch}"><path d="{px_path(ch)}" fill="currentColor"/></g>')
    o.append('</g>')
    return '\n'.join(o)


def clock_overlay():
    """Sits on the face painted at (136, 108) in room_art.py."""
    x, y = 145, 116
    o = [f'<g id="clock-h" transform="translate({x} {y})" fill="{GOLD}">'
         f'<use href="#px-0"/><use href="#px-0" x="6"/></g>']
    o.append('<g class="blink">'
             f'<rect x="{x + 12}" y="{y + 1.5}" width="1.2" height="1.2" fill="{GOLD}"/>'
             f'<rect x="{x + 12}" y="{y + 4.6}" width="1.2" height="1.2" fill="{GOLD}"/></g>')
    o.append(f'<g id="clock-m" transform="translate({x + 14} {y})" fill="{GOLD}">'
             f'<use href="#px-0"/><use href="#px-0" x="6"/></g>')
    # PH, and the AM/PM that main.js swaps
    o.append(f'<path d="{px_path("PH", x, y + 9)}" fill="#8e9aab"/>')
    o.append('<g id="ampm-am">'
             f'<path d="{px_path("AM", x + 16, y + 9)}" fill="{GOLD}"/></g>')
    o.append('<g id="ampm-pm" style="display:none">'
             f'<path d="{px_path("PM", x + 16, y + 9)}" fill="{GOLD}"/></g>')
    return '\n'.join(o)


def lane_layers():
    sx, sy, sw, sh = SCREEN
    o = [f'<clipPath id="screen-clip"><rect x="{sx}" y="{sy}" width="{sw}" height="{sh}"/></clipPath>',
         '<g clip-path="url(#screen-clip)">',
         f'<image id="w-sky" x="{sx - 1}" y="{sy - 1}" width="{sw + 2}" height="{sh + 2}" '
         f'preserveAspectRatio="none" href="assets/svg/lane-sky.svg"/>',
         f'<g transform="translate({sx} {sy})">',
         '<g id="w-hills"><image x="0" y="0" width="176" height="42" '
         'preserveAspectRatio="none" href="assets/svg/lane-hills.svg"/></g>',
         '<g id="w-field"><image x="0" y="0" width="288" height="42" '
         'preserveAspectRatio="none" href="assets/svg/lane-field.svg"/>',
         mailbox(), pointer(), '</g>', '</g>',
         # the CRT glass: a slack reflection over the picture, and the corner shading
         f'<path fill="#bfe3ea" opacity=".07" d="M{sx + 4} {sy + sh - 8}L{sx + 16} {sy + 6}'
         f'h1L{sx + 5} {sy + sh - 8}z"/>',
         f'<path fill="#0d1118" opacity=".35" d="M{sx} {sy + sh - 2}h{sw}v2h-{sw}z"/>',
         '</g>']
    return '\n'.join(o)


def build(sprite):
    paths, stats = pixelsvg.to_paths(sprite)
    art = pixelsvg.group(paths)
    scene = (
        f'<svg xmlns="http://www.w3.org/2000/svg" id="scene" class="scene" width="{W}" '
        f'height="{H}" viewBox="{SCENE[0]} {SCENE[1]} {SCENE[2]} {SCENE[3]}" '
        'role="img" aria-label="A pixel-art room at dusk: a window with the city in it, a shelf of '
        'books, a map, a computer whose screen shows a country lane ending at a mailbox, a cat asleep '
        'in the window light and a clock showing the time in the Philippines">\n'
        f'{SCENE_STYLE}\n{glyph_defs()}\n{art}\n{lane_layers()}\n{clock_overlay()}\n</svg>'
    )
    return scene, stats


def main():
    sprite = draw()
    scene, stats = build(sprite)
    (ROOT / 'assets/svg/scene-room.svg').write_text(scene + '\n')

    word = 'MY WORKS'
    (ROOT / 'assets/svg/word-my-works.svg').write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {px_width(word)} 7" '
        f'role="img" aria-label="My works"><path d="{px_path(word)}" fill="#e0b47c"/></svg>\n')

    page = ROOT / 'index.html'
    html = page.read_text()
    start = html.index('<!-- scene:start -->')
    end = html.index('<!-- scene:end -->')
    html = html[:start] + '<!-- scene:start -->\n' + scene + '\n' + html[end:]
    page.write_text(html)

    if '--png' in sys.argv:
        sprite.save_png(str(ROOT / 'pixel-study-9x16.png'), scale=4)

    print(f"scene-room.svg: {stats['rects']} rects in {stats['colors']} colours, "
          f"{len(scene) // 1024}kb; index.html {len(html) // 1024}kb")


if __name__ == '__main__':
    main()
