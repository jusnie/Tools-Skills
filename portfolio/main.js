/* ============================================================
   Jusnie — portfolio scripts
   1. mobile menu   2. current section in the nav   3. copy email
   ============================================================ */

(() => {
  'use strict';

  /* ---------------- 0. the pointer: scroll and hover pick a folder ---------------- */

  const APPS = ['work', 'art', 'tools', 'about', 'contact'];

  // a desktop = a screen element with its own five folders and its own arrow
  const desktop = (screen) => {
    const cursor = screen.querySelector('.desk__cursor');
    const status = screen.parentElement.querySelector('.desk__status')
      || screen.querySelector('.desk__status');
    const items = [...screen.querySelectorAll('.app')];
    if (!cursor || items.length === 0) return null;

    let index = 0;

    const move = (i) => {
      index = Math.max(0, Math.min(items.length - 1, i));
      const item = items[index];
      const app = item.querySelector('img');

      // land the tip of the arrow just inside the folder, like a real pointer
      const x = item.offsetLeft + item.offsetWidth / 2 - 2;
      const y = item.offsetTop + (app ? app.offsetHeight * 0.62 : 15);
      cursor.style.transform = `translate(${x}px, ${y}px)`;

      items.forEach((el, n) => el.classList.toggle('app--active', n === index));
      if (status) status.textContent = APPS[index] || '';
    };

    // hover or keyboard focus parks the arrow on that folder
    items.forEach((el, n) => {
      el.addEventListener('mouseenter', () => move(n));
      el.addEventListener('focus', () => move(n));
    });

    return {
      move,
      get index() {
        return index;
      },
      count: items.length,
    };
  };

  // clock in the taskbar, Manila like the rest of the site
  const tickers = [...document.querySelectorAll('.desk__clock')];
  if (tickers.length) {
    const clock = () => {
      let now;
      try {
        now = new Intl.DateTimeFormat('en-GB', {
          timeZone: 'Asia/Manila',
          hour: '2-digit',
          minute: '2-digit',
          hourCycle: 'h23',
        }).format(new Date());
      } catch {
        now = new Date().toTimeString().slice(0, 5);
      }
      tickers.forEach((el) => { el.textContent = now; });
    };
    clock();
    window.setInterval(clock, 15000);
  }

  /* ---------------- 0b. the hero desktop follows the scroll ---------------- */

  const heroScreen = document.querySelector('#desk .desk__screen');
  const heroDesk = heroScreen ? desktop(heroScreen) : null;

  if (heroDesk) {
    let framed = false;

    // one folder per band of the first half-screen of scroll
    const frame = () => {
      framed = false;
      const span = Math.min(window.innerHeight * 0.55, 620);
      const raw = (window.scrollY - 24) / span;
      const p = Math.max(0, Math.min(0.999, raw));
      heroDesk.move(Math.floor(p * heroDesk.count));
    };

    const request = () => {
      if (framed) return;
      framed = true;
      requestAnimationFrame(frame);
    };

    window.addEventListener('scroll', request, { passive: true });
    window.addEventListener('resize', request);
    frame();
  }

  /* ---------------- 0c. boot screen: one folder per 20% of the real load ---------------- */

  const lift = document.getElementById('lift');

  if (lift) {
    const pct = document.getElementById('lift-pct');
    const bar = document.getElementById('lift-bar');
    const app = document.getElementById('lift-app');
    const bootScreen = lift.querySelector('.desk__screen');
    const boot = bootScreen ? desktop(bootScreen) : null;
    const items = bootScreen ? [...bootScreen.querySelectorAll('.app')] : [];

    // everything the first screen needs: wallpaper, folders, arrow, hero art
    const sources = [
      'assets/svg/scene-screen.svg',
      'assets/svg/cursor.svg',
      ...APPS.map((slug) => `assets/svg/app-${slug}.svg`),
      'assets/svg/sprite-avatar-full.svg',
    ];

    const images = sources.map((src) => {
      const img = new Image();
      img.src = src;
      return img;
    });

    let seen = false;
    try {
      seen = sessionStorage.getItem('lift-seen') === '1';
    } catch {
      seen = false;
    }

    const reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

    if (seen || reduce) {
      lift.remove();
      document.body.classList.remove('is-lifting');
    } else {
      const jobs = [
        ...images.map(
          (img) =>
            new Promise((resolve) => {
              if (img.complete) resolve();
              else {
                img.addEventListener('load', resolve, { once: true });
                img.addEventListener('error', resolve, { once: true });
              }
            })
        ),
        document.fonts && document.fonts.ready ? document.fonts.ready : Promise.resolve(),
        new Promise((resolve) => {
          if (document.readyState === 'complete') resolve();
          else window.addEventListener('load', resolve, { once: true });
        }),
      ];

      let done = 0;
      for (const job of jobs) job.then(() => { done += 1; });

      const MIN = 1900;
      const start = performance.now();
      let shown = -1;
      let finished = false;

      const draw = (p) => {
        const pc = Math.round(p * 100);
        if (pc !== shown) {
          pct.textContent = String(pc);
          bar.style.width = `${pc}%`;
          shown = pc;
        }

        // each fifth of the bar drops one folder onto the desktop
        const unlocked = Math.min(items.length, Math.floor(p * items.length + 0.0001));
        items.forEach((el, n) => el.classList.toggle('app--in', n < unlocked));

        if (boot && unlocked > 0) {
          boot.move(unlocked - 1);
          if (app) app.textContent = APPS[unlocked - 1];
        }
      };

      const finish = () => {
        if (finished) return;
        finished = true;
        draw(1);
        pct.textContent = '100';
        bar.style.width = '100%';
        lift.classList.add('lift--done');
        try {
          sessionStorage.setItem('lift-seen', '1');
        } catch {
          /* private mode, no matter */
        }
        window.setTimeout(() => {
          lift.remove();
          document.body.classList.remove('is-lifting');
        }, 300);
      };

      const ease = (t) => t * t * (3 - 2 * t);

      const tick = () => {
        const elapsed = performance.now() - start;
        const real = done / jobs.length;
        const ramp = ease(Math.min(1, elapsed / MIN));
        const p = Math.min(ramp, real >= 1 ? 1 : 0.92);

        draw(p);

        if (p >= 1) finish();
        else requestAnimationFrame(tick);
      };

      draw(0);
      requestAnimationFrame(tick);
      window.setTimeout(finish, 8000);
    }
  }

  /* ---------------- 1. mobile menu ---------------- */

  const menuToggle = document.querySelector('.nav__toggle');
  const menu = document.getElementById('nav-menu');

  if (menuToggle && menu) {
    const focusable = () => [...menu.querySelectorAll('a[href], button:not([disabled])')];

    const setOpen = (open) => {
      menuToggle.setAttribute('aria-expanded', String(open));
      menu.hidden = !open;
      if (open) {
        const [first] = focusable();
        if (first) first.focus();
      }
    };

    menuToggle.addEventListener('click', () => setOpen(menu.hidden));

    menu.addEventListener('click', (event) => {
      if (event.target.closest('a')) setOpen(false);
    });

    document.addEventListener('keydown', (event) => {
      if (menu.hidden) return;

      if (event.key === 'Escape') {
        setOpen(false);
        menuToggle.focus();
        return;
      }

      // keep Tab inside the open menu instead of wandering into the page behind it
      if (event.key === 'Tab') {
        const items = focusable();
        if (!items.length) return;
        const first = items[0];
        const last = items[items.length - 1];
        if (event.shiftKey && document.activeElement === first) {
          event.preventDefault();
          last.focus();
        } else if (!event.shiftKey && document.activeElement === last) {
          event.preventDefault();
          first.focus();
        }
      }
    });

    // a tap anywhere else puts the page back
    document.addEventListener('pointerdown', (event) => {
      if (menu.hidden) return;
      if (menu.contains(event.target) || menuToggle.contains(event.target)) return;
      setOpen(false);
    });

    window.addEventListener('resize', () => {
      if (window.innerWidth > 880 && !menu.hidden) setOpen(false);
    });
  }

  /* ---------------- 2. how far down the page you are ---------------- */

  const progress = document.getElementById('nav-progress');

  if (progress) {
    let queued = false;

    const paint = () => {
      queued = false;
      const doc = document.documentElement;
      const max = doc.scrollHeight - window.innerHeight;
      const ratio = max > 0 ? Math.min(1, Math.max(0, window.scrollY / max)) : 0;
      progress.style.width = `${(ratio * 100).toFixed(2)}%`;
    };

    const queue = () => {
      if (queued) return;
      queued = true;
      requestAnimationFrame(paint);
    };

    window.addEventListener('scroll', queue, { passive: true });
    window.addEventListener('resize', queue);
    paint();
  }

  /* ---------------- 3. current section in the nav ---------------- */

  const sectionLinks = [...document.querySelectorAll('.nav__links a[href^="#"]')];

  if (sectionLinks.length && 'IntersectionObserver' in window) {
    const mark = (id) => {
      sectionLinks.forEach((link) => {
        if (link.getAttribute('href') === `#${id}`) link.setAttribute('aria-current', 'true');
        else link.removeAttribute('aria-current');
      });
    };

    const spy = new IntersectionObserver(
      (entries) => {
        for (const entry of entries) {
          if (!entry.isIntersecting || !entry.target || !entry.target.id) continue;
          mark(entry.target.id);
        }
      },
      { rootMargin: '-30% 0px -55% 0px' }
    );

    for (const link of sectionLinks) {
      const section = document.querySelector(link.getAttribute('href'));
      if (section) spy.observe(section);
    }
  }

  /* ---------------- 4. copy email ---------------- */

  const copyButton = document.querySelector('[data-copy]');

  const copyStatus = document.getElementById('copy-status');

  if (copyButton && navigator.clipboard) {
    copyButton.addEventListener('click', async () => {
      try {
        await navigator.clipboard.writeText(copyButton.dataset.copy);
        copyButton.classList.add('is-done');
        if (copyStatus) copyStatus.textContent = `${copyButton.dataset.copy} copied to the clipboard`;
        window.setTimeout(() => {
          copyButton.classList.remove('is-done');
          if (copyStatus) copyStatus.textContent = '';
        }, 2400);
      } catch {
        if (copyStatus) copyStatus.textContent = 'Copying was blocked. Use the address above.';
      }
    });
  }
})();
