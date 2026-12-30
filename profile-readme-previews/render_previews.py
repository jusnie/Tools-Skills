#!/usr/bin/env python3
"""Render eight GitHub profile README concepts for Yasuda.Dev.

Requires Pillow 11+. The source artwork is the artwork already used in
jusnie/jusnie; no external imagery or placeholder profile content is used.
"""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Iterable

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "assets"
OUT = ROOT / "png"
HEADERS = ROOT / "headers"
OUT.mkdir(exist_ok=True)
HEADERS.mkdir(exist_ok=True)

W, H = 1200, 1600
FONT_DIR = Path("/usr/share/fonts/truetype/dejavu")
SANS = FONT_DIR / "DejaVuSans.ttf"
SANS_BOLD = FONT_DIR / "DejaVuSans-Bold.ttf"
MONO = FONT_DIR / "DejaVuSansMono.ttf"
MONO_BOLD = FONT_DIR / "DejaVuSansMono-Bold.ttf"
SERIF = FONT_DIR / "DejaVuSerif.ttf"
SERIF_BOLD = FONT_DIR / "DejaVuSerif-Bold.ttf"


@lru_cache(maxsize=None)
def font(size: int, weight: str = "regular", family: str = "sans") -> ImageFont.FreeTypeFont:
    if family == "mono":
        path = MONO_BOLD if weight == "bold" else MONO
    elif family == "serif":
        path = SERIF_BOLD if weight == "bold" else SERIF
    else:
        path = SANS_BOLD if weight == "bold" else SANS
    return ImageFont.truetype(str(path), size)


def canvas(color: str) -> Image.Image:
    # RGB base + RGBA drawing mode gives true alpha blending for glass,
    # shadows, and scanlines. Drawing alpha directly onto RGBA would replace
    # pixels instead, then lose the intended transparency on RGB export.
    return Image.new("RGB", (W, H), color)


def draw_on(img: Image.Image) -> ImageDraw.ImageDraw:
    return ImageDraw.Draw(img, "RGBA")


def text(
    draw: ImageDraw.ImageDraw,
    xy: tuple[float, float],
    value: str,
    size: int,
    fill: str | tuple,
    weight: str = "regular",
    family: str = "sans",
    anchor: str | None = None,
    spacing: int = 4,
    align: str = "left",
) -> None:
    draw.text(xy, value, font=font(size, weight, family), fill=fill, anchor=anchor, spacing=spacing, align=align)


def tracked(
    draw: ImageDraw.ImageDraw,
    xy: tuple[float, float],
    value: str,
    size: int,
    fill: str | tuple,
    tracking: float = 2,
    weight: str = "bold",
    family: str = "mono",
    center: bool = False,
) -> float:
    f = font(size, weight, family)
    widths = [draw.textlength(ch, font=f) for ch in value]
    total = sum(widths) + tracking * max(0, len(value) - 1)
    x, y = xy
    if center:
        x -= total / 2
    start = x
    for ch, width in zip(value, widths):
        draw.text((x, y), ch, font=f, fill=fill)
        x += width + tracking
    return total


def wrap_lines(draw: ImageDraw.ImageDraw, value: str, f: ImageFont.FreeTypeFont, max_width: float) -> list[str]:
    lines: list[str] = []
    for raw_line in value.split("\n"):
        words = raw_line.split()
        if not words:
            lines.append("")
            continue
        line = words[0]
        for word in words[1:]:
            candidate = f"{line} {word}"
            if draw.textlength(candidate, font=f) <= max_width:
                line = candidate
            else:
                lines.append(line)
                line = word
        lines.append(line)
    return lines


def paragraph(
    draw: ImageDraw.ImageDraw,
    xy: tuple[float, float],
    value: str,
    size: int,
    fill: str | tuple,
    max_width: float,
    weight: str = "regular",
    family: str = "sans",
    line_height: float | None = None,
    anchor: str = "left",
) -> float:
    f = font(size, weight, family)
    lines = wrap_lines(draw, value, f, max_width)
    lh = line_height or size * 1.5
    x, y = xy
    for line in lines:
        if anchor == "center":
            text(draw, (x, y), line, size, fill, weight, family, anchor="mt")
        else:
            text(draw, (x, y), line, size, fill, weight, family)
        y += lh
    return y


def pill(
    draw: ImageDraw.ImageDraw,
    xy: tuple[float, float],
    value: str,
    fg: str | tuple,
    bg: str | tuple,
    outline: str | tuple | None = None,
    size: int = 16,
    family: str = "mono",
    pad_x: int = 15,
    height: int = 36,
    radius: int | None = None,
    weight: str = "bold",
) -> float:
    x, y = xy
    f = font(size, weight, family)
    width = draw.textlength(value, font=f) + 2 * pad_x
    draw.rounded_rectangle(
        (x, y, x + width, y + height),
        radius=radius if radius is not None else height // 2,
        fill=bg,
        outline=outline,
        width=1 if outline else 0,
    )
    draw.text((x + width / 2, y + height / 2 - 1), value, font=f, fill=fg, anchor="mm")
    return width


def pill_row(
    draw: ImageDraw.ImageDraw,
    xy: tuple[float, float],
    values: Iterable[str],
    fg: str | tuple,
    bg: str | tuple,
    outline: str | tuple | None = None,
    gap: int = 10,
    size: int = 15,
    family: str = "mono",
    max_width: float = 1072,
    height: int = 36,
) -> None:
    x, y = xy
    start_x = x
    for value in values:
        f = font(size, "bold", family)
        width = draw.textlength(value, font=f) + 30
        if x + width > start_x + max_width:
            x = start_x
            y += height + gap
        pill(draw, (x, y), value, fg, bg, outline, size=size, family=family, height=height)
        x += width + gap


def chrome(img: Image.Image, dark: bool = True, accent: str = "#9baaff") -> None:
    d = draw_on(img)
    bg = "#161b22" if dark else "#e9edf2"
    fg = "#8b949e" if dark else "#657080"
    line = "#2b333d" if dark else "#d4dae2"
    d.rectangle((0, 0, W, 52), fill=bg)
    d.line((0, 52, W, 52), fill=line, width=1)
    for x, color in [(26, "#ff5f57"), (48, "#febc2e"), (70, "#28c840")]:
        d.ellipse((x - 6, 20, x + 6, 32), fill=color)
    d.rounded_rectangle((350, 12, 850, 40), radius=14, fill=("#0d1117" if dark else "#f8fafc"), outline=line)
    text(d, (600, 26), "github.com/jusnie", 14, fg, family="mono", anchor="mm")
    text(d, (1138, 26), "README.md", 13, accent, family="mono", anchor="rm")


def footer(
    img: Image.Image,
    fg: str,
    muted: str,
    line: str,
    value: str = "Thanks for stopping by. Always building, always learning.",
    family: str = "sans",
) -> None:
    d = draw_on(img)
    d.line((64, 1510, 1136, 1510), fill=line, width=1)
    text(d, (64, 1540), value, 17, muted, family=family)
    text(d, (1136, 1540), "@jusnie", 16, fg, family="mono", anchor="ra")


def gradient_image(size: tuple[int, int], top: tuple[int, int, int], bottom: tuple[int, int, int], horizontal: bool = False) -> Image.Image:
    w, h = size
    base = Image.new("RGBA", (1, h) if not horizontal else (w, 1))
    d = draw_on(base)
    length = h if not horizontal else w
    for i in range(length):
        t = i / max(1, length - 1)
        color = tuple(round(top[c] * (1 - t) + bottom[c] * t) for c in range(3)) + (255,)
        if horizontal:
            d.point((i, 0), fill=color)
        else:
            d.line((0, i, 1, i), fill=color)
    return base.resize(size)


def paste_rounded(base: Image.Image, source: Image.Image, box: tuple[int, int, int, int], radius: int = 18) -> None:
    x1, y1, x2, y2 = box
    resized = source.convert("RGBA").resize((x2 - x1, y2 - y1), Image.Resampling.LANCZOS)
    mask = Image.new("L", resized.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, resized.width - 1, resized.height - 1), radius=radius, fill=255)
    base.paste(resized, (x1, y1), mask)


def waveform(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int], colors: list[str], bars: int = 48, seed: int = 7) -> None:
    x1, y1, x2, y2 = box
    gap = 5
    bar_w = max(3, (x2 - x1 - gap * (bars - 1)) / bars)
    mid = (y1 + y2) / 2
    for i in range(bars):
        # Deterministic pseudo-random heights; no random state required.
        n = (i * 37 + seed * 19 + (i % 5) * 13) % 31
        amp = 0.18 + 0.82 * (n / 30)
        if i % 9 in (0, 1):
            amp *= 0.55
        half = (y2 - y1) * amp / 2
        x = x1 + i * (bar_w + gap)
        draw.rounded_rectangle((x, mid - half, x + bar_w, mid + half), radius=bar_w / 2, fill=colors[i % len(colors)])


def project_row(
    draw: ImageDraw.ImageDraw,
    y: float,
    name: str,
    description: str,
    meta: str,
    fg: str,
    muted: str,
    line: str,
    accent: str,
    x: float = 64,
    width: float = 1072,
    family: str = "sans",
) -> None:
    draw.line((x, y, x + width, y), fill=line, width=1)
    text(draw, (x, y + 24), name, 25, fg, "bold", family)
    text(draw, (x + 280, y + 27), description, 18, muted, family=family)
    text(draw, (x + width - 50, y + 27), meta, 14, accent, "bold", "mono", anchor="ra")
    text(draw, (x + width, y + 22), "→", 28, accent, anchor="ra")


def save(img: Image.Image, slug: str) -> None:
    img.convert("RGB").save(OUT / f"{slug}.png", optimize=True)


def design_01_github_dark() -> Image.Image:
    img = canvas("#0d1117")
    chrome(img, True, "#9baaff")
    d = draw_on(img)
    banner = Image.open(ASSETS / "profile-banner.png")
    spotlight = Image.open(ASSETS / "derbis-spotlight.png")
    paste_rounded(img, banner, (64, 76, 1136, 432), 18)
    d = draw_on(img)
    text(d, (600, 468), "Hey, I'm Yasuda.Dev", 36, "#f0f3f8", "bold", anchor="mt")
    paragraph(d, (600, 522), "I turn ideas into useful software across music, mobile apps, and the web — learning and improving one project at a time.", 20, "#aab4c3", 900, anchor="center", line_height=30)
    d.line((64, 606, 1136, 606), fill="#27303c", width=1)
    tracked(d, (64, 634), "FEATURED PROJECT", 15, "#9baaff", 2)
    paste_rounded(img, spotlight, (64, 672, 1136, 916), 16)
    d = draw_on(img)
    text(d, (64, 942), "Derbis — a music player built brick by brick with Kotlin for Android.", 21, "#d7dee8")
    x = 64
    for label in ["STARS · LIVE BADGE", "FORKS · LIVE BADGE", "KOTLIN", "ANDROID"]:
        x += pill(d, (x, 988), label, "#c8ceff", "#171e2b", "#35415a", size=14, height=34) + 10
    tracked(d, (64, 1060), "MORE PROJECTS", 15, "#7ee7d4", 2)
    # Two compact project cards.
    for x, title, desc, meta, color in [
        (64, "APEX Fitness Gym", "Workout tracking, nutrition, and training tools.", "ANDROID + iOS", "#9baaff"),
        (612, "SendIt", "A self-hosted file-sharing project.", "SELF-HOSTED", "#7ee7d4"),
    ]:
        d.rounded_rectangle((x, 1096, x + 524, 1248), radius=16, fill="#131a24", outline="#2b3542", width=2)
        d.rectangle((x, 1096, x + 6, 1248), fill=color)
        text(d, (x + 26, 1120), title, 25, "#eef2f7", "bold")
        paragraph(d, (x + 26, 1162), desc, 17, "#9aa7b8", 450, line_height=25)
        text(d, (x + 26, 1214), meta, 13, color, "bold", "mono")
        text(d, (x + 488, 1118), "↗", 26, color, anchor="ra")
    tracked(d, (64, 1290), "LANGUAGES & TECHNOLOGIES", 14, "#8b949e", 1.5)
    pill_row(d, (64, 1324), ["Kotlin", "Swift", "TypeScript", "JavaScript", "Python", "Java", "C++", "Android", "iOS", "Git"], "#c8d0dc", "#161d27", "#303a48", size=14, height=34, max_width=1072)
    d.rounded_rectangle((64, 1418, 1136, 1482), radius=12, fill="#111823", outline="#273244")
    text(d, (88, 1450), "GitHub stats", 18, "#e6edf3", "bold", anchor="lm")
    text(d, (1112, 1450), "followers  ·  stars  ·  forks  ·  public repositories", 15, "#9baaff", family="mono", anchor="rm")
    footer(img, "#c8ceff", "#7f8b9b", "#27303c")
    return img


def design_02_minimal_light() -> Image.Image:
    img = canvas("#fbfcfd")
    chrome(img, False, "#305cde")
    d = draw_on(img)
    ink, muted, line, accent = "#17202b", "#687386", "#dfe4ea", "#305cde"
    tracked(d, (92, 94), "INDEPENDENT DEVELOPER / GITHUB", 13, muted, 1.5)
    d.rounded_rectangle((92, 142, 156, 206), radius=14, fill=ink)
    text(d, (124, 174), "YD", 24, "#ffffff", "bold", "mono", anchor="mm")
    text(d, (182, 137), "Yasuda.Dev", 54, ink, "bold")
    text(d, (184, 207), "Developer and creator. I build useful things for music, mobile, and the web.", 20, muted)
    text(d, (1108, 156), "BUILD / LEARN / REPEAT", 13, accent, "bold", "mono", anchor="ra")
    d.line((92, 278, 1108, 278), fill=line, width=2)
    tracked(d, (92, 316), "01 / ABOUT", 13, accent, 1.5)
    paragraph(d, (92, 356), "I'm a developer who enjoys turning ideas into useful software. My work moves between music experiences, mobile apps, and digital tools — one project and one lesson at a time.", 25, ink, 690, line_height=39)
    text(d, (908, 356), "GITHUB PROFILE", 12, muted, "bold", "mono")
    text(d, (908, 382), "@jusnie", 20, ink, "bold")
    text(d, (908, 432), "FOCUS", 12, muted, "bold", "mono")
    text(d, (908, 458), "Music · Mobile · Web", 18, ink)
    d.line((92, 526, 1108, 526), fill=line, width=1)
    tracked(d, (92, 562), "02 / FEATURED PROJECT", 13, accent, 1.5)
    text(d, (92, 606), "Derbis", 78, ink, "bold")
    text(d, (94, 704), "A music player built brick by brick.", 27, muted)
    pill(d, (94, 758), "KOTLIN", ink, "#eef1f5", size=13, height=32, radius=4)
    pill(d, (200, 758), "ANDROID", ink, "#eef1f5", size=13, height=32, radius=4)
    text(d, (1108, 650), "View project  ↗", 20, accent, "bold", anchor="ra")
    text(d, (1108, 762), "github.com/jusnie/Derbis", 15, muted, family="mono", anchor="ra")
    d.line((92, 830, 1108, 830), fill=ink, width=2)
    tracked(d, (92, 862), "03 / SELECTED PROJECTS", 13, accent, 1.5)
    project_row(d, 900, "APEX Fitness Gym", "Training, nutrition, and workout tools.", "MOBILE", ink, muted, line, accent, 92, 1016)
    project_row(d, 1000, "SendIt", "Self-hosted file sharing, simply.", "WEB", ink, muted, line, accent, 92, 1016)
    project_row(d, 1100, "More on GitHub", "Experiments, tools, and works in progress.", "68 REPOS", ink, muted, line, accent, 92, 1016)
    tracked(d, (92, 1230), "04 / TOOLBOX", 13, accent, 1.5)
    paragraph(d, (92, 1272), "Kotlin   Swift   TypeScript   JavaScript   Python   Java   C++\nAndroid   iOS   Git   GitHub   HTML   CSS   Shell", 20, ink, 1016, family="mono", line_height=38)
    d.line((92, 1370, 1108, 1370), fill=line, width=1)
    text(d, (92, 1404), "GitHub", 18, ink, "bold")
    text(d, (200, 1404), "Followers  ·  Stars  ·  Forks  ·  Stats", 17, muted)
    text(d, (1108, 1404), "Let's connect  ↗", 18, accent, "bold", anchor="ra")
    text(d, (92, 1450), "Instagram   /   Pinterest   /   Stack Overflow   /   TikTok   /   Email", 15, muted)
    footer(img, ink, muted, line, "Designed for useful software, curious ideas, and continuous learning.")
    return img


def design_03_terminal_green() -> Image.Image:
    img = canvas("#050807")
    chrome(img, True, "#7cff6b")
    d = draw_on(img)
    green, dim, panel, line = "#7cff6b", "#6f8b70", "#0a110c", "#1d3521"
    # Subtle scanlines.
    for y in range(54, H, 5):
        d.line((0, y, W, y), fill=(80, 255, 110, 7), width=1)
    d.rounded_rectangle((64, 82, 1136, 502), radius=14, fill=panel, outline=line, width=2)
    d.rounded_rectangle((64, 82, 1136, 126), radius=14, fill="#101a12")
    d.rectangle((64, 110, 1136, 126), fill="#101a12")
    for x, c in [(88, "#ff5f57"), (112, "#febc2e"), (136, "#28c840")]:
        d.ellipse((x - 6, 98, x + 6, 110), fill=c)
    text(d, (600, 104), "yasuda@github: ~", 14, dim, family="mono", anchor="mm")
    text(d, (92, 150), "$ whoami", 20, dim, family="mono")
    text(d, (92, 190), "yasuda.dev", 54, green, "bold", "mono")
    text(d, (92, 274), "$ cat focus.txt", 20, dim, family="mono")
    text(d, (92, 314), "music experiences / mobile apps / digital tools", 23, "#d7ffd2", family="mono")
    text(d, (92, 374), "$ ./currently-building", 20, dim, family="mono")
    text(d, (92, 414), "Derbis — Kotlin for Android", 25, green, "bold", "mono")
    d.rectangle((94, 462, 112, 480), fill=green)
    tracked(d, (64, 546), "~/PROJECTS", 15, green, 2)
    projects = [
        (592, "./Derbis", "music player / Kotlin / Android", "01"),
        (732, "./apex-app", "fitness + nutrition / Android + iOS", "02"),
        (872, "./SendIt", "self-hosted file sharing", "03"),
    ]
    for y, command, desc, num in projects:
        d.rounded_rectangle((64, y, 1136, y + 112), radius=8, fill="#08100a", outline=line)
        text(d, (88, y + 20), num, 15, dim, family="mono")
        text(d, (140, y + 17), command, 25, green, "bold", "mono")
        text(d, (140, y + 62), desc, 18, "#a5b9a7", family="mono")
        text(d, (1108, y + 38), "OPEN ↗", 15, green, "bold", "mono", anchor="ra")
    tracked(d, (64, 1030), "~/STACK", 15, green, 2)
    d.rounded_rectangle((64, 1066, 1136, 1238), radius=8, fill=panel, outline=line)
    text(d, (88, 1092), "languages", 16, dim, family="mono")
    paragraph(d, (250, 1088), "[Kotlin] [Swift] [TypeScript] [JavaScript]\n[Python] [Java] [C++] [HTML] [CSS] [Shell]", 18, "#d7ffd2", 830, family="mono", line_height=36)
    text(d, (88, 1180), "platforms", 16, dim, family="mono")
    text(d, (250, 1178), "[Android] [iOS] [Git] [GitHub] [Self-hosted]", 18, "#d7ffd2", family="mono")
    d.rounded_rectangle((64, 1276, 1136, 1458), radius=8, fill=panel, outline=line)
    text(d, (88, 1302), "$ github stats --short", 18, dim, family="mono")
    for x, number, label in [(100, "68", "PUBLIC REPOS"), (450, "7", "DERBIS STARS"), (800, "2", "FOLLOWERS")]:
        text(d, (x, 1350), number, 44, green, "bold", "mono")
        text(d, (x, 1410), label, 13, dim, "bold", "mono")
    footer(img, green, dim, line, "$ echo 'Thanks for stopping by — always building, always learning.'_", "mono")
    return img


def design_04_gradient_glass() -> Image.Image:
    img = gradient_image((W, H), (14, 12, 35), (38, 18, 68), horizontal=True)
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = draw_on(glow)
    gd.ellipse((-180, 40, 480, 700), fill=(112, 88, 255, 105))
    gd.ellipse((760, 160, 1370, 770), fill=(255, 92, 178, 75))
    gd.ellipse((280, 980, 1050, 1750), fill=(50, 214, 200, 55))
    glow = glow.filter(ImageFilter.GaussianBlur(100))
    img = Image.alpha_composite(img, glow).convert("RGB")
    chrome(img, True, "#d7c8ff")
    d = draw_on(img)
    white, muted, lavender, mint = "#f7f4ff", "#c0b8d4", "#c9b8ff", "#8ff0df"
    pill(d, (600 - 175, 88), "DEVELOPER · CREATOR · BUILDER", "#e6dcff", (255, 255, 255, 24), (255, 255, 255, 70), size=13, height=36)
    text(d, (600, 158), "Hey, I'm", 42, muted, anchor="mt")
    text(d, (600, 214), "Yasuda.Dev", 72, white, "bold", anchor="mt")
    paragraph(d, (600, 312), "Building music experiences, mobile apps, and useful digital tools.", 22, muted, 850, anchor="center")
    # Main glass card.
    d.rounded_rectangle((64, 408, 1136, 638), radius=28, fill=(255, 255, 255, 22), outline=(255, 255, 255, 65), width=2)
    pill(d, (96, 438), "FEATURED PROJECT", "#e2d7ff", (167, 139, 250, 45), size=12, height=32)
    text(d, (96, 490), "Derbis", 54, white, "bold")
    text(d, (98, 560), "A music player built brick by brick.", 21, muted)
    text(d, (98, 600), "KOTLIN  /  ANDROID", 14, lavender, "bold", "mono")
    waveform(d, (720, 452, 1088, 586), ["#c9b8ff", "#8ff0df", "#f5a8d0"], bars=24, seed=4)
    text(d, (1088, 606), "VIEW PROJECT  ↗", 14, white, "bold", "mono", anchor="ra")
    tracked(d, (64, 678), "MORE PROJECTS", 14, "#d7c8ff", 2)
    for x, title, desc, meta, color in [
        (64, "APEX Fitness Gym", "Workout tracking, nutrition, and training tools.", "ANDROID + iOS", "#c9b8ff"),
        (612, "SendIt", "Self-hosted file sharing without the complexity.", "SELF-HOSTED", "#8ff0df"),
    ]:
        d.rounded_rectangle((x, 716, x + 524, 936), radius=24, fill=(255, 255, 255, 20), outline=(255, 255, 255, 55), width=2)
        d.ellipse((x + 28, 744, x + 76, 792), fill=color)
        text(d, (x + 52, 768), title[0], 22, "#1b1430", "bold", anchor="mm")
        text(d, (x + 96, 742), title, 25, white, "bold")
        paragraph(d, (x + 28, 812), desc, 18, muted, 460, line_height=27)
        text(d, (x + 28, 890), meta, 13, color, "bold", "mono")
        text(d, (x + 488, 744), "↗", 26, color, anchor="ra")
    d.rounded_rectangle((64, 976, 1136, 1138), radius=24, fill=(255, 255, 255, 18), outline=(255, 255, 255, 50), width=2)
    tracked(d, (92, 1002), "LANGUAGES & TECHNOLOGIES", 13, "#d7c8ff", 1.5)
    pill_row(d, (92, 1040), ["Kotlin", "Swift", "TypeScript", "JavaScript", "Python", "Java", "C++", "Android", "iOS", "Git"], "#eee8ff", (255, 255, 255, 22), (255, 255, 255, 45), size=13, height=34, max_width=1010)
    d.rounded_rectangle((64, 1176, 1136, 1458), radius=24, fill=(255, 255, 255, 18), outline=(255, 255, 255, 50), width=2)
    tracked(d, (92, 1204), "GITHUB AT A GLANCE", 13, "#d7c8ff", 1.5)
    for x, number, label, color in [(110, "68", "PUBLIC REPOSITORIES", "#c9b8ff"), (480, "7", "DERBIS STARS", "#f5a8d0"), (850, "2", "FOLLOWERS", "#8ff0df")]:
        text(d, (x, 1260), number, 58, color, "bold")
        text(d, (x, 1336), label, 13, muted, "bold", "mono")
    d.line((92, 1390, 1108, 1390), fill=(255, 255, 255, 45), width=1)
    text(d, (600, 1420), "Instagram   ·   Pinterest   ·   Stack Overflow   ·   TikTok   ·   Email", 16, "#e6dcff", anchor="mt")
    footer(img, "#e6dcff", "#a79fbc", (255, 255, 255, 45), "Thanks for stopping by. Always building, always learning.")
    return img


def design_05_brutalist_pop() -> Image.Image:
    img = canvas("#f4f1e8")
    chrome(img, True, "#ffd23f")
    d = draw_on(img)
    ink, yellow, cyan, pink, purple, paper = "#111111", "#ffd23f", "#55d6e8", "#ff6b9d", "#9b8cff", "#fffdf7"
    # Offset-shadow hero.
    d.rectangle((60, 96, 1164, 396), fill=ink)
    d.rectangle((48, 84, 1152, 384), fill=yellow, outline=ink, width=4)
    tracked(d, (80, 112), "DEVELOPER / CREATOR / BUILDER", 15, ink, 2)
    text(d, (76, 158), "YASUDA.DEV", 82, ink, "bold")
    text(d, (80, 268), "I BUILD IDEAS INTO USEFUL SOFTWARE.", 25, ink, "bold", "mono")
    text(d, (80, 318), "MUSIC  /  MOBILE APPS  /  WEB  /  DIGITAL TOOLS", 16, ink, family="mono")
    d.rectangle((1010, 116, 1118, 224), fill=ink)
    text(d, (1064, 170), "YD", 38, yellow, "bold", "mono", anchor="mm")
    d.rectangle((48, 420, 1152, 484), fill=ink)
    text(d, (76, 452), "HELLO, WORLD! I'M YASUDA — NICE TO MEET YOU.", 20, "#ffffff", "bold", "mono", anchor="lm")
    d.rectangle((1082, 420, 1152, 484), fill=pink, outline=ink, width=3)
    text(d, (1117, 452), "HI!", 20, ink, "bold", "mono", anchor="mm")
    tracked(d, (48, 526), "01 / ABOUT ME", 16, ink, 2)
    paragraph(d, (48, 566), "Developer and creator turning ideas into useful software. I build across music, mobile apps, and the web — learning and improving one project at a time.", 23, ink, 1040, weight="bold", line_height=35)
    tracked(d, (48, 686), "02 / PROJECTS", 16, ink, 2)
    cards = [
        (48, 724, 588, 974, cyan, "01", "DERBIS", "Music player built\nbrick by brick.", "KOTLIN / ANDROID"),
        (612, 724, 1152, 974, pink, "02", "APEX FITNESS", "Workout tracking,\nnutrition + training.", "ANDROID / iOS"),
        (48, 1010, 588, 1230, purple, "03", "SENDIT", "Self-hosted\nfile sharing.", "SELF-HOSTED"),
        (612, 1010, 1152, 1230, paper, "04", "GITHUB STATS", "Followers / stars /\nforks / repositories.", "LIVE BADGES"),
    ]
    for x1, y1, x2, y2, color, num, title, desc, meta in cards:
        d.rectangle((x1 + 10, y1 + 10, x2 + 10, y2 + 10), fill=ink)
        d.rectangle((x1, y1, x2, y2), fill=color, outline=ink, width=4)
        text(d, (x1 + 22, y1 + 18), num, 16, ink, "bold", "mono")
        text(d, (x2 - 22, y1 + 14), "↗", 30, ink, "bold", anchor="ra")
        title_size = 34 if len(title) < 12 else 29
        text(d, (x1 + 22, y1 + 58), title, title_size, ink, "bold")
        paragraph(d, (x1 + 22, y1 + 112), desc, 19, ink, x2 - x1 - 44, family="mono", line_height=28)
        text(d, (x1 + 22, y2 - 40), meta, 13, ink, "bold", "mono")
    d.rectangle((48, 1274, 1152, 1438), fill=ink)
    tracked(d, (76, 1300), "03 / TOOLBOX", 15, yellow, 2)
    pill_row(d, (76, 1340), ["KOTLIN", "SWIFT", "TYPESCRIPT", "JAVASCRIPT", "PYTHON", "JAVA", "C++", "ANDROID", "iOS", "GIT"], ink, yellow, None, gap=8, size=13, max_width=1040, height=34)
    # Square pills for the brutalist toolbox.
    text(d, (48, 1470), "INSTAGRAM  /  PINTEREST  /  STACK OVERFLOW  /  TIKTOK  /  EMAIL", 14, ink, "bold", "mono")
    footer(img, ink, ink, ink, "THANKS FOR STOPPING BY. ALWAYS BUILDING. ALWAYS LEARNING.", "mono")
    return img


def design_06_editorial_serif() -> Image.Image:
    img = canvas("#f7f2e8")
    chrome(img, False, "#a44632")
    d = draw_on(img)
    ink, green, rust, muted, line = "#20241f", "#183c34", "#b55236", "#6f7168", "#c9c2b4"
    tracked(d, (64, 88), "THE DEVELOPER INDEX", 14, green, 2.5, family="serif")
    text(d, (1136, 88), "VOL. 01  /  2026", 13, rust, "bold", "mono", anchor="ra")
    d.line((64, 126, 1136, 126), fill=green, width=2)
    text(d, (60, 160), "Yasuda.Dev", 100, green, "bold", "serif")
    text(d, (66, 286), "Developer, creator, and builder of useful digital things.", 27, rust, family="serif")
    text(d, (1136, 292), "ON GITHUB", 13, muted, "bold", "mono", anchor="ra")
    d.line((64, 352, 1136, 352), fill=line, width=1)
    # Two-column introduction.
    text(d, (64, 390), "About the builder", 34, green, "bold", "serif")
    paragraph(d, (64, 446), "I'm a developer and creator who enjoys turning ideas into useful software. My work spans music, mobile apps, and the web — always learning, always improving, one project at a time.", 20, ink, 500, family="serif", line_height=32)
    d.line((612, 390, 612, 622), fill=line, width=1)
    tracked(d, (664, 392), "FEATURED PROJECT", 13, rust, 1.5)
    text(d, (664, 430), "Derbis", 54, green, "bold", "serif")
    paragraph(d, (664, 500), "A music player built brick by brick with Kotlin for Android.", 21, ink, 460, family="serif", line_height=32)
    text(d, (664, 586), "Read the project story  ↗", 17, rust, "bold", "serif")
    d.line((64, 660, 1136, 660), fill=green, width=2)
    text(d, (64, 696), "Project index", 36, green, "bold", "serif")
    text(d, (1136, 708), "SELECTED WORK / 2026", 12, muted, "bold", "mono", anchor="ra")
    rows = [
        (770, "01", "Derbis", "Music experiences", "Kotlin / Android"),
        (880, "02", "APEX Fitness Gym", "Training and nutrition", "Android / iOS"),
        (990, "03", "SendIt", "Self-hosted file sharing", "Self-hosted"),
    ]
    for y, num, name, desc, meta in rows:
        d.line((64, y - 20, 1136, y - 20), fill=line, width=1)
        text(d, (64, y), num, 18, rust, "bold", "mono")
        text(d, (140, y - 8), name, 30, green, "bold", "serif")
        text(d, (600, y + 2), desc, 19, ink, family="serif")
        text(d, (1136, y + 4), meta, 13, muted, family="mono", anchor="ra")
    d.line((64, 1080, 1136, 1080), fill=line, width=1)
    text(d, (64, 1118), "Languages & tools", 32, green, "bold", "serif")
    paragraph(d, (64, 1170), "Kotlin · Swift · TypeScript · JavaScript · Python · Java · C++\nAndroid · iOS · Git · GitHub · HTML · CSS · Shell", 19, ink, 1072, family="serif", line_height=36)
    d.line((64, 1260, 1136, 1260), fill=line, width=1)
    tracked(d, (64, 1294), "ELSEWHERE", 13, rust, 2)
    text(d, (64, 1334), "Instagram   ·   Pinterest   ·   Stack Overflow   ·   TikTok   ·   Email", 18, green, family="serif")
    text(d, (64, 1380), "GitHub stats and project badges are rendered live in the README.", 15, muted, family="serif")
    text(d, (600, 1440), "“Always building, always learning.”", 30, rust, "bold", "serif", anchor="mt")
    footer(img, green, muted, line, "The Developer Index  /  Thanks for stopping by.", "serif")
    return img


def design_07_mobile_first() -> Image.Image:
    img = canvas("#e9edf3")
    chrome(img, False, "#536dfe")
    d = draw_on(img)
    ink, muted, accent, mint, line = "#182230", "#6c7888", "#536dfe", "#20b486", "#e3e8ef"
    # Soft shadow and central single-column card.
    d.rounded_rectangle((202, 92, 1022, 1550), radius=42, fill=(23, 34, 48, 18))
    d.rounded_rectangle((190, 80, 1010, 1538), radius=42, fill="#ffffff", outline="#dfe5ec", width=2)
    d.rounded_rectangle((552, 122, 648, 218), radius=26, fill=accent)
    d.ellipse((578, 140, 622, 184), fill=mint)
    text(d, (600, 170), "YD", 28, "#ffffff", "bold", "mono", anchor="mm")
    text(d, (600, 250), "Yasuda.Dev", 46, ink, "bold", anchor="mt")
    text(d, (600, 312), "@jusnie  ·  GitHub", 17, muted, family="mono", anchor="mt")
    paragraph(d, (600, 360), "I build music experiences, mobile apps, and useful digital tools.", 21, muted, 650, anchor="center", line_height=32)
    d.rounded_rectangle((282, 452, 586, 510), radius=29, fill=ink)
    text(d, (434, 481), "View Derbis  ↗", 18, "#ffffff", "bold", anchor="mm")
    d.rounded_rectangle((614, 452, 918, 510), radius=29, fill="#ffffff", outline=line, width=2)
    text(d, (766, 481), "All projects", 18, ink, "bold", anchor="mm")
    tracked(d, (250, 556), "FEATURED", 13, accent, 1.5)
    d.rounded_rectangle((250, 592, 950, 788), radius=26, fill="#f3f5ff", outline="#dfe4ff", width=2)
    d.rounded_rectangle((278, 624, 378, 724), radius=24, fill=accent)
    waveform(d, (296, 652, 360, 696), ["#ffffff", "#b9c4ff"], bars=5, seed=2)
    text(d, (404, 622), "Derbis", 32, ink, "bold")
    paragraph(d, (404, 672), "A music player built brick by brick.", 18, muted, 400, line_height=27)
    pill(d, (404, 730), "KOTLIN", accent, "#e4e8ff", size=12, height=30)
    pill(d, (510, 730), "ANDROID", mint, "#e2f6ef", size=12, height=30)
    text(d, (916, 624), "↗", 28, accent, anchor="ra")
    tracked(d, (250, 830), "MORE PROJECTS", 13, accent, 1.5)
    for y, title, desc, meta, color, letter in [
        (866, "APEX Fitness Gym", "Workout tracking, nutrition, and training tools.", "ANDROID + iOS", "#8b5cf6", "A"),
        (1036, "SendIt", "A self-hosted file-sharing project.", "SELF-HOSTED", mint, "S"),
    ]:
        d.rounded_rectangle((250, y, 950, y + 142), radius=24, fill="#fafbfc", outline=line, width=2)
        d.rounded_rectangle((274, y + 27, 360, y + 113), radius=20, fill=color)
        text(d, (317, y + 70), letter, 30, "#ffffff", "bold", anchor="mm")
        text(d, (386, y + 24), title, 25, ink, "bold")
        paragraph(d, (386, y + 64), desc, 16, muted, 440, line_height=23)
        text(d, (386, y + 108), meta, 12, color, "bold", "mono")
        text(d, (916, y + 26), "↗", 25, color, anchor="ra")
    tracked(d, (250, 1220), "TOOLBOX", 13, accent, 1.5)
    pill_row(d, (250, 1256), ["Kotlin", "Swift", "TypeScript", "JavaScript", "Python", "Android", "iOS", "Git"], ink, "#f0f2f5", "#e1e6ec", gap=8, size=13, max_width=700, height=34)
    d.line((250, 1370, 950, 1370), fill=line, width=1)
    text(d, (600, 1400), "FIND ME ONLINE", 12, muted, "bold", "mono", anchor="mt")
    labels = ["IG", "PIN", "SO", "TT", "@"]
    for i, label in enumerate(labels):
        x = 380 + i * 110
        d.ellipse((x - 28, 1440, x + 28, 1496), fill="#f0f2f5", outline=line)
        text(d, (x, 1468), label, 13, ink, "bold", "mono", anchor="mm")
    text(d, (600, 1520), "Always building, always learning.", 15, muted, anchor="mt")
    return img


def design_08_derbis_studio() -> Image.Image:
    img = canvas("#0b0b10")
    chrome(img, True, "#ff6b81")
    d = draw_on(img)
    white, muted, coral, peach, lavender, line = "#f5f2f7", "#9b96a8", "#ff6b81", "#ffb86b", "#b9a7ff", "#292532"
    tracked(d, (64, 88), "YASUDA.DEV PRESENTS", 14, coral, 2)
    text(d, (1136, 88), "NOW BUILDING / 01", 13, peach, "bold", "mono", anchor="ra")
    text(d, (58, 136), "DERBIS", 124, white, "bold")
    text(d, (66, 282), "MUSIC PLAYER  /  KOTLIN  /  ANDROID", 18, lavender, "bold", "mono")
    text(d, (1136, 278), "BUILT BRICK BY BRICK", 14, muted, "bold", "mono", anchor="ra")
    waveform(d, (64, 352, 1136, 504), [coral, peach, lavender], bars=58, seed=11)
    d.line((64, 544, 1136, 544), fill=line, width=1)
    text(d, (64, 578), "Hey, I'm Yasuda.Dev.", 40, white, "bold")
    paragraph(d, (64, 638), "Developer and creator building across music, mobile apps, and the web. Derbis is my main project — a music player made with Kotlin for Android.", 21, muted, 1030, line_height=32)
    spotlight = Image.open(ASSETS / "derbis-spotlight.png")
    paste_rounded(img, spotlight, (64, 742, 1136, 986), 16)
    d = draw_on(img)
    tracked(d, (64, 1024), "MORE TRACKS / PROJECTS", 14, coral, 2)
    for y, num, title, desc, meta, color in [
        (1064, "02", "APEX Fitness Gym", "Workout tracking, nutrition, and training tools.", "ANDROID + iOS", peach),
        (1178, "03", "SendIt", "A self-hosted file-sharing project.", "SELF-HOSTED", lavender),
    ]:
        d.rounded_rectangle((64, y, 1136, y + 92), radius=12, fill="#121017", outline=line)
        text(d, (88, y + 24), num, 16, color, "bold", "mono")
        text(d, (148, y + 18), title, 25, white, "bold")
        text(d, (520, y + 24), desc, 17, muted)
        text(d, (1108, y + 26), meta, 13, color, "bold", "mono", anchor="ra")
        text(d, (1108, y + 58), "OPEN ↗", 12, muted, "bold", "mono", anchor="ra")
    tracked(d, (64, 1310), "THE TOOLBOX", 13, peach, 2)
    pill_row(d, (64, 1346), ["Kotlin", "Swift", "TypeScript", "JavaScript", "Python", "Java", "C++", "Android", "iOS", "Git"], "#e9e2f2", "#17141d", "#35303e", size=13, height=34, max_width=1072)
    text(d, (64, 1430), "GITHUB STATS  /  FOLLOWERS  /  STARS  /  FORKS", 14, lavender, "bold", "mono")
    text(d, (1136, 1430), "INSTAGRAM  ·  PINTEREST  ·  TIKTOK  ·  EMAIL", 13, muted, family="mono", anchor="ra")
    footer(img, coral, muted, line, "Thanks for stopping by. Keep building. Keep learning.", "mono")
    return img


DESIGNS = [
    ("01-github-dark", "GitHub Dark", "Native dark UI · animated-art friendly", design_01_github_dark),
    ("02-minimal-light", "Minimal Light", "Quiet typography · generous whitespace", design_02_minimal_light),
    ("03-terminal-green", "Terminal Green", "Monospace · command-line personality", design_03_terminal_green),
    ("04-gradient-glass", "Gradient Glass", "Soft glow · translucent project cards", design_04_gradient_glass),
    ("05-brutalist-pop", "Brutalist Pop", "Bold blocks · thick borders · bright color", design_05_brutalist_pop),
    ("06-editorial-serif", "Editorial Serif", "Magazine layout · warm editorial palette", design_06_editorial_serif),
    ("07-mobile-first", "Mobile First", "Single column · app-store project cards", design_07_mobile_first),
    ("08-derbis-studio", "Derbis Studio", "Music-led · waveform · project tracklist", design_08_derbis_studio),
]


def make_contact_sheet() -> None:
    sheet_w, sheet_h = 2400, 2050
    sheet = Image.new("RGB", (sheet_w, sheet_h), "#11151c")
    d = draw_on(sheet)
    text(d, (48, 38), "Yasuda.Dev — README design previews", 42, "#f3f5f8", "bold")
    text(d, (48, 96), "8 distinct directions · real profile content · choose one for the final README", 20, "#98a2b3")
    text(d, (2352, 52), "01 — 08", 18, "#9baaff", "bold", "mono", anchor="ra")
    thumb_w, thumb_h = 558, 744
    gap_x, gap_y = 24, 30
    start_x, start_y = 48, 158
    label_h = 74
    for i, (slug, name, desc, _) in enumerate(DESIGNS):
        row, col = divmod(i, 4)
        x = start_x + col * (thumb_w + gap_x)
        y = start_y + row * (thumb_h + label_h + gap_y)
        preview = Image.open(OUT / f"{slug}.png").convert("RGBA").resize((thumb_w, thumb_h), Image.Resampling.LANCZOS)
        mask = Image.new("L", (thumb_w, thumb_h), 0)
        ImageDraw.Draw(mask).rounded_rectangle((0, 0, thumb_w - 1, thumb_h - 1), radius=14, fill=255)
        sheet.paste(preview, (x, y), mask)
        d.rounded_rectangle((x, y, x + thumb_w, y + thumb_h), radius=14, outline="#303744", width=2)
        text(d, (x, y + thumb_h + 16), f"{i + 1:02d}  {name}", 23, "#f3f5f8", "bold")
        text(d, (x, y + thumb_h + 48), desc, 14, "#98a2b3")
    sheet.convert("RGB").save(ROOT / "contact-sheet.png", optimize=True)
    sheet.convert("RGB").resize((1800, 1538), Image.Resampling.LANCZOS).save(ROOT / "contact-sheet.jpg", quality=92, optimize=True)


def make_headers() -> None:
    """Export reusable hero artwork cropped from each full-page concept."""
    # Option 01 intentionally keeps the existing animated GIF in its README draft.
    Image.open(ASSETS / "profile-banner.png").convert("RGB").save(HEADERS / "01-github-dark.png", optimize=True)
    crops = {
        "02-minimal-light": (70, 82, 1130, 292),
        "03-terminal-green": (64, 82, 1136, 502),
        "04-gradient-glass": (0, 52, 1200, 400),
        "05-brutalist-pop": (36, 72, 1164, 496),
        "06-editorial-serif": (48, 76, 1152, 364),
        "07-mobile-first": (190, 80, 1010, 530),
        "08-derbis-studio": (48, 76, 1152, 520),
    }
    for slug, crop in crops.items():
        img = Image.open(OUT / f"{slug}.png").convert("RGB").crop(crop)
        # Keep headers reasonably sized while preserving the full hero composition.
        target_w = 1100
        target_h = round(img.height * target_w / img.width)
        img = img.resize((target_w, target_h), Image.Resampling.LANCZOS)
        img.save(HEADERS / f"{slug}.png", optimize=True)


def main() -> None:
    for slug, _, _, renderer in DESIGNS:
        print(f"Rendering {slug}…")
        save(renderer(), slug)
    make_headers()
    make_contact_sheet()
    print(f"Done: {len(DESIGNS)} previews in {OUT}")


if __name__ == "__main__":
    main()
