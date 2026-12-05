# Unslop Design & UX Audit — `jhnslcc-studio.github.io`

**Target Site:** [https://jhnslcc-studio.github.io/](https://jhnslcc-studio.github.io/)  
**Source Inspected:** `jhnslcc-studio/jhnslcc-studio.github.io` (`index.html`, `/katana/index.html`, `/valkyren/index.html`, and `/img/*`)  
**Audit Date:** December 5, 2026  
**Methodology:**
- **[unslop](https://github.com/heydamir/unslop)** redline review & 9-pass framework by Damir Sokolovsky (`@heydamir`, CC BY 4.0)
- **[unslop-mcp](https://github.com/avivgerz-hue/unslop)** 72-rule deterministic static UI & WCAG contrast linter

---

## Executive Summary

**Overall Verdict:** **Light Slop → Polish Mode**

Your site already avoids the worst traps of vibecoded portfolios:
- **Honest, grounded copy:** Zero hype buzzwords ("supercharge", "revolutionary", "seamless"), zero emoji-stuffed headings, real validation metrics (`18 Java + 11 Bedrock` checks), and candid scope notes on `/katana/` and `/valkyren/`.
- **Genuine product character:** Custom Three.js voxel models built from your actual project items and a playful Minecraft `Y 064` depth coordinate HUD.

Where the site trips **unslop** is **brand split-personality across pages, AI-generated logo/banner assets, unloaded fonts, over-animated chrome (text scrambling + rainbow theme shifts), and unpolished project screenshots.**

---

## Top 5 Quick Wins (Start Here)

1. **Actually load `Geist` and `Geist Mono` in `<head>`** — `index.html` declares them in CSS, but never loads the font files, so visitors see fallback OS fonts (`Segoe UI` / `Consolas`), and add `<meta property="og:image">` tags.
2. **Retire `img/logo.png` (the AI sci-fi robot helmet)** — Replace it everywhere (header, favicon, OG card, Hero 3D block) with the **flat geometric stacked-block SVG** already built in `/katana/` and `/valkyren/`, and unify the color palette across all three pages.
3. **Fix the two weakest project covers & double thumbnail size (`220px` → `440–520px`)** — Crop the Windows 11 taskbar and personal Discord server list out of `img/cover-welcome-bot.jpg`, replace the AI knight banner (`img/cover-breeze-bedrock.jpg`) with a real in-game screenshot, and add a cover image for **Valkyren Survival**.
4. **Add a `"Request a quote"` CTA button in the Hero & remove the blocking loader** — Don't block scrolling behind a fake `000`→`100` loader or make clients scroll 9 full-height screens to hire you.
5. **Remove `.scramble` hover effects on links/email & lock one accent color** — Stop scrambling clickable text (especially `johnjestersalac123@gmail.com`) into random glyphs on hover, and stop mutating `--ice` across 7 rainbow colors on scroll.

---

## 1. Full Unslop Audit (Every Sign Found & Where It Lives)

### A. Surfaces, Color & Brand Cohesion
| Sign Found | Location | Why It Hurts / Linter Rule | Fix |
| :--- | :--- | :--- | :--- |
| **AI-generated logo mark** | `img/logo.png`, `img/og-1200x630.png`, Hero `MODELS.avatar()` (`index.html:800+`) | Neon cyan/purple sci-fi robot helmet with `</>` inside a glossy tile reads as AI-generated at first sight. | Replace with the hand-built isometric block SVG already in `katana/index.html:47` & `valkyren/index.html:103`. |
| **Brand split between Home & Subpages** | `index.html` vs. `katana/index.html` & `valkyren/index.html` | Home uses `#04060a` deep-space blue + shifting neon accents + sans-serif; subpages jump to `#0f1113` charcoal + `#7ba05b` moss green + `#c46a4a` clay + full-page monospace. | Share one `:root` token set, one font pair, and one primary accent across all pages. |
| **Colored neon glows on thumbnails** | `index.html:150-151` (`.cover`) | `box-shadow: 0 0 32px color-mix(in srgb, var(--ice) 18%, transparent)` without neutral elevation (`SLOP-SURFACE-005`). | Remove the colored outer glow; use a crisp `1px solid var(--line)` hairline border on a raised surface. |
| **7-color rainbow accent mutation** | `index.html:258, 282-343, 429` | Scrolling mutates `--ice` across `#9fd4ff`, `#ff4a4a`, `#c8f56a`, `#9cc86f`, `#7ee0f4`, `#ffcc4d`, `#8b93ff`. Nothing anchors the brand. | Keep one chrome accent site-wide. Let project colors live inside the screenshots and 3D voxel models. |
| **CRT scanlines + heavy vignette** | `index.html:47-52` (`.vignette`) | `repeating-linear-gradient` scanline overlay adds generic sci-fi noise over real craft. | Remove scanlines; let clean dark surfaces and WebGL fog carry depth. |
| **Borderline contrast over WebGL** | `index.html:18` (`--muted: #6c7f91`), `katana/index.html:21` (`.badge.hl`) | `#6c7f91` is `4.91:1` on `#04060a`, dropping below WCAG AA `4.5:1` over frost blocks/particles (`SLOP-COLOR-005`). | Lighten muted text to `#7e879b` (`~5.7:1`) and ensure composited badge backgrounds stay above `4.5:1`. |

### B. Typography & Technical Bugs
| Sign Found | Location | Why It Hurts / Linter Rule | Fix |
| :--- | :--- | :--- | :--- |
| **`Geist` & `Geist Mono` are never loaded** | `index.html:1-30, 26, 39` | CSS requests `"Geist"` and `"Geist Mono"`, but `<head>` has zero `<link>` or `@font-face` rules. Visitors get `Segoe UI` / `Consolas`. | Load `Geist` (400, 500) and `Geist Mono` (400, 500) via Google Fonts or self-hosted `.woff2` (`font-display: swap`). |
| **All-caps + wide letter-spacing everywhere** | `index.html:38-43` (`.mono`), `95, 130, 156, 168`; `katana/index.html:20, 34` | `.mono` forces `text-transform: uppercase; letter-spacing: 0.08em` on nav, metadata, kickers, and buttons; headings use `uppercase` + `font-weight: 300`. | Use sentence case (`400`–`500` weight) for headings, nav, buttons, and metadata values. Keep tight tracking (`-0.03em`) only on large display titles. |
| **Missing `tabular-nums` on counters** | `index.html:64, 77-80, 419`; `katana/index.html:73`; `valkyren/index.html:143` | Live numbers (`Y 064`, `000`–`100`, `Project 01 / 06`, `2026`) lack `tabular-nums`, causing width jitter (`SLOP-TYPE-004`). | Add `font-variant-numeric: tabular-nums` to `.mono`, `.stats`, `.stat`, and `.year`. |
| **Full-page monospace prose & wide lines** | `katana/index.html:11, 120-121`; `valkyren/index.html:21, 196`; `index.html:178` | Subpages set multi-paragraph prose in `16px ui-monospace`, and mobile `.copy` removes `max-width` (`SLOP-TYPE-003`). | Use `Geist` sans for body copy (`max-width: 62ch`) and reserve `Geist Mono` for tags, commands, stats, and technical keys. |

### C. Visuals, Screenshots & Social Metadata
| Sign Found | Location | Why It Hurts | Fix |
| :--- | :--- | :--- | :--- |
| **AI banner with baked-in text + mismatched `alt`** | `img/cover-breeze-bedrock.jpg`, `index.html:280-281` | Image is an AI red-knight graphic with baked-in `⚔️ BREEZE BEDROCK` text, while `alt` describes *"lobby with the server title, shop and leaderboard signs"*. | Replace with an authentic in-game screenshot of the Breeze Bedrock arena/lobby with no baked-in text. |
| **Uncropped Windows 11 desktop screenshot** | `img/cover-welcome-bot.jpg` | Shows the full Windows 11 taskbar (`29°C Partly cloudy`, Edge, Chrome, VS Code, clock) and 15 unrelated Discord server icons. Unreadable at `220px`. | Crop tightly around the `#welcome-test` embed message on a clean dark frame. |
| **Missing cover on Featured project** | `index.html:297-306` (*Valkyren Survival*) | Marked `Featured`, yet it is the only project with no visual/cover image. | Add a crisp in-game screenshot (e.g., Bedrock Geyser crate menu, economy UI, or spawn parity). |
| **Tiny `220px` project thumbnails** | `index.html:149, 182` (`.cover`) | `220px` desktop / `150px` mobile thumbnails are too small to inspect 3D models or server UI. | Increase `.cover` width to `420px–520px` on desktop (`100%` width inside `.copy` on mobile). |
| **Missing OpenGraph / Twitter `<meta>` tags** | `index.html:1-10`, `img/og-1200x630.png` | `og-1200x630.png` exists in `/img/`, but isn't linked in `<head>`, and uses the AI robot logo + generic `"BUILD. INNOVATE. OPTIMIZE."` slogan. | Add `og:title`, `og:description`, `og:image`, and `twitter:card` tags, and redesign `og-1200x630.png` with the geometric SVG mark and real headline. |

### D. Motion, Layout & UX
| Sign Found | Location | Why It Hurts / Linter Rule | Fix |
| :--- | :--- | :--- | :--- |
| **Text scramble on every hover & reveal** | `index.html:367-395` (`.scramble`) | Hovering nav links, CTAs, headings, or the email address scrambles letters into `#/\<>*+=` for `450ms`–`900ms`, hurting readability and click confidence. | Remove `.scramble` from links, buttons, headings, and email. Keep it at most on `#hud-section` / `#hud-depth` transitions. |
| **Blocking startup loader** | `index.html:31, 55-64, 444-469` | Locks page scroll (`overflow: hidden`) while ticking `000`→`100` on a static HTML document. | Render HTML content immediately; fade `<canvas id="gl">` in smoothly (`opacity: 0 -> 1`) once WebGL compiles. |
| **Dimmed scroll-jacked bio text** | `index.html:114-116, 432-438` (`.manifesto .w`) | Words start at `opacity: 0.14`, leaving half of the About bio unreadable depending on scroll position. | Set `.manifesto` to full readability (`color: var(--fg)`) on load; highlight key nouns subtly without dimming the rest. |
| **Infinite decorative CSS loops** | `index.html:103, 106` (`pulse`, `drip`) | Non-live pulsing glow and dripping line compete with the 3D scene. | Make the availability dot a clean static `#4cc38a` green dot and remove the dripping line once Hero CTAs are added. |
| **No Hero CTA + 9 full-screen scroll tunnels** | `index.html:86-93, 276-340` | Zero buttons on the first screen; minor proofs (*Kit Starter*, *Welcome Bot*) each consume an entire `100svh` viewport; `About` is hidden on mobile (`.hide-sm`). | Add primary + secondary CTAs in Hero, keep `About` accessible on mobile, and group minor proofs into a compact 2-column grid below Featured projects. |
| **Missing `:active` states & off-grid spacing** | `index.html:69, 98, 152, 160, 165, 236-241` | Paddings/gaps (`14px`, `18px`, `26px`, `28px`) sit off the 4px scale; interactive links/buttons lack pressed feedback (`SLOP-UX-005`). | Snap spacing to `4, 8, 12, 16, 24, 32, 48, 64, 96px`, add `border-radius: 6px` to controls, and add `:active { transform: scale(0.98) }`. |

---

## 2. Recommended Unslop Direction (5-Line Spec)

Before touching styles, align all three pages (`index.html`, `/katana/`, `/valkyren/`) around one direction:

- **Product:** Cross-edition Minecraft engineering portfolio and commission desk for server owners needing Bedrock add-ons, Java resource packs, and Geyser/Endstone setups.
- **Character:** Exact, technical, grounded.
- **World:** Blockbench viewports, server consoles, and dark slate—deep ink-graphite surfaces (`#0b0d14` → `#11141c`) with crisp `8%` wireframe hairlines and one signature accent.
- **Moments:**
  1. The interactive 3D voxel showcase in the hero/featured work (featuring your real 6 neon katanas or stacked voxel geometry instead of the AI robot).
  2. Large (`480px+`), crisp in-engine screenshots of the actual servers and item packs.
- **Signature:** The live Minecraft Y-coordinate readout (`Y 064` → `Y -064`) in tabular monospace along the bottom bar.

---

## 3. Implementation Blueprint (Unslop's 9 Passes in Order)

### Pass 1: Spacing (4px Grid)
Replace arbitrary pixel values in `index.html` with a strict 4px rhythm:
- **HUD bar:** `padding: 16px 24px` desktop, `12px 16px` mobile; `gap: 24px` (mobile `16px`).
- **Section panels:** `padding: 96px 24px` desktop, `64px 16px` mobile.
- **Stacks & cards:** `gap: 16px` inside project `.copy`, `gap: 24px`–`32px` between groups, `padding: 24px` on cards/cells.
- **Controls (`.cta`, `.chip`):** `height: 40px` (`padding: 0 16px`) for chips/secondary buttons, `height: 44px` (`padding: 0 20px`) for primary Hero CTA.

### Pass 2: Color (Shared Token Ramp Across All Pages)
Drop this shared `:root` palette into `index.html`, `/katana/index.html`, and `/valkyren/index.html` so clicking into a case study feels seamless:

```css
:root {
  --bg: #0b0d14;
  --surface: #11141c;
  --raised: #1a1e28;
  --line: rgba(238, 240, 245, 0.08);
  --line-strong: rgba(238, 240, 245, 0.16);

  --fg: #eef0f5;       /* ~17.4:1 on --bg */
  --soft: #a9b0c0;     /* ~9.1:1 on --bg */
  --muted: #7e879b;    /* ~5.4:1 on --bg — passes WCAG AA */

  --accent: #9fd4ff;   /* Or #8ab864 moss green — pick ONE site-wide */
  --ok: #4cc38a;       /* Static availability dot */
  --ease: cubic-bezier(0.22, 1, 0.36, 1);
}
```
- **Remove** `document.documentElement.style.setProperty("--ice", SECTIONS[idx].theme.accent)` in `onScroll()` (`index.html:429`) so UI borders and text accents stay consistent while 3D models keep their own materials.
- **Remove** `.vignette` scanlines and `.cover` neon `box-shadow`.

### Pass 3: Logo & Icons
- Extract the `<svg viewBox="0 0 54 54">` stacked-block mark from `katana/index.html:47-53` into `img/mark.svg` (re-stroked with `var(--accent)` and `var(--line-strong)`).
- Use `img/mark.svg` as `<link rel="icon" type="image/svg+xml" href="./img/mark.svg">` and inside `.logo` across all pages.
- Replace `MODELS.avatar()` in `index.html` (the voxelized robot helmet) with a clean 3D voxel stacked-cube emblem or the 6-katana fan (`MODELS.katanas`).

### Pass 4: Copy & SEO/Social Meta
- Keep existing project descriptions and honest verification notes intact.
- Add social preview tags to `<head>` on `index.html`, `/katana/`, and `/valkyren/`:
  ```html
  <meta property="og:type" content="website">
  <meta property="og:title" content="DEV_JHNSLCC — Minecraft Bedrock & Cross-Edition Developer">
  <meta property="og:description" content="Bedrock add-ons, Java resource packs, Endstone plugins, and Geyser crossplay setups from one asset set.">
  <meta property="og:image" content="https://jhnslcc-studio.github.io/img/og-1200x630.png">
  <meta name="twitter:card" content="summary_large_image">
  ```
- Clarify **Breeze Bedrock**'s status: add a muted mono note (`Client server · Private repo`) or link a `/breeze/` write-up like `/valkyren/` so Project `01 / 06` doesn't look like a missing button.

### Pass 5: Typography
- Add Google Fonts in `<head>` of all 3 pages:
  ```html
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Geist+Mono:wght@400;500&family=Geist:wght@400;500;600&display=swap" rel="stylesheet">
  ```
- Change `.mono` from forced uppercase to clean tabular monospace:
  ```css
  .mono {
    font-family: "Geist Mono", ui-monospace, SFMono-Regular, monospace;
    font-size: 12px;
    line-height: 16px;
    letter-spacing: 0.01em;
    font-variant-numeric: tabular-nums;
  }
  ```
- Change display headings (`.name`, `.services-head h2`, `.title`, `.contact-h`) from `font-weight: 300; text-transform: uppercase` to `font-weight: 500` in **sentence case** (keep `DEV_JHNSLCC` uppercase since that is the handle).
- On `/katana/` and `/valkyren/`, set `body` to `"Geist", system-ui, sans-serif` (`16px/1.6`, `max-width: 65ch` on `.lead` and `.project p`) and apply `.mono` to `.badge`, `.cell dt`, `.stat`, and inline technical tokens (`.k`).

### Pass 6: Layout & Information Architecture
- **Hero actions:** Add a button row beneath the Hero title/role:
  - Primary: `<a href="#contact" class="btn-primary">Request a quote</a>` (`background: var(--fg); color: var(--bg)`)
  - Secondary: `<a href="#work" class="btn-secondary">View work</a>` (`background: var(--surface); border: 1px solid var(--line-strong)`)
- **Mobile nav:** Remove `.hide-sm` from `About` (`index.html:70`) so all 4 sections (`About`, `Services`, `Work`, `Contact`) remain reachable on mobile.
- **Project pacing:** Keep full-stage showcase sections for flagship work (**Katana Pack**, **Valkyren Survival**, **Breeze Bedrock**, **CNMB Arena**), and combine smaller first-proof repos (**Kit Starter**, **Welcome Bot**) into a clean 2-card "Open-source proofs" row so visitors don't fatigue scrolling through 9 full viewports.

### Pass 7: Component Details & Interactive States
- Give buttons/chips `border-radius: 6px` and project `.cover` / `.copy` cards `border-radius: 10px`.
- Add tactile press & keyboard focus states across all pages:
  ```css
  a:focus-visible, button:focus-visible {
    outline: 2px solid var(--accent);
    outline-offset: 3px;
  }
  .cta, .chip, .btn-primary, .btn-secondary {
    border-radius: 6px;
    transition: background-color 150ms var(--ease), border-color 150ms var(--ease), color 150ms var(--ease), transform 120ms var(--ease);
  }
  .cta:active, .chip:active, .btn-primary:active, .btn-secondary:active {
    transform: scale(0.98);
  }
  ```

### Pass 8: Visuals & Media Cleanup
- **`img/cover-breeze-bedrock.jpg`:** Replace the AI-generated red knight graphic with a real in-game screenshot of the Breeze PvP arena/lobby (matching the `alt` text).
- **`img/cover-welcome-bot.jpg`:** Crop out the Windows 11 taskbar and left Discord server column; export at `1280×660` showing the clean Discord embed on `#11141c`.
- **Valkyren Survival:** Capture and add `img/cover-valkyren.jpg` (e.g., side-by-side Java & Bedrock Geyser parity or the rebalanced crate UI).
- **`img/og-1200x630.png`:** Rebuild using `#0b0d14` background, the geometric block SVG mark, `DEV_JHNSLCC`, and `"Bedrock add-ons, Java resource packs & crossplay servers"`.

### Pass 9: Motion & Performance
- Delete `#loader` and `body.loading { overflow: hidden }`; fade `#gl` in with CSS (`opacity: 0` → `opacity: 1` over `400ms var(--ease)` when WebGL finishes setup).
- Remove `.scramble` listeners from `pointerenter` and IntersectionObserver text elements; optionally keep a subtle `350ms` scramble only on `#hud-section` when changing sections.
- Pause the Three.js render loop when the tab is hidden to save laptop/phone battery:
  ```js
  document.addEventListener("visibilitychange", () => {
    renderer.setAnimationLoop(document.hidden ? null : renderFrame);
  });
  ```

---

## 4. Verification Checklist Before Shipping

- [ ] `Geist` and `Geist Mono` load cleanly in DevTools Network tab (no fallback to `Segoe UI` / `Consolas`)
- [ ] `img/logo.png` (AI robot helmet) is replaced everywhere by the flat geometric block SVG
- [ ] `index.html`, `/katana/`, and `/valkyren/` share the same `:root` color tokens and typography
- [ ] Every spacing value sits on the `4px` grid and buttons have `:hover`, `:focus-visible`, and `:active` states
- [ ] All muted text and badges meet WCAG 2.1 AA (`>= 4.5:1`) contrast after alpha compositing
- [ ] Numeric counters (`Y 064`, `01 / 06`, `2026`, stats) use `font-variant-numeric: tabular-nums`
- [ ] `cover-breeze-bedrock.jpg` has no AI-baked text, `cover-welcome-bot.jpg` has no Windows taskbar, and `Valkyren Survival` has a cover image
- [ ] Hero has an immediate primary CTA (`Request a quote`) and page scroll is never blocked by a fake loader
- [ ] Hovering links, buttons, or the email address never scrambles the text into unreadable glyphs
- [ ] Running `npx -y unslop-mcp@latest audit .` reports zero `ERROR` contrast failures
