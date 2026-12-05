#!/usr/bin/env python3
"""Draw the two faces of the ID badge as textures for the 3D lanyard.

    /tmp/pixvenv/bin/python tools/card-art.py     # needs Pillow

Writes public/card/front.png and public/card/back.png at 1024 x 1440, the
1.6 : 2.25 aspect the Lanyard component's portrait card uses.
"""
import pathlib

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1440
HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE.parent / "public" / "card"
FONTS = HERE.parent / "node_modules" / "geist" / "dist" / "fonts"

PAPER = (247, 245, 239)
PAPER_2 = (233, 230, 222)
INK = (23, 24, 27)
INK_2 = (95, 96, 89)
WEBBING = (200, 16, 46)
WHITE = (255, 255, 255)
SILHOUETTE = (188, 185, 176)


def font(family, weight, size):
    name = f"GeistMono-{weight}.ttf" if family == "mono" else f"Geist-{weight}.ttf"
    folder = "geist-mono" if family == "mono" else "geist-sans"
    return ImageFont.truetype(str(FONTS / folder / name), size)


def tracked(draw, xy, text, f, fill, tracking=0, anchor_center=True):
    """Draw text with letter tracking; returns the width used."""
    widths = [draw.textlength(ch, font=f) for ch in text]
    total = sum(widths) + tracking * (len(text) - 1)
    x, y = xy
    if anchor_center:
        x -= total / 2
    for ch, w in zip(text, widths):
        draw.text((x, y), ch, font=f, fill=fill)
        x += w + tracking
    return total


def weave(draw, box, alpha=14):
    """A faint diagonal weave over the webbing, drawn line by line."""
    left, top, right, bottom = box
    layer = Image.new("RGBA", (right - left, bottom - top), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for x in range(-bottom + left, right + bottom, 14):
        d.line([(x, 0), (x + (bottom - top), bottom - top)], fill=(255, 255, 255, alpha), width=3)
    return layer


def barcode(draw, box, seed=11):
    left, top, right, bottom = box
    x = left
    widths = [3, 1, 2, 1, 4, 1, 2, 3, 1, 1, 3, 2]
    i = 0
    while x < right:
        w = widths[(i + seed) % len(widths)] * 2
        if x + w > right:
            w = right - x
        draw.rectangle([x, top, x + w, bottom], fill=INK)
        x += w + widths[(i + seed + 3) % len(widths)] * 2
        i += 1


def front():
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)

    # webbing header
    header_h = 470
    draw.rectangle([0, 0, W, header_h], fill=WEBBING)
    img.paste(weave(draw, (0, 0, W, header_h)), (0, 0), weave(draw, (0, 0, W, header_h)))

    # punched slot
    draw.rounded_rectangle([W / 2 - 104, 56, W / 2 + 104, 104], radius=24, fill=(23, 24, 27), outline=(207, 204, 196), width=4)

    # brand line
    tracked(draw, (W / 2, 150), "YASUDA.DEV", font("mono", "SemiBold", 46), WHITE, tracking=9)

    # photo placeholder
    ph = 640
    x0, y0 = (W - ph) / 2, 330
    draw.rounded_rectangle([x0, y0, x0 + ph, y0 + ph], radius=16, fill=PAPER_2, outline=(212, 208, 198), width=3)
    cx, cy = W / 2, y0 + ph * 0.42
    draw.ellipse([cx - 108, cy - 108, cx + 108, cy + 108], fill=SILHOUETTE)
    draw.rounded_rectangle([cx - 196, cy + 120, cx + 196, y0 + ph - 30], radius=90, fill=SILHOUETTE)
    tracked(draw, (W / 2, y0 + ph - 74), "Your photo here", font("mono", "Medium", 26), INK_2, tracking=1)

    # name and role
    tracked(draw, (W / 2, y0 + ph + 44), "Your Name", font("sans", "SemiBold", 66), INK, tracking=-1)
    chip = "Fullstack Developer"
    cw = draw.textlength(chip, font=font("mono", "Medium", 26)) + 48
    cy0 = y0 + ph + 140
    draw.rounded_rectangle([W / 2 - cw / 2, cy0, W / 2 + cw / 2, cy0 + 52], radius=10, fill=PAPER_2, outline=(212, 208, 198), width=3)
    tracked(draw, (W / 2, cy0 + 13), chip, font("mono", "Medium", 26), INK_2)

    # serial row
    draw.line([64, H - 216, W - 64, H - 216], fill=(214, 210, 200), width=3)
    f = font("mono", "Medium", 24)
    draw.text((64, H - 194), "ID No. 0001", font=f, fill=INK_2)
    year = "2026"
    draw.text((W - 64 - draw.textlength(year, font=f), H - 194), year, font=f, fill=INK_2)

    barcode(draw, (64, H - 128, W - 64, H - 54))
    return img


def back():
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)

    draw.rectangle([0, 0, W, 176], fill=INK)

    draw.text((72, 250), "If found, return to", font=font("mono", "Medium", 26), fill=INK_2)
    tracked(draw, (72, 300), "you@example.com", font("mono", "SemiBold", 40), INK, tracking=0, anchor_center=False)

    rows = [("Holder", "Your Name"), ("Role", "Fullstack Developer"), ("Issued", "2026"), ("Serial", "0001")]
    y = 470
    label_f = font("mono", "Medium", 24)
    value_f = font("mono", "SemiBold", 26)
    for label, value in rows:
        draw.text((72, y), label, font=label_f, fill=INK_2)
        vw = draw.textlength(value, font=value_f)
        draw.text((W - 72 - vw, y - 2), value, font=value_f, fill=INK)
        y += 62
        draw.line([72, y - 18, W - 72, y - 18], fill=(224, 220, 210), width=2)

    fine = [
        "This card stays with the holder named above.",
        "It carries no data: the code below is decorative.",
        "Reach out before turning up at the door.",
    ]
    for i, line in enumerate(fine):
        draw.text((72, 800 + i * 44), line, font=font("mono", "Regular", 22), fill=INK_2)

    barcode(draw, (72, H - 250, W - 72, H - 170), seed=5)
    tracked(draw, (W / 2, H - 128), "0001 · YASUDA.DEV", font("mono", "Medium", 22), INK_2, tracking=4)
    return img


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    front().save(OUT / "front.png", optimize=True)
    back().save(OUT / "back.png", optimize=True)
    for name in ("front.png", "back.png"):
        print(name, (OUT / name).stat().st_size, "bytes")
