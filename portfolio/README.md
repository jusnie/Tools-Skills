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
| Skills marquee | `app/page.js` | `skills` |
| About me | `app/page.js` | `profile.about` |
| What I do (spotlight cards) | `components/Spotlight.js` | `services` |
| Selected work (sideways on scroll) | `app/page.js` | `projects` |
| Skills chips | `app/page.js` | `skills` |
| My journey (self-drawing timeline) | `app/page.js` | `journey` |
| Contact + copy email | `components/CopyEmail.js` | `profile.email`, `profile.links` |

Scroll motion, the progress bar, reveal animations and the timeline fill all
live in `components/ScrollEffects.js`, and `prefers-reduced-motion` turns them
off.

## Editing

- **Content:** `app/data.js` — the only file you normally touch.
- **Photo:** drop a square image in `public/` (e.g. `public/photo.jpg`) and set
  `photo: "/photo.jpg"` in `app/data.js`. Without it the card shows a placeholder
  silhouette.
- **Tab title / description:** `app/layout.js`.
- **Colors:** `:root` in `app/globals.css` (`--bg`, `--text`, `--muted`,
  `--accent`).
- **Deploy:** push to GitHub and import the repo at vercel.com, or run
  `npm run build` and host the output anywhere Node runs.
