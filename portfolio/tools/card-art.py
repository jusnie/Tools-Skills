#!/usr/bin/env python3
"""Draw the two faces of the ID badge as textures for the 3D lanyard.

    /tmp/pixvenv/bin/python tools/card-art.py     # needs Pillow

Writes public/card/front.webp and public/card/back.webp at 1024 x 1440, the
1.6 : 2.25 aspect the Lanyard component's portrait card uses.

The card is seen at roughly a third of the texture's size in the hero, so the
design is built for that downscale: 72 px margins, 3 px hairlines, type no
smaller than 20 px, barcode bars wide enough to survive it.
"""
import pathlib
import random

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1024, 1440
M = 72  # margin

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE.parent / "public" / "card"
FONTS = HERE.parent / "node_modules" / "geist" / "dist" / "fonts"

PAPER = (247, 245, 239)
PAPER_2 = (238, 235, 227)
CHIP = (231, 227, 217)
INK = (23, 24, 27)
INK_2 = (95, 96, 89)
RULE = (220, 215, 204)
WEBBING = (200, 16, 46)
WHITE = (255, 255, 255)
SILHOUETTE = (207, 203, 194)


def font(family, weight, size):
    name = f"GeistMono-{weight}.ttf" if family == "mono" else f"Geist-{weight}.ttf"
    folder = "geist-mono" if family == "mono" else "geist-sans"
    return ImageFont.truetype(str(FONTS / folder / name), size)


def tracked(draw, xy, text, f, fill, tracking=0, center=True):
    widths = [draw.textlength(ch, font=f) for ch in text]
    total = sum(widths) + tracking * (len(text) - 1)
    x, y = xy
    if center:
        x -= total / 2
    for ch, w in zip(text, widths):
        draw.text((x, y), ch, font=f, fill=fill)
        x += w + tracking
    return total


def right(draw, xy_right, y, text, f, fill):
    x = xy_right - draw.textlength(text, font=f)
    draw.text((x, y), text, font=f, fill=fill)


def grain(img, strength=0.045):
    """A little paper tooth, so the card is not a flat vector fill."""
    noise = Image.effect_noise((W, H), 42).convert("L")
    noise = noise.filter(ImageFilter.GaussianBlur(0.6))
    layer = Image.new("RGB", (W, H), (128, 128, 128))
    layer.putalpha(noise.point(lambda v: int(abs(v - 128) * strength * 2)))
    img.paste(Image.blend(img, Image.merge("RGB", (noise, noise, noise)), 0.05).convert("RGB"), (0, 0))
    return img


def barcode(draw, box, seed=3):
    """Wide bars with real quiet zones: it has to read at a third of this size."""
    left, top, right, bottom = box
    draw.rectangle([left, top, right, bottom], fill=PAPER)
    rnd = random.Random(seed)
    x = left + 28
    while x < right - 28:
        width = rnd.choice([6, 6, 8, 10, 12])
        if x + width > right - 28:
            width = right - 28 - x
        if width <= 0:
            break
        draw.rectangle([x, top + 4, x + width, bottom - 4], fill=INK)
        x += width + rnd.choice([5, 6, 8, 10])


def weave_header(img, header_h):
    """A weave you can feel rather than see: 6% white over the webbing."""
    layer = Image.new("RGBA", (W, header_h), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for x in range(-header_h, W + header_h, 26):
        d.line([(x, 0), (x + header_h, header_h)], fill=(255, 255, 255, 16), width=2)
    img.paste(Image.alpha_composite(img.crop((0, 0, W, header_h)).convert("RGBA"), layer).convert("RGB"), (0, 0))


def front():
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)

    # Webbing band.
    header_h = 392
    draw.rectangle([0, 0, W, header_h], fill=WEBBING)
    weave_header(img, header_h)
    draw.rectangle([0, header_h - 6, W, header_h], fill=(168, 12, 38))

    # Punched slot.
    slot_w, slot_h = 168, 40
    draw.rounded_rectangle(
        [W / 2 - slot_w / 2, 44, W / 2 + slot_w / 2, 44 + slot_h],
        radius=slot_h / 2, fill=INK, outline=(255, 205, 212), width=2,
    )

    # Brand.
    tracked(draw, (W / 2, 212), "YASUDA.DEV", font("mono", "SemiBold", 46), WHITE, tracking=10)

    # Photo window: corner ticks say "placeholder" more quietly than a caption.
    px0, py0, pw = M + 96, 432, 560
    px1, py1 = px0 + pw, py0 + pw
    draw.rounded_rectangle([px0, py0, px1, py1], radius=12, fill=PAPER_2)

    cx, cy = (px0 + px1) / 2, py0 + 210
    draw.ellipse([cx - 86, cy - 86, cx + 86, cy + 86], fill=SILHOUETTE)
    draw.rounded_rectangle([cx - 158, cy + 98, cx + 158, py1 - 88], radius=78, fill=SILHOUETTE)

    tick = 44
    for x, y, dx, dy in ((px0, py0, 1, 1), (px1, py0, -1, 1), (px0, py1, 1, -1), (px1, py1, -1, -1)):
        draw.line([x, y, x + tick * dx, y], fill=(23, 24, 27, 60), width=4)
        draw.line([x, y, x, y + tick * dy], fill=(23, 24, 27, 60), width=4)

    draw.text((px0 + 24, py1 - 46), "PHOTO 560 x 560", font=font("mono", "Medium", 22), fill=INK_2)

    # Name and role.
    tracked(draw, (W / 2, 1040), "Your Name", font("sans", "SemiBold", 76), INK, tracking=-1)
    role, rf = "Fullstack Developer", font("mono", "Medium", 30)
    chip_w = draw.textlength(role, font=rf) + 56
    chip_y = 1138
    draw.rounded_rectangle(
        [W / 2 - chip_w / 2, chip_y, W / 2 + chip_w / 2, chip_y + 62],
        radius=10, fill=CHIP, outline=(214, 209, 197), width=3,
    )
    tracked(draw, (W / 2, chip_y + 15), role, rf, INK_2)

    # Serial row.
    draw.line([M, 1300, W - M, 1300], fill=RULE, width=3)
    serial, year = "ID No. 0001", "2026"
    draw.text((M, 1320), serial, font=font("mono", "Medium", 26), fill=INK_2)
    right(draw, W - M, 1320, year, font("mono", "Medium", 26), INK_2)

    barcode(draw, (M, 1360, W - M, H - 12), seed=3)
    return grain(img)


def back():
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)

    # Magnetic stripe, with the embossed line a real one has.
    draw.rectangle([0, 0, W, 176], fill=INK)
    draw.line([0, 146, W, 146], fill=(60, 62, 68), width=3)

    label, email = "If found, return to", "you@example.com"
    draw.text((M, 240), label, font=font("mono", "Medium", 26), fill=INK_2)
    draw.text((M, 282), email, font=font("mono", "SemiBold", 42), fill=INK)

    rows = [("Holder", "Your Name"), ("Role", "Fullstack Developer"), ("Issued", "2026"), ("Serial", "0001")]
    y = 420
    for name, value in rows:
        draw.text((M, y), name, font=font("mono", "Medium", 24), fill=INK_2)
        right(draw, W - M, y - 2, value, font("mono", "SemiBold", 28), INK)
        y += 76
        draw.line([M, y - 24, W - M, y - 24], fill=RULE, width=2)

    fine = [
        "This card stays with the holder named above.",
        "It carries no data; the code below is decorative.",
        "Reach out before turning up at the door.",
    ]
    for i, line in enumerate(fine):
        draw.text((M, 790 + i * 40), line, font=font("mono", "Regular", 22), fill=INK_2)

    # Signature panel: the one thing every real badge back has that this was missing.
    panel_y = 966
    draw.rounded_rectangle([M, panel_y, W - M, panel_y + 132], radius=8, fill=PAPER_2, outline=(214, 209, 197), width=3)
    draw.line([M + 28, panel_y + 84, W - M - 28, panel_y + 84], fill=(206, 201, 189), width=2)
    draw.text((M + 28, panel_y + 96), "authorised signature", font=font("mono", "Medium", 20), fill=INK_2)

    barcode(draw, (M, 1180, W - M, 1268), seed=5)
    tracked(draw, (W / 2, 1300), "0001  ·  YASUDA.DEV", font("mono", "Medium", 22), INK_2, tracking=4)

    return grain(img)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    front().save(OUT / "front.webp", quality=92, method=6)
    back().save(OUT / "back.webp", quality=92, method=6)
    for name in ("front.webp", "back.webp"):
        print(name, (OUT / name).stat().st_size, "bytes")
