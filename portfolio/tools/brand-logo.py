#!/usr/bin/env python3
"""Draw the Yasuda.Dev mark and lockup as SVG, then hand them to resvg for PNG.

    pip install fonttools
    python tools/brand-logo.py

Writes public/brand/{mark,lockup,lockup-reverse}.svg.

The wordmark is Geist Mono with the glyph outlines baked in, so the lockup does
not depend on the font being installed wherever it ends up. The mark is a red
tile with a cut corner (the badge's chamfer) and a bold Y punched out of it in
ink; the same tile is the favicon via app/icon.svg.
"""

import pathlib

from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.boundsPen import BoundsPen

INK="#17181B"; RED="#C8102E"; PAPER="#F7F5EF"; RED_HI="#FF2C40"
FD=pathlib.Path(__file__).resolve().parent.parent / "node_modules" / "geist" / "dist" / "fonts" / "geist-mono"
med=TTFont(str(FD / "GeistMono-Medium.ttf")); bold=TTFont(str(FD / "GeistMono-SemiBold.ttf"))
gm,cm,um = med.getGlyphSet(), med.getBestCmap(), med["head"].unitsPerEm
gb,cb   = bold.getGlyphSet(), bold.getBestCmap()

def outline(gs,cm,ch):
    name=cm[ord(ch)]
    pen=SVGPathPen(gs, ntos=lambda v: f"{v:.1f}")
    gs[name].draw(pen)
    bp=BoundsPen(gs); gs[name].draw(bp)
    return pen.getCommands(), gs[name].width, bp.bounds

# ---------------- mark: a red tile with a cut corner, bold Y punched in ink ----------
T=120; CUT=26
tile=[(0,0),(T-CUT,0),(T,CUT),(T,T),(0,T)]
yd,_,yb = outline(gb,cb,"Y")
TILE_Y=0.58
ks=T*TILE_Y/(yb[3]-yb[1])
kx=T/2-(yb[0]+yb[2])/2*ks
ky=T/2+(yb[1]+yb[3])/2*ks
tile_pts=" ".join(f"{x},{y}" for x,y in tile)
Y_PATH=f'<path d="{yd}" transform="translate({kx:.2f} {ky:.2f}) scale({ks:.5f} {-ks:.5f})" fill="{{y}}"/>'

mark = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 120" role="img" aria-label="Yasuda.Dev">\n'
        f'  <polygon points="{tile_pts}" fill="{RED}"/>\n  ' + Y_PATH.format(y=INK) + '\n</svg>\n')

# ---------------- wordmark ----------------
SIZE=66; TRACK=0.012; DOT=0.15; BEFORE=0.17; AFTER=0.07
def seg(text):
    x=0.0; out=[]
    for i,ch in enumerate(text):
        d,w,_=outline(gm,cm,ch)
        out.append((d,x))
        x += w*SIZE/um + (TRACK*SIZE if i<len(text)-1 else 0)
    return out, x
a, wa = seg("YASUDA")
b, wb = seg("DEV")
dot_w=DOT*SIZE; g1=BEFORE*SIZE; g2=AFTER*SIZE
xb = wa+g1+dot_w+g2
wm_w = xb+wb

MARK=112; GAP=46; X0=48; Y0=40
base = Y0 + MARK/2 + SIZE*0.355
tw = X0 + MARK + GAP + wm_w + X0
th_ = MARK + Y0*2
tx = X0 + MARK + GAP
tile_red = RED; y_ink = INK

def run(parts, ox, colour):
    o=[f'  <g fill="{colour}" transform="translate({ox:.2f} {base:.2f})">']
    for d,x in parts:
        o.append(f'    <path d="{d}" transform="translate({x:.2f} 0) scale({SIZE/um:.6f} {-SIZE/um:.6f})"/>')
    o.append("  </g>")
    return "\n".join(o)

def lockup(word, accent, mark_y):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {tw:.0f} {th_:.0f}" role="img" aria-label="Yasuda.Dev">
  <g transform="translate({X0} {Y0}) scale({MARK/T:.6f})">
    <polygon points="{tile_pts}" fill="{tile_red}"/>
    {Y_PATH.format(y=mark_y)}
  </g>
{run(a, tx, word)}
  <rect x="{tx+wa+g1:.2f}" y="{base-DOT*SIZE:.2f}" width="{dot_w:.2f}" height="{dot_w:.2f}" fill="{word}"/>
{run(b, tx+xb, accent)}
</svg>
'''

out=pathlib.Path(__file__).resolve().parent.parent / "public" / "brand"
out.mkdir(parents=True, exist_ok=True)
(out/"mark.svg").write_text(mark)
(out/"lockup.svg").write_text(lockup(INK, RED, INK))
(out/"lockup-reverse.svg").write_text(lockup(PAPER, RED_HI, INK))
print(f"lockup {tw:.0f} x {th_:.0f}; wordmark {wm_w:.0f}; ratio {tw/th_:.2f}")
