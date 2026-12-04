#!/usr/bin/env python3
"""Draws the home-screen app icons: five folders and the pointer.

Each folder is the same 16 x 12 grid with its own three-tone ramp, so the row
reads as one set. Writes JSON in the same shape as tools/sprites/*.json, which
pixelfont.mjs turns into SVG:

    python3 tools/build-apps.py
    for a in work art tools about contact; do
      node tools/pixelfont.mjs --sprite tools/sprites/app-$a.json \\
        --out assets/svg/app-$a.svg --scale 1
    done
    node tools/pixelfont.mjs --sprite tools/sprites/cursor.json \\
      --out assets/svg/cursor.svg --scale 1
"""

import json
import os

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sprites')
INK = '#16181f'

FOLDER = [
    '................',
    '................',
    '.kkkk...........',
    'kllllk..........',
    'kllllkkkkkkkkkk.',
    'kllllllllllllllk',
    'kllllllllllllllk',
    'kmmmmmmmmmmmmmmk',
    'kmmmmmmmmmmmmmmk',
    'kdddddddddddddk.',
    '.kkkkkkkkkkkkk..',
    '................',
]

CURSOR = [
    'k.......',
    'kk......',
    'klk.....',
    'kllk....',
    'klllk...',
    'kllllk..',
    'klllllk.',
    'kllllkk.',
    'kllkk...',
    'kkk.....',
]

RAMPS = {
    'work':    ('#d8674a', '#b4441f', '#8a3116'),
    'art':     ('#5f8f74', '#356049', '#24422f'),
    'tools':   ('#d9ab3c', '#b98a1e', '#8a6512'),
    'about':   ('#8b95a3', '#616a77', '#454d58'),
    'contact': ('#5c6470', '#3a4048', '#22262c'),
}


def write(name, rows, palette):
    key = {}
    chars = 'abcdefghijklmnopqrstuvwxyz'
    used = sorted({c for row in rows for c in row if c != '.'})
    for i, c in enumerate(used):
        key[chars[i]] = palette[c]
    art = []
    for row in rows:
        art.append(''.join('.' if c == '.' else chars[used.index(c)] for c in row))
    path = os.path.join(OUT, name + '.json')
    with open(path, 'w') as fh:
        json.dump({'art': art, 'key': key, 'scale': 1}, fh, indent=1)
        fh.write('\n')
    print('%s  %dx%d, %d colours' % (os.path.relpath(path), len(rows[0]), len(rows), len(key)))


for app, (light, mid, dark) in RAMPS.items():
    write('app-' + app, FOLDER, {'k': INK, 'l': light, 'm': mid, 'd': dark})

write('cursor', CURSOR, {'k': INK, 'l': '#f4efe4'})
