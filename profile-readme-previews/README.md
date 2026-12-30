# Yasuda.Dev README — 16 design previews

Sixteen distinct directions for the **`jusnie/jusnie` profile README**, using your existing profile content, project links, artwork, public commits, and public contribution data.

- **Live browser gallery:** [`index.html`](index.html) — original designs 01–08.
- **Live animated gallery:** [`commits.html`](commits.html) — new designs 09–16 with real looping snake GIFs.
- **All-16 overview:** [`contact-sheet-all.png`](contact-sheet-all.png) · [JPG](contact-sheet-all.jpg)

## Original series — 01–08

![Contact sheet showing original README designs 01–08](contact-sheet.png)

| # | Design | Character | Full-size preview | README draft | Reusable header |
| --- | --- | --- | --- | --- | --- |
| **01** | **GitHub Dark** | Native dark UI, periwinkle accents, existing animated artwork | [PNG](png/01-github-dark.png) | [Markdown](options/01-github-dark.md) | [PNG](headers/01-github-dark.png) |
| **02** | **Minimal Light** | Quiet typography, thin rules, generous whitespace | [PNG](png/02-minimal-light.png) | [Markdown](options/02-minimal-light.md) | [PNG](headers/02-minimal-light.png) |
| **03** | **Terminal Green** | Monospace type, command-line personality, subtle scanlines | [PNG](png/03-terminal-green.png) | [Markdown](options/03-terminal-green.md) | [PNG](headers/03-terminal-green.png) |
| **04** | **Gradient Glass** | Soft gradients, translucent cards, lavender and mint accents | [PNG](png/04-gradient-glass.png) | [Markdown](options/04-gradient-glass.md) | [PNG](headers/04-gradient-glass.png) |
| **05** | **Brutalist Pop** | Bold blocks, thick borders, offset shadows, bright color | [PNG](png/05-brutalist-pop.png) | [Markdown](options/05-brutalist-pop.md) | [PNG](headers/05-brutalist-pop.png) |
| **06** | **Editorial Serif** | Magazine layout, warm paper tones, serif headlines | [PNG](png/06-editorial-serif.png) | [Markdown](options/06-editorial-serif.md) | [PNG](headers/06-editorial-serif.png) |
| **07** | **Mobile First** | Narrow single column, app-store-style project cards | [PNG](png/07-mobile-first.png) | [Markdown](options/07-mobile-first.md) | [PNG](headers/07-mobile-first.png) |
| **08** | **Derbis Studio** | Music-led hero, colorful waveform, project tracklist | [PNG](png/08-derbis-studio.png) | [Markdown](options/08-derbis-studio.md) | [PNG](headers/08-derbis-studio.png) |

## New Commit + Snake series — 09–16

![Contact sheet showing commit and snake README designs 09–16](contact-sheet-commits.png)

Every design in this series includes:

- **Six real public commits** in the full-size mockup.
- **Eight linked public commits** in its Markdown draft, diversified across Derbis, Tools-Skills, and aureatine.
- A **64-frame looping GIF** whose Nokia-style pixel snake (square segments, sharp right-angle turns, pixel eyes, blinking food) moves across the real **878-contribution public yearly grid**.
- A static snake poster, reusable header, projects, toolbox, and social links.

| # | Design | Character | Full preview | Animated snake | README draft | Header |
| --- | --- | --- | --- | --- | --- | --- |
| **09** | **Neon Pulse** | Old-Nokia LCD pixel snake, two-tone green screen | [PNG](png/09-neon-pulse.png) | [GIF](snake/09-neon-pulse.gif) | [Markdown](options/09-neon-pulse.md) | [PNG](headers/09-neon-pulse.png) |
| **10** | **Ocean Breeze** | Airy aqua layers and soft cards | [PNG](png/10-ocean-breeze.png) | [GIF](snake/10-ocean-breeze.gif) | [Markdown](options/10-ocean-breeze.md) | [PNG](headers/10-ocean-breeze.png) |
| **11** | **Synthwave Sunset** | Retro sun and electric neon | [PNG](png/11-synthwave-sunset.png) | [GIF](snake/11-synthwave-sunset.gif) | [Markdown](options/11-synthwave-sunset.md) | [PNG](headers/11-synthwave-sunset.png) |
| **12** | **Blueprint Mono** | Technical drawing and precise annotations | [PNG](png/12-blueprint-mono.png) | [GIF](snake/12-blueprint-mono.gif) | [Markdown](options/12-blueprint-mono.md) | [PNG](headers/12-blueprint-mono.png) |
| **13** | **Pixel Arcade** | Pixel commits and high-score energy | [PNG](png/13-pixel-arcade.png) | [GIF](snake/13-pixel-arcade.gif) | [Markdown](options/13-pixel-arcade.md) | [PNG](headers/13-pixel-arcade.png) |
| **14** | **Botanical Log** | Warm journal pages and steady growth | [PNG](png/14-botanical-log.png) | [GIF](snake/14-botanical-log.gif) | [Markdown](options/14-botanical-log.md) | [PNG](headers/14-botanical-log.png) |
| **15** | **Space Mission** | Star field and orbital paths | [PNG](png/15-space-mission.png) | [GIF](snake/15-space-mission.gif) | [Markdown](options/15-space-mission.md) | [PNG](headers/15-space-mission.png) |
| **16** | **Candy Pastel** | Soft pastel cards and a rainbow snake | [PNG](png/16-candy-pastel.png) | [GIF](snake/16-candy-pastel.gif) | [Markdown](options/16-candy-pastel.md) | [PNG](headers/16-candy-pastel.png) |
| **17** | **Pure Snake** | Real Platane/snk animation as the hero, README-only | — | — | [Markdown](options/17-pure-snake.md) | — |

## Public data and animation notes

- Contribution snapshot: **878 public contributions**, covering **2025-12-28 through 2026-12-29**.
- Source: [GitHub public contribution calendar](https://github.com/users/jusnie/contributions).
- Recent commits: **41 sanitized commits** resolved from recent public push events; each draft displays a diversified subset of eight.
- Sanitized source data: [`data/public-activity.json`](data/public-activity.json). It contains no commit email addresses or co-author trailers.
- The snake's path is illustrative. **Cell colors and daily counts are real public calendar data.**
- Every GIF is **1100 × 260**, contains **64 unique frames**, and loops indefinitely.
- Numbers in all mockups are snapshots. Original drafts use live badges; Commit + Snake drafts label their data snapshot and can be regenerated.

> **Preview note:** PNGs are design mockups, not arbitrary HTML/CSS that GitHub would render directly. The Markdown drafts recreate each direction with GitHub-compatible Markdown, tables, linked header artwork, badges, and—for designs 09–16—a real animated GIF asset.

## Apply a chosen option to `jusnie/jusnie`

1. Copy the selected file from [`options/`](options/) to the profile repository's `README.md`.
2. For **options 02–16**, copy the matching file from [`headers/`](headers/) to `assets/readme-theme.png`.
3. For **option 01**, no new header is needed: the draft uses the existing `assets/profile-banner.gif`.
4. Keep the existing `assets/derbis-spotlight.gif` for options 01 and 08.
5. For **options 09–16**, also copy:
   - `snake/SELECTED.gif` → `assets/commit-snake.gif`
   - `snake/SELECTED-poster.png` → `assets/commit-snake.png`
6. Review the rendered result on GitHub before replacing the live profile README.

**Status:** design previews and drafts only; the live `jusnie/jusnie` README has not been changed.

## Rebuild

Requires Python 3.10+, Pillow, DejaVu fonts, and GitHub CLI authentication for public commit resolution.

```bash
python3 -m pip install -r requirements.txt
python3 fetch_public_activity.py       # refresh sanitized public data
python3 render_previews.py             # original designs 01–08
python3 render_commit_previews.py      # commit + snake designs 09–16
```

To serve the live gallery locally:

```bash
python3 -m http.server 3000 --bind 0.0.0.0
```

Then open `http://localhost:3000/` for designs 01–08 or `http://localhost:3000/commits.html` for the animated series.
