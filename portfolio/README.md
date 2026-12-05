# Portfolio (Next.js)

A one-page scroll portfolio. The site was swapped in from `portfolio.zip` on
2026-11-15; the previous pixel-room site is gone from this folder but still
recoverable in git at commit `773604b`.

## Run it

    cd portfolio
    npm install
    npm run dev          # http://localhost:3000

`npm run build && npm start` for a production build.

## What's on the page

| Section | Component | Driven by |
| --- | --- | --- |
| Hero lanyard ID card (draggable, spring physics) | `components/Lanyard.js` | `profile.name`, `profile.role`, `profile.photo` |
| Skills ticker line | `app/page.js` | `skills` |
| 01 About | `app/page.js` | `profile.about` |
| 02 What I do (spotlight cards) | `components/Spotlight.js` | `services` |
| 03 Selected work (sideways on scroll) | `app/page.js` | `projects` |
| 04 Skills chips | `app/page.js` | `skills` |
| 05 Journey (self-drawing timeline) | `app/page.js` | `journey` |
| 06 Get in touch + copy email | `components/CopyEmail.js` | `profile.email`, `profile.links` |

## Motion

GSAP + ScrollTrigger (`components/ScrollEffects.js`). One authored moment, then
quiet supporting states:

| What | How |
| --- | --- |
| Hero hold | pinned for 85 % of a viewport while the badge leans, the straps go taut and the room pulls away |
| The turn | a `badge:side` event flips the card to its back as the hold passes the midpoint, and back again on the way up |
| Pointer parallax | `gsap.quickTo` on `.id-card__tilt`, ±12° horizontally, ±9° vertically, heavily damped |
| The rig | while the card turns, the clip foreshortens (`scaleX` from 1 to 0.28) and the specular band sweeps across the silver, driven from the same frame loop as the swing |
| Work track | scrubbed sideways with the section, pinned by the CSS sticky it already had |
| Entrances | `ScrollTrigger.batch` — a capped 60 ms stagger when items arrive as a group, once |
| Journey line | `scaleY` on the accent rule, scrubbed to the list |
| Read-out bar | the 2 px accent line at the top, scrubbed to document progress |

`prefers-reduced-motion` skips all of it: no pin, no parallax, no scrub, and the
card changes sides instantly.

## Editing

- **Content:** `app/data.js` — the only file you normally touch. `profile.tagline`
  and each project's `color` are no longer rendered (the cards are neutral
  surfaces); either fill them in or ignore them.
- **Photo:** drop a square image in `public/` (e.g. `public/photo.jpg`) and set
  `photo: "/photo.jpg"` in `app/data.js`. Without it the card shows a placeholder
  silhouette.
- **Tab title / description:** `app/layout.js`, built from `profile.name` and
  `profile.role`.
- **Type:** Geist Sans and Geist Mono, self-hosted through the `geist` package
  (no runtime font requests). Swap the imports in `app/layout.js` to change them.
- **Colors:** the token block at the top of `app/globals.css` — `--bg`, `--surface`,
  `--text`, `--text-2`, `--text-3`, `--line`, `--accent`. Every pair currently
  clears WCAG AA on its surface.
- **Deploy:** push to GitHub and import the repo at vercel.com, or run
  `npm run build` and host the output anywhere Node runs.

## Design notes

The unslop direction: *a studio ID badge, hung in a dark room* — precise and
technical, one warm-red object on a graphite ramp, with the badge as the only
saturated thing on the page. Section numbers in mono (01–05) echo the badge's
serial print. Everything else is a hairline, a surface step, or type.
