#!/usr/bin/env python3
"""Render designs 09–16 with real public commits and animated snakes."""
from __future__ import annotations

import datetime as dt
import html
import json
import math
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from render_previews import (
    ASSETS, HEADERS, OUT, ROOT, W, H, canvas, chrome, draw_on, font,
    gradient_image, paragraph, pill, pill_row, text, tracked, footer,
)

DATA = json.loads((ROOT / "data" / "public-activity.json").read_text())
SNAKE_OUT = ROOT / "snake"
SNAKE_OUT.mkdir(exist_ok=True)
OPTIONS = ROOT / "options"
OPTIONS.mkdir(exist_ok=True)

THEMES = [
    {
        "slug": "09-neon-pulse", "name": "Neon Pulse", "number": "09",
        "description": "Nokia-style LCD pixel snake, monochrome dot-matrix commits",
        "bg": "#070b0d", "panel": "#0d1415", "panel_alt": "#111d1b", "text": "#ecf8f1",
        "muted": "#84a498", "line": "#1d3829", "accent": "#b6ff5c", "accent2": "#55e6c1",
        "levels": ["#a9bd68", "#97ac5c", "#82994d", "#6c843f", "#566d32"],
        "snake": ["#26330f", "#26330f"], "dark": True, "family": "mono", "hero_family": "sans",
        "nokia": True, "lcd": "#a9bd68", "lcd_dark": "#26330f",
        "align": "left", "commit_style": "terminal", "decor": "neon", "radius": 0,
        "eyebrow": "09 / NEON PULSE · PUBLIC COMMIT LOG", "hero": "Yasuda.Dev",
        "tagline": "Code, commits, and continuous momentum.",
        "commit_heading": "~/recent-commits", "snake_heading": "~/contribution-snake",
    },
    {
        "slug": "10-ocean-breeze", "name": "Ocean Breeze", "number": "10",
        "description": "Airy aqua layers, soft cards, refreshing blue snake",
        "bg": "#eef8fa", "bg2": "#dceff5", "panel": "#f9fdfe", "panel_alt": "#e7f4f7",
        "text": "#12333f", "muted": "#62818c", "line": "#c7dfe5", "accent": "#247fae", "accent2": "#ff7a59",
        "levels": ["#e4eff1", "#cfe5eb", "#a9d4e2", "#64aec9", "#247fae"],
        "snake": ["#ff7a59", "#ffb86b"], "dark": False, "family": "sans", "hero_family": "sans",
        "align": "center", "commit_style": "cards", "decor": "ocean", "radius": 24,
        "eyebrow": "10 / OCEAN BREEZE · BUILD LOG", "hero": "Yasuda.Dev",
        "tagline": "Small commits. Steady current. Useful software.",
        "commit_heading": "Recent commit ripples", "snake_heading": "A year of forward motion",
    },
    {
        "slug": "11-synthwave-sunset", "name": "Synthwave Sunset", "number": "11",
        "description": "Retro sun, neon grid, hot pink and electric yellow",
        "bg": "#160d2b", "bg2": "#3b154d", "panel": "#1c1233", "panel_alt": "#2a1745",
        "text": "#fff4fb", "muted": "#c0a3cb", "line": "#59316d", "accent": "#ff5ca8", "accent2": "#ffe66d",
        "levels": ["#21152f", "#3b1b4e", "#642364", "#a62c7d", "#ff5ca8"],
        "snake": ["#ffe66d", "#ff5ca8"], "dark": True, "family": "mono", "hero_family": "sans",
        "align": "center", "commit_style": "neon", "decor": "synthwave", "radius": 8,
        "eyebrow": "11 / SYNTHWAVE SUNSET · 2026", "hero": "YASUDA.DEV",
        "tagline": "Building through the night. One commit at a time.",
        "commit_heading": "NEON COMMIT LOG", "snake_heading": "CONTRIBUTION HIGHWAY",
    },
    {
        "slug": "12-blueprint-mono", "name": "Blueprint Mono", "number": "12",
        "description": "Technical drawing, precise annotations, monochrome cyan",
        "bg": "#102f4b", "panel": "#12364f", "panel_alt": "#173e59", "text": "#eef8fc",
        "muted": "#9dbbca", "line": "#31566d", "accent": "#7bdff2", "accent2": "#ffd23f",
        "levels": ["#12344e", "#174a68", "#1d637f", "#2b87a5", "#55c1d8"],
        "snake": ["#ffd23f", "#fff4c2"], "dark": True, "family": "mono", "hero_family": "mono",
        "align": "left", "commit_style": "blueprint", "decor": "blueprint", "radius": 0,
        "eyebrow": "12 / BLUEPRINT MONO · BUILD SPEC 001", "hero": "YASUDA.DEV",
        "tagline": "Plan carefully. Ship continuously.",
        "commit_heading": "01 / COMMIT SPECIFICATION", "snake_heading": "02 / ACTIVITY TOPOLOGY",
    },
    {
        "slug": "13-pixel-arcade", "name": "Pixel Arcade", "number": "13",
        "description": "Arcade cabinets, pixel commits, high-score energy",
        "bg": "#0c0c12", "panel": "#14141d", "panel_alt": "#1c1c28", "text": "#f7f4e8",
        "muted": "#9b98a8", "line": "#35333f", "accent": "#ffd23f", "accent2": "#55d6e8",
        "levels": ["#1b1a14", "#393219", "#65551d", "#9c7f24", "#ffd23f"],
        "snake": ["#55d6e8", "#ff6b9d", "#ffd23f"], "dark": True, "family": "mono", "hero_family": "mono",
        "align": "left", "commit_style": "pixel", "decor": "pixel", "radius": 0,
        "eyebrow": "13 / PIXEL ARCADE · PLAYER 01", "hero": "YASUDA.DEV",
        "tagline": "Press start. Ship commits. Collect new skills.",
        "commit_heading": "HIGH-SCORE COMMITS", "snake_heading": "CONTRIBUTION QUEST",
    },
    {
        "slug": "14-botanical-log", "name": "Botanical Log", "number": "14",
        "description": "Warm journal pages, botanical details, steady growth",
        "bg": "#f4f1e6", "panel": "#fbf9f1", "panel_alt": "#e9efdf", "text": "#24382b",
        "muted": "#70806d", "line": "#ccd5bd", "accent": "#3f7d4d", "accent2": "#d66b45",
        "levels": ["#e8ecdf", "#d5e2c8", "#b4d09f", "#7fac6c", "#3f7d4d"],
        "snake": ["#d66b45", "#f2a65a"], "dark": False, "family": "serif", "hero_family": "serif",
        "align": "left", "commit_style": "journal", "decor": "botanical", "radius": 18,
        "eyebrow": "14 / BOTANICAL LOG · FIELD NOTES", "hero": "Yasuda.Dev",
        "tagline": "Ideas planted, projects grown, progress recorded.",
        "commit_heading": "Latest field notes", "snake_heading": "The year in growth",
    },
    {
        "slug": "15-space-mission", "name": "Space Mission", "number": "15",
        "description": "Star field, orbital paths, calm cosmic purple",
        "bg": "#080d1c", "bg2": "#111d38", "panel": "#10182b", "panel_alt": "#162139",
        "text": "#eef2ff", "muted": "#93a2bf", "line": "#293854", "accent": "#c9a7ff", "accent2": "#7bdff2",
        "levels": ["#111a2c", "#1a2b45", "#274b67", "#3d6f89", "#7bdff2"],
        "snake": ["#c9a7ff", "#ff9ecb"], "dark": True, "family": "sans", "hero_family": "sans",
        "align": "center", "commit_style": "mission", "decor": "space", "radius": 26,
        "eyebrow": "15 / SPACE MISSION · FLIGHT LOG", "hero": "Yasuda.Dev",
        "tagline": "Exploring ideas across music, mobile, and the web.",
        "commit_heading": "Mission log · recent commits", "snake_heading": "One year in orbit",
    },
    {
        "slug": "16-candy-pastel", "name": "Candy Pastel", "number": "16",
        "description": "Soft pastel cards, playful color, rainbow snake",
        "bg": "#f7f1f8", "bg2": "#ece8fa", "panel": "#fffdfe", "panel_alt": "#f3eaf7",
        "text": "#3c2d4a", "muted": "#887792", "line": "#e0d3e7", "accent": "#9b7bd4", "accent2": "#ff6b9d",
        "levels": ["#f0eaf3", "#e5d8ee", "#d3bce5", "#b495d2", "#8f68bd"],
        "snake": ["#ff6b9d", "#ffb86b", "#ffe66d", "#7ee7d4", "#9baaff"],
        "dark": False, "family": "sans", "hero_family": "sans", "align": "center",
        "commit_style": "candy", "decor": "candy", "radius": 28,
        "eyebrow": "16 / CANDY PASTEL · HAPPY COMMITS", "hero": "Yasuda.Dev",
        "tagline": "Serious about building. Playful about the process.",
        "commit_heading": "Fresh from the commit jar", "snake_heading": "A colorful year of showing up",
    },
]


def rgb(value: str) -> tuple[int, int, int]:
    value = value.lstrip("#")
    return tuple(int(value[i:i+2], 16) for i in (0, 2, 4))


def mix(a: str, b: str, t: float) -> tuple[int, int, int]:
    aa, bb = rgb(a), rgb(b)
    return tuple(round(aa[i] * (1 - t) + bb[i] * t) for i in range(3))


@lru_cache(maxsize=None)
def pixel_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    name = "Silkscreen-Bold.ttf" if bold else "Silkscreen-Regular.ttf"
    return ImageFont.truetype(str(ASSETS / "fonts" / name), size)


def pixel_text(draw: ImageDraw.ImageDraw, xy: tuple[float, float], value: str, size: int,
               fill: str | tuple, bold: bool = False, anchor: str | None = None) -> None:
    draw.text(xy, value, font=pixel_font(size, bold), fill=fill, anchor=anchor)


def grid_theme(theme: dict) -> dict:
    """Return high-contrast colors for the contribution-grid surface."""
    if not theme.get("nokia"):
        return theme
    themed = dict(theme)
    themed.update({
        "panel": theme["lcd"], "text": theme["lcd_dark"], "muted": theme["lcd_dark"],
        "accent": theme["lcd_dark"], "accent2": theme["lcd_dark"], "line": theme["lcd_dark"],
    })
    return themed


def ellipsize(draw: ImageDraw.ImageDraw, value: str, size: int, max_width: float, weight: str = "regular", family: str = "sans") -> str:
    f = font(size, weight, family)
    if draw.textlength(value, font=f) <= max_width:
        return value
    lo, hi = 0, len(value)
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if draw.textlength(value[:mid] + "…", font=f) <= max_width:
            lo = mid
        else:
            hi = mid - 1
    return value[:lo].rstrip() + "…"


def base_image(theme: dict) -> Image.Image:
    if theme.get("bg2"):
        img = gradient_image((W, H), rgb(theme["bg"]), rgb(theme["bg2"]), horizontal=True).convert("RGB")
    else:
        img = canvas(theme["bg"])
    decorate(img, theme)
    chrome(img, theme["dark"], theme["accent"])
    return img


def decorate(img: Image.Image, theme: dict) -> None:
    d = draw_on(img)
    kind = theme["decor"]
    if kind == "blueprint":
        for x in range(0, W, 40):
            d.line((x, 52, x, H), fill=(123, 223, 242, 15), width=1)
        for y in range(52, H, 40):
            d.line((0, y, W, y), fill=(123, 223, 242, 15), width=1)
        for x, y, r in [(1030, 170, 90), (1030, 170, 54), (110, 1320, 46)]:
            d.ellipse((x-r, y-r, x+r, y+r), outline=(123, 223, 242, 45), width=2)
            d.line((x-r-14, y, x+r+14, y), fill=(123, 223, 242, 45), width=1)
            d.line((x, y-r-14, x, y+r+14), fill=(123, 223, 242, 45), width=1)
    elif kind == "space":
        for i in range(115):
            x = (i * 83 + 47) % W
            y = 60 + (i * 137 + 31) % 1450
            r = 1 + (i % 3 == 0)
            d.ellipse((x-r, y-r, x+r, y+r), fill=(220, 230, 255, 80 + i % 100))
        d.ellipse((950, 105, 1090, 245), fill=(201, 167, 255, 35), outline=(201, 167, 255, 90), width=2)
        d.ellipse((920, 157, 1120, 195), outline=(123, 223, 242, 100), width=3)
    elif kind == "pixel":
        for i in range(12):
            x = 760 + (i % 4) * 36
            y = 100 + (i // 4) * 42
            color = theme["accent"] if i % 3 else theme["accent2"]
            d.rectangle((x, y, x+24, y+24), fill=color)
        for x in range(0, W, 24):
            d.rectangle((x, 1470, x+12, 1482), fill=(255, 210, 63, 25))
    elif kind == "botanical":
        d.line((1000, 330, 1080, 90), fill=(63, 125, 77, 90), width=4)
        for i in range(7):
            x = 1010 + i * 10
            y = 290 - i * 30
            side = -1 if i % 2 else 1
            d.polygon([(x, y), (x+side*58, y-24), (x+side*42, y+16)], fill=(63, 125, 77, 45 + i*5))
    elif kind == "synthwave":
        d.ellipse((950, 82, 1150, 282), fill=(255, 92, 168, 45), outline=(255, 230, 109, 120), width=3)
        for y in range(174, 282, 18):
            d.rectangle((950, y, 1150, y+7), fill=(22, 13, 43, 180))
        for i in range(9):
            y = 280 + i * 10
            d.line((760-i*35, y, 1160+i*35, y), fill=(255, 92, 168, 45), width=1)
    elif kind == "ocean":
        for row in range(5):
            points = []
            for x in range(900, 1181, 8):
                y = 130 + row * 35 + int(12 * math.sin((x + row * 31) / 55))
                points.append((x, y))
            d.line(points, fill=(36, 127, 174, 35 + row*10), width=3)
    elif kind == "candy":
        for i, (x, y, color) in enumerate([(930, 110, "#ff6b9d"), (1080, 210, "#7ee7d4"), (840, 260, "#ffb86b"), (1040, 70, "#9baaff")]):
            d.ellipse((x-65, y-65, x+65, y+65), fill=(*rgb(color), 28))
            d.rounded_rectangle((x-8, y-35, x+8, y+35), radius=8, fill=(*rgb(color), 90))
    elif kind == "neon":
        for i in range(7):
            x = 900 + i * 30
            height = 30 + (i * 37) % 120
            d.rounded_rectangle((x, 250-height, x+10, 250), radius=5, fill=(182, 255, 92, 45 + i*12))
        d.line((820, 280, 1140, 280), fill=(85, 230, 193, 70), width=2)


def draw_hero(img: Image.Image, theme: dict) -> None:
    d = draw_on(img)
    center = theme["align"] == "center"
    x = 600 if center else 64
    anchor = "mt" if center else None
    tracked(d, (x, 86), theme["eyebrow"], 13, theme["accent"], 1.7, family="mono", center=center)
    title_size = 66 if len(theme["hero"]) < 12 else 58
    text(d, (x, 126), theme["hero"], title_size, theme["text"], "bold", theme["hero_family"], anchor=anchor)
    paragraph(d, (x, 216), theme["tagline"], 23, theme["text"], 820 if center else 730,
              weight="regular", family=theme["family"], anchor="center" if center else "left", line_height=34)
    paragraph(d, (x, 258), "Recent public commits + an animated snake across my yearly contribution grid.",
              15, theme["muted"], 850 if center else 760, family=theme["family"],
              anchor="center" if center else "left", line_height=24)
    if not center:
        text(d, (1110, 112), str(DATA["contributions"]["total"]), 82, theme["accent"], "bold", "mono", anchor="ra")
        text(d, (1110, 202), "PUBLIC CONTRIBUTIONS", 12, theme["muted"], "bold", "mono", anchor="ra")
        text(d, (1110, 228), "IN THE LAST YEAR", 12, theme["muted"], "bold", "mono", anchor="ra")
    labels = [f'{DATA["contributions"]["total"]} CONTRIBUTIONS', f'{len(DATA["recent_commits"])} COMMITS SAMPLED', "@JUSNIE"]
    widths = [d.textlength(label, font=font(12, "bold", "mono")) + 28 for label in labels]
    total = sum(widths) + 20
    bx = 600 - total / 2 if center else 64
    for label, width in zip(labels, widths):
        pill(d, (bx, 304), label, theme["accent"], theme["panel_alt"], theme["line"], size=12, height=32, radius=theme["radius"])
        bx += width + 10


def display_commits() -> list[dict]:
    selected: list[dict] = []
    counts: dict[str, int] = {}
    for commit in DATA["recent_commits"]:
        repo = commit["repo_name"]
        if counts.get(repo, 0) >= 2:
            continue
        selected.append(commit)
        counts[repo] = counts.get(repo, 0) + 1
        if len(selected) == 6:
            break
    return selected


def draft_commits() -> list[dict]:
    selected: list[dict] = []
    counts: dict[str, int] = {}
    limits = {"Tools-Skills": 3, "Derbis": 3, "aureatine": 2}
    for commit in DATA["recent_commits"]:
        repo = commit["repo_name"]
        if counts.get(repo, 0) >= limits.get(repo, 1):
            continue
        selected.append(commit)
        counts[repo] = counts.get(repo, 0) + 1
        if len(selected) == 8:
            break
    return selected


def draw_commits(img: Image.Image, theme: dict) -> None:
    d = draw_on(img)
    tracked(d, (64, 364), theme["commit_heading"], 15, theme["accent"], 1.4, family="mono")
    text(d, (1136, 364), f'PUBLIC SAMPLE · {len(DATA["recent_commits"])} RESOLVED', 12, theme["muted"], "bold", "mono", anchor="ra")
    style = theme["commit_style"]
    if style not in ("journal",):
        d.rounded_rectangle((64, 402, 1136, 844), radius=theme["radius"], fill=theme["panel"], outline=theme["line"], width=2)
    text(d, (88, 420), "DATE", 11, theme["muted"], "bold", "mono")
    text(d, (176, 420), "REPOSITORY", 11, theme["muted"], "bold", "mono")
    text(d, (326, 420), "SHA", 11, theme["muted"], "bold", "mono")
    text(d, (412, 420), "COMMIT MESSAGE", 11, theme["muted"], "bold", "mono")
    for i, commit in enumerate(display_commits()):
        y = 450 + i * 63
        if style in ("cards", "candy", "pixel", "mission", "neon"):
            fill = theme["panel_alt"]
            d.rounded_rectangle((80, y, 1120, y+54), radius=theme["radius"] if style != "pixel" else 0,
                                fill=fill, outline=theme["line"], width=1)
            if style == "pixel":
                d.rectangle((80, y, 86, y+54), fill=theme["accent"] if i % 2 else theme["accent2"])
        elif style == "blueprint":
            d.rectangle((80, y, 1120, y+54), outline=theme["line"], width=1)
            d.line((80, y, 94, y), fill=theme["accent2"], width=3)
        else:
            d.line((80, y+55, 1120, y+55), fill=theme["line"], width=1)
        date = dt.date.fromisoformat(commit["date"][:10]).strftime("%b %d").upper()
        family = "serif" if style == "journal" else "mono"
        text(d, (92, y+17), date, 12, theme["muted"], "bold", "mono")
        repo = ellipsize(d, commit["repo_name"], 13, 132, "bold", "mono")
        text(d, (176, y+16), repo, 13, theme["accent2"], "bold", "mono")
        text(d, (326, y+16), commit["short_sha"], 12, theme["muted"], family="mono")
        message_family = "serif" if style == "journal" else theme["family"]
        message = ellipsize(d, commit["message"], 15 if style != "journal" else 16, 650,
                            "regular", message_family)
        text(d, (412, y+14), message, 15 if style != "journal" else 16, theme["text"], family=message_family)
        text(d, (1104, y+12), "↗", 22, theme["accent"], anchor="ra")


def grid_cells() -> tuple[list[dict], list[tuple[int, int]], dt.date]:
    days = DATA["contributions"]["days"]
    first = dt.date.fromisoformat(days[0]["date"])
    cells: list[dict] = []
    lookup: dict[tuple[int, int], dict] = {}
    for day in days:
        date = dt.date.fromisoformat(day["date"])
        delta = (date - first).days
        col, row = divmod(delta, 7)
        item = dict(day)
        item.update({"col": col, "row": row, "weekday": row})
        cells.append(item)
        lookup[(col, row)] = item
    columns = max(cell["col"] for cell in cells) + 1
    # Serpentine route over every grid slot (including empty ones) so the
    # snake never teleports: down one column, up the next, all 90-degree turns.
    path: list[tuple[int, int]] = []
    for col in range(columns):
        rows = range(7) if col % 2 == 0 else range(6, -1, -1)
        path.extend((col, row) for row in rows)
    return cells, path, first


CELLS, PATH, FIRST_DATE = grid_cells()
CELL_BY_POS = {(cell["col"], cell["row"]): cell for cell in CELLS}


def cell_center(origin: tuple[int, int], pos: tuple[int, int], cell: int = 15, gap: int = 4) -> tuple[float, float]:
    col, row = pos
    x, y = origin
    return x + col * (cell + gap) + cell / 2, y + row * (cell + gap) + cell / 2


def draw_contribution_cell(draw: ImageDraw.ImageDraw, theme: dict, x: int, y: int,
                           level: int, cell: int = 15, square: bool = False) -> None:
    """Draw one calendar cell, using two-tone ordered dithering for LCD mode."""
    if theme.get("nokia"):
        lcd, dark = theme["lcd"], theme["lcd_dark"]
        draw.rectangle((x, y, x + cell, y + cell), fill=lcd)
        # A 4x4 Bayer matrix gives four visible activity shades using only
        # dark pixels and the green LCD background—no modern alpha glow.
        bayer = ((0, 8, 2, 10), (12, 4, 14, 6), (3, 11, 1, 9), (15, 7, 13, 5))
        block = max(1, cell // 5)
        span = block * 4
        offset = (cell - span) // 2
        for row in range(4):
            for col in range(4):
                if bayer[row][col] < level * 4:
                    px = x + offset + col * block
                    py = y + offset + row * block
                    draw.rectangle((px, py, px + block - 1, py + block - 1), fill=dark)
        # Tiny registration pixels keep empty cells visible on the LCD.
        for px, py in ((x, y), (x + cell, y), (x, y + cell), (x + cell, y + cell)):
            draw.point((px, py), fill=dark)
        return
    color = theme["levels"][level]
    if square:
        draw.rectangle((x, y, x + cell, y + cell), fill=color)
    else:
        draw.rounded_rectangle((x, y, x + cell, y + cell), radius=3, fill=color)


def draw_pixel_food(draw: ImageDraw.ImageDraw, theme: dict, origin: tuple[int, int],
                    pos: tuple[int, int]) -> None:
    cx, cy = cell_center(origin, pos)
    cx, cy = round(cx), round(cy)
    color = theme["lcd_dark"] if theme.get("nokia") else theme["accent2"]
    # Chunky 5x5 fruit pellet with a two-pixel stem; no antialiasing.
    draw.rectangle((cx - 3, cy - 2, cx + 3, cy + 4), fill=color)
    draw.rectangle((cx - 1, cy - 5, cx + 1, cy - 3), fill=color)
    draw.rectangle((cx + 2, cy - 5, cx + 3, cy - 4), fill=color)
    eye = theme["panel"]
    draw.point((cx - 2, cy - 1), fill=eye)


def draw_grid(img: Image.Image, theme: dict, origin: tuple[int, int], head_index: int,
              pixel: bool = False, frame_index: int = 0) -> None:
    d = draw_on(img)
    cell, gap = 15, 4
    x0, y0 = origin
    square_grid = pixel or bool(theme.get("nokia"))
    for item in CELLS:
        x = x0 + item["col"] * (cell + gap)
        y = y0 + item["row"] * (cell + gap)
        draw_contribution_cell(d, theme, x, y, item["level"], cell, square_grid)

    head_index %= len(PATH)
    base_foods = tuple(round(len(PATH) * t) for t in (0.25, 0.50, 0.75))
    meals = sum(1 for food in base_foods if head_index >= food)
    food_index = base_foods[meals] if meals < len(base_foods) else None
    snake_length = min(24, 12 + meals * 4)
    positions = []
    for segment in range(snake_length):
        index = head_index - segment
        if index < 0:
            break
        positions.append(PATH[index])
    if not positions:
        return

    # Food blinks in place, disappears into the body, then respawns ahead.
    if food_index is not None and food_index not in range(max(0, head_index - snake_length + 1), head_index + 1):
        if (frame_index // 4) % 2 == 0 and PATH[food_index] not in positions:
            draw_pixel_food(d, theme, origin, PATH[food_index])

    # Classic Snake body: one contiguous line of square blocks with sharp
    # right-angle corners. No circles, no diagonals, no luminous trail.
    palette = theme["snake"]
    for i in range(len(positions) - 1, -1, -1):
        col, row = positions[i]
        x = x0 + col * (cell + gap)
        y = y0 + row * (cell + gap)
        inset = 1 if i == 0 else (3 if i >= len(positions) - 2 else 2)
        color = rgb(palette[(i // 4) % len(palette)])
        d.rectangle((x + inset, y + inset, x + cell - inset, y + cell - inset), fill=color)
        if i < len(positions) - 1:
            ncol, nrow = positions[i + 1]
            nx = x0 + ncol * (cell + gap)
            ny = y0 + nrow * (cell + gap)
            # Bridge blocks of vertically or horizontally adjacent cells so
            # the body reads as one solid pixel snake, not floating squares.
            if ncol == col:
                top, bottom = sorted((y + cell - inset, ny + inset))
                d.rectangle((x + inset, top, x + cell - inset, bottom), fill=color)
            elif nrow == row:
                left, right = sorted((x + cell - inset, nx + inset))
                d.rectangle((left, y + inset, right, y + cell - inset), fill=color)

    # Pixel eyes on the leading edge; the mouth opens one cell before food.
    col, row = positions[0]
    x = x0 + col * (cell + gap)
    y = y0 + row * (cell + gap)
    if head_index < len(PATH) - 1:
        next_col, next_row = PATH[head_index + 1]
        dx, dy = next_col - col, next_row - row
    else:
        prev_col, prev_row = PATH[head_index - 1]
        dx, dy = col - prev_col, row - prev_row
    dx = (dx > 0) - (dx < 0)
    dy = (dy > 0) - (dy < 0)
    eye = theme["panel"]
    body = rgb(palette[0])
    if dx:
        ex = x + (10 if dx > 0 else 3)
        eyes = ((ex, y + 4), (ex, y + 9))
    else:
        ey = y + (10 if dy > 0 else 3)
        eyes = ((x + 4, ey), (x + 9, ey))
    for ex, ey in eyes:
        d.rectangle((ex, ey, ex + 1, ey + 1), fill=eye)
        px = ex + (1 if dx > 0 else 0)
        py = ey + (1 if dy > 0 else 0)
        d.point((px, py), fill=body)
    if food_index is not None and food_index == head_index + 1:
        if dx > 0:
            box = (x + 12, y + 6, x + 14, y + 8)
        elif dx < 0:
            box = (x + 1, y + 6, x + 3, y + 8)
        elif dy > 0:
            box = (x + 6, y + 12, x + 8, y + 14)
        else:
            box = (x + 6, y + 1, x + 8, y + 3)
        d.rectangle(box, fill=eye)


def draw_grid_annotations(img: Image.Image, theme: dict, origin: tuple[int, int],
                          y_title: int, compact: bool = False) -> None:
    theme = grid_theme(theme)
    d = draw_on(img)
    x0, y0 = origin

    def label(xy, value, size, fill, bold=False, anchor=None):
        if theme.get("nokia"):
            pixel_text(d, xy, value, size, fill, bold, anchor)
        else:
            text(d, xy, value, size, fill, "bold" if bold else "regular", "mono", anchor=anchor)

    title = f'{DATA["contributions"]["total"]} PUBLIC CONTRIBUTIONS · LAST YEAR'
    if theme.get("nokia"):
        label((x0 - 28, y_title), title, 12, theme["accent"], True)
        label((1076 if compact else 1110, y_title), "SCORE 000878", 9, theme["muted"], True, "ra")
    else:
        tracked(d, (x0 - 28, y_title), title, 12, theme["accent"], 1.2, family="mono")
        label((1076 if compact else 1110, y_title), "PUBLIC GITHUB CALENDAR", 10, theme["muted"], True, "ra")
    seen: set[str] = set()
    last_col = -99
    for item in CELLS:
        date = dt.date.fromisoformat(item["date"])
        key = date.strftime("%Y-%m")
        if key not in seen:
            seen.add(key)
            if item["col"] - last_col >= 3:
                label((x0 + item["col"] * 19, y0 - 20), date.strftime("%b").upper(), 8,
                      theme["muted"], True)
                last_col = item["col"]
    for row, day_label in ((1, "MON"), (3, "WED"), (5, "FRI")):
        label((x0 - 30, y0 + row * 19 + 2), day_label, 7, theme["muted"])
    legend_y = y0 + 7 * 19 + 16
    last_date = dt.date.fromisoformat(DATA["contributions"]["last_date"])
    label((x0 - 28, legend_y), f'{FIRST_DATE.strftime("%b %Y")} — {last_date.strftime("%b %Y")}',
          8, theme["muted"])
    lx = x0 + 53 * 19 - 176
    label((lx, legend_y), "LESS", 7, theme["muted"], True)
    for i in range(5):
        draw_contribution_cell(d, theme, lx + 42 + i * 19, legend_y, i, 12, True)
    label((lx + 142, legend_y), "MORE", 7, theme["muted"], True)


def draw_snake_section(img: Image.Image, theme: dict) -> None:
    d = draw_on(img)
    tracked(d, (64, 878), theme["snake_heading"], 15, theme["accent"], 1.4, family="mono")
    text(d, (1136, 878), "PIXEL SNAKE GIF INCLUDED", 11, theme["accent2"], "bold", "mono", anchor="ra")
    if theme.get("nokia"):
        d.rectangle((64, 916, 1136, 1228), fill="#1d2508", outline=theme["lcd_dark"], width=2)
        d.rectangle((80, 932, 1120, 1212), fill=theme["lcd"], outline=theme["lcd_dark"], width=2)
    else:
        d.rounded_rectangle((64, 916, 1136, 1228), radius=theme["radius"],
                            fill=theme["panel"], outline=theme["line"], width=2)
    surface = grid_theme(theme)
    origin = (112, 1004)
    draw_grid_annotations(img, surface, origin, 940)
    draw_grid(img, surface, origin, int(len(PATH) * 0.80), theme["commit_style"] == "pixel")
    d = draw_on(img)
    note = ("Two-tone LCD dithering shows contribution levels; snake path is illustrative."
            if theme.get("nokia") else
            "Pixel snake path is illustrative; cell colors and daily counts come from the public GitHub calendar.")
    if theme.get("nokia"):
        pixel_text(d, (88, 1190), note, 8, surface["muted"], True)
    else:
        text(d, (88, 1194), note, 11, surface["muted"], family=theme["family"])


def draw_bottom(img: Image.Image, theme: dict) -> None:
    d = draw_on(img)
    tracked(d, (64, 1260), "FEATURED PROJECTS", 13, theme["accent"], 1.5, family="mono")
    projects = [("Derbis", "KOTLIN / ANDROID"), ("APEX Fitness", "ANDROID / iOS"), ("SendIt", "SELF-HOSTED")]
    for i, (name, meta) in enumerate(projects):
        x = 64 + i * 364
        d.rounded_rectangle((x, 1294, x+344, 1378), radius=theme["radius"], fill=theme["panel"], outline=theme["line"], width=2)
        text(d, (x+20, 1310), name, 19, theme["text"], "bold", theme["family"])
        text(d, (x+20, 1344), meta, 11, theme["accent2"], "bold", "mono")
        text(d, (x+316, 1310), "↗", 23, theme["accent"], anchor="ra")
    text(d, (64, 1410), "KOTLIN · SWIFT · TYPESCRIPT · JAVASCRIPT · PYTHON · ANDROID · iOS · GIT", 12, theme["muted"], "bold", "mono")
    text(d, (64, 1450), "GITHUB  /  INSTAGRAM  /  PINTEREST  /  STACK OVERFLOW  /  TIKTOK  /  EMAIL", 11, theme["accent"], "bold", "mono")
    footer(img, theme["accent"], theme["muted"], theme["line"], "Thanks for stopping by. Always building, always learning.", theme["family"])


def render_full(theme: dict) -> Image.Image:
    img = base_image(theme)
    draw_hero(img, theme)
    draw_commits(img, theme)
    draw_snake_section(img, theme)
    draw_bottom(img, theme)
    return img


def render_snake_frame(theme: dict, head_index: int, frame_index: int = 0) -> Image.Image:
    # Component size matches a README-friendly wide asset.
    if theme.get("nokia"):
        img = Image.new("RGB", (1100, 260), "#1d2508")
        d = draw_on(img)
        d.rectangle((10, 10, 1090, 250), fill=theme["lcd"], outline=theme["lcd_dark"], width=3)
        # Small square bezel details reinforce the old handset/LCD feel.
        for x, y in ((20, 20), (1078, 20), (20, 238), (1078, 238)):
            d.rectangle((x, y, x + 3, y + 3), fill=theme["lcd_dark"])
    elif theme.get("bg2"):
        img = gradient_image((1100, 260), rgb(theme["panel"]), rgb(theme["bg"]), horizontal=True).convert("RGB")
        d = draw_on(img)
        d.rounded_rectangle((1, 1, 1098, 258), radius=theme["radius"], outline=theme["line"], width=2)
    else:
        img = Image.new("RGB", (1100, 260), theme["panel"])
        d = draw_on(img)
        d.rounded_rectangle((1, 1, 1098, 258), radius=theme["radius"], outline=theme["line"], width=2)
    surface = grid_theme(theme)
    origin = (42, 72)
    draw_grid_annotations(img, surface, origin, 18, compact=True)
    draw_grid(img, surface, origin, head_index, theme["commit_style"] == "pixel", frame_index)
    d = draw_on(img)
    mode = "LCD PIXEL SNAKE" if theme.get("nokia") else "PIXEL SNAKE · 64 FRAMES"
    pixel_text(d, (42, 238), f'{theme["number"]} / {theme["name"].upper()} · {mode}',
               8, surface["muted"], True)
    return img


def save_gif(theme: dict) -> None:
    frame_count = 64
    frames = []
    for frame_index in range(frame_count):
        head = round(frame_index * len(PATH) / frame_count) % len(PATH)
        frames.append(render_snake_frame(theme, head, frame_index))
    # Build the shared palette from a frame with a full body so every snake
    # color (including the rainbow theme) remains stable across the loop.
    palette_frame = render_snake_frame(theme, int(len(PATH) * 0.80), 8)
    palette_source = palette_frame.convert("P", palette=Image.Palette.ADAPTIVE, colors=128)
    paletted = [frame.quantize(palette=palette_source, dither=Image.Dither.NONE) for frame in frames]
    output = SNAKE_OUT / f'{theme["slug"]}.gif'
    paletted[0].save(output, save_all=True, append_images=paletted[1:], duration=85, loop=0,
                     optimize=True, disposal=1)
    poster = render_snake_frame(theme, int(len(PATH) * 0.80), 8)
    poster.save(SNAKE_OUT / f'{theme["slug"]}-poster.png', optimize=True)
    print(f'  GIF {output.name}: {output.stat().st_size:,} bytes / {frame_count} frames')


def markdown_escape(value: str) -> str:
    return html.escape(value, quote=False).replace("|", "\\|").replace("`", "'")


def write_readme(theme: dict) -> None:
    rows = []
    for commit in draft_commits():
        date = dt.date.fromisoformat(commit["date"][:10]).strftime("%Y-%m-%d")
        rows.append(
            f'| {date} | **{markdown_escape(commit["repo_name"])}** | '
            f'[{commit["short_sha"]}]({commit["url"]}) | {markdown_escape(commit["message"])} |'
        )
    accent = theme["accent"].lstrip("#")
    accent2 = theme["accent2"].lstrip("#")
    # Shields label text is light by default; use a dark label background on
    # light themes so the badge label remains readable.
    label_color = theme["panel"].lstrip("#") if theme["dark"] else "555555"
    center_start = '<div align="center">\n\n' if theme["align"] == "center" else ""
    center_end = '\n\n</div>\n' if theme["align"] == "center" else ""
    snake_note = ("A Nokia-inspired two-tone LCD pixel snake with ordered dithering, square body segments, "
                  "sharp right-angle turns, pixel eyes, and blinking food follows an illustrative path"
                  if theme.get("nokia") else
                  "A retro pixel-art snake with square body segments, sharp right-angle turns, pixel eyes, "
                  "and blinking food follows an illustrative path")
    content = f'''<!-- README design option {theme["number"]}: {theme["name"]}. Install header as assets/readme-theme.png and animation as assets/commit-snake.gif. -->

![{theme["name"]} — Yasuda.Dev](assets/readme-theme.png)

{center_start}# Yasuda.Dev

**{theme["tagline"]}**

I build music experiences, mobile apps, and useful digital tools — one commit at a time.

[![Public contributions](https://img.shields.io/badge/Public_contributions-{DATA["contributions"]["total"]}-{accent}?style=flat-square&labelColor={label_color})](https://github.com/jusnie?tab=overview)
[![GitHub](https://img.shields.io/badge/GitHub-%40jusnie-{accent2}?style=flat-square&labelColor={label_color})](https://github.com/jusnie){center_end}

## {theme["commit_heading"]}

Recent public commits authored by **@jusnie**, resolved from recent public push events. This is a diversified sample, not a complete history.

| Date | Repository | Commit | Message |
| --- | --- | --- | --- |
{chr(10).join(rows)}

[View all public activity on GitHub →](https://github.com/jusnie?tab=activity)

## {theme["snake_heading"]}

**{DATA["contributions"]["total"]} public contributions** in the last year. {snake_note}; the underlying cell colors and counts come from GitHub's public contribution calendar.

*Snapshot: {DATA["contributions"]["first_date"]} through {DATA["contributions"]["last_date"]}. Regenerate the asset to refresh it.*

![Animated pixel-art snake moving across Yasuda.Dev's public contribution grid](assets/commit-snake.gif)

[Open the static poster](assets/commit-snake.png) · [View GitHub overview](https://github.com/jusnie?tab=overview)

## Featured projects

| Project | Description | Platform |
| --- | --- | --- |
| **[Derbis](https://github.com/jusnie/Derbis)** | A music player built brick by brick. | Kotlin / Android |
| **[APEX Fitness Gym](https://github.com/jusnie/apex-app)** | Workout tracking, nutrition, and training tools. | Android / iOS |
| **[SendIt](https://github.com/jusnie/SendIt)** | A self-hosted file-sharing project. | Self-hosted |

## Toolbox

`Kotlin` · `Swift` · `TypeScript` · `JavaScript` · `Python` · `Java` · `C++`

`Android` · `iOS` · `Git` · `GitHub` · `HTML` · `CSS` · `Shell`

## Find me online

[Instagram](https://instagram.com/vxii.waniee_) · [Pinterest](https://pinterest.com/vxiiwanie) · [Stack Overflow](https://stackoverflow.com/users/47001530) · [TikTok](https://tiktok.com/@vi.yasuda_) · [Email](mailto:juaniecuenca07@gmail.com)

---

**Thanks for stopping by. Always building, always learning.**
'''
    (OPTIONS / f'{theme["slug"]}.md').write_text(content)


def save_header(theme: dict) -> None:
    img = Image.open(OUT / f'{theme["slug"]}.png').convert("RGB").crop((48, 72, 1152, 352))
    img = img.resize((1100, round(img.height * 1100 / img.width)), Image.Resampling.LANCZOS)
    img.save(HEADERS / f'{theme["slug"]}.png', optimize=True)


def contact_sheet(themes: list[dict], output_stem: str, title: str, subtitle: str, columns: int = 4) -> None:
    thumb_w, thumb_h, label_h = 558, 744, 74
    gap_x, gap_y, start_x, start_y = 24, 30, 48, 158
    rows = math.ceil(len(themes) / columns)
    sheet_w = 2400
    sheet_h = start_y + rows * (thumb_h + label_h) + (rows - 1) * gap_y + 42
    sheet = Image.new("RGB", (sheet_w, sheet_h), "#11151c")
    d = draw_on(sheet)
    text(d, (48, 38), title, 42, "#f3f5f8", "bold")
    text(d, (48, 96), subtitle, 20, "#98a2b3")
    text(d, (2352, 52), f'{themes[0]["number"]} — {themes[-1]["number"]}', 18, "#9baaff", "bold", "mono", anchor="ra")
    for i, theme in enumerate(themes):
        row, col = divmod(i, columns)
        x = start_x + col * (thumb_w + gap_x)
        y = start_y + row * (thumb_h + label_h + gap_y)
        preview = Image.open(OUT / f'{theme["slug"]}.png').convert("RGB").resize((thumb_w, thumb_h), Image.Resampling.LANCZOS)
        mask = Image.new("L", (thumb_w, thumb_h), 0)
        ImageDraw.Draw(mask).rounded_rectangle((0, 0, thumb_w-1, thumb_h-1), radius=14, fill=255)
        sheet.paste(preview, (x, y), mask)
        d.rounded_rectangle((x, y, x+thumb_w, y+thumb_h), radius=14, outline="#303744", width=2)
        text(d, (x, y+thumb_h+16), f'{theme["number"]}  {theme["name"]}', 23, "#f3f5f8", "bold")
        text(d, (x, y+thumb_h+48), theme["description"], 14, "#98a2b3")
    sheet.save(ROOT / f'{output_stem}.png', optimize=True)
    jpg = sheet.resize((1800, round(sheet.height * 1800 / sheet.width)), Image.Resampling.LANCZOS)
    jpg.save(ROOT / f'{output_stem}.jpg', quality=92, optimize=True)


def main() -> None:
    print(f'Rendering {len(THEMES)} commit + snake designs…')
    for theme in THEMES:
        print(theme["slug"])
        render_full(theme).save(OUT / f'{theme["slug"]}.png', optimize=True)
        save_header(theme)
        write_readme(theme)
        save_gif(theme)
    contact_sheet(THEMES, "contact-sheet-commits", "Commit + Snake series — 09–16",
                  "Real recent commits · 878 public contributions · a looping GIF for every design")
    print("Done.")


if __name__ == "__main__":
    main()
