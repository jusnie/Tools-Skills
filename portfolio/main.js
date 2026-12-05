/* ============================================================
   Juanie Cuenca — portfolio scripts
   1. the wall clock and the day/night window (Asia/Manila)
   2. the hero: scroll zooms the room into the monitor
   3. once inside, every scroll step walks the pointer folder to folder
   ============================================================ */

(() => {
  'use strict';

  const svg = document.getElementById('scene');
  if (!svg) return;

  const reduce = window.matchMedia('(prefers-reduced-motion: reduce)');

  /* ---------------- 1. Philippine time, wherever you are reading this ---------- */

  const digits = (group, value) => {
    if (!group) return;
    while (group.firstChild) group.removeChild(group.firstChild);
    [...value].forEach((ch, i) => {
      const use = document.createElementNS('http://www.w3.org/2000/svg', 'use');
      use.setAttribute('href', `#px-${ch}`);
      if (i) use.setAttribute('x', String(i * 6));
      group.appendChild(use);
    });
  };

  const hourGroup = document.getElementById('clock-h');
  const minuteGroup = document.getElementById('clock-m');
  const barClock = document.getElementById('bar-clock');

  const tick = () => {
    let hour = 0;
    let minute = 0;
    try {
      const parts = new Intl.DateTimeFormat('en-US', {
        timeZone: 'Asia/Manila',
        hour: '2-digit',
        minute: '2-digit',
        hourCycle: 'h23',
      }).formatToParts(new Date());
      const get = (type) => Number((parts.find((p) => p.type === type) || {}).value || 0);
      hour = get('hour');
      minute = get('minute');
    } catch {
      const now = new Date();
      hour = now.getHours();
      minute = now.getMinutes();
    }

    const two = (n) => String(n).padStart(2, '0');
    digits(hourGroup, two(hour));
    digits(minuteGroup, two(minute));
    if (barClock) barClock.textContent = `${two(hour)}:${two(minute)}`;

    // 6pm to 6am in Quezon City is night, so the window changes with the hour
    svg.classList.toggle('is-night', hour >= 18 || hour < 6);
    const pm = document.getElementById('ampm-pm');
    const am = document.getElementById('ampm-am');
    if (pm && am) {
      pm.style.display = hour >= 12 ? 'inline' : 'none';
      am.style.display = hour >= 12 ? 'none' : 'inline';
    }
  };

  tick();
  window.setInterval(tick, 15000);

  /* ---------------- 2. the folders and the pointer ---------- */

  const apps = [...svg.querySelectorAll('.app')];
  const cursor = document.getElementById('cursor');
  const status = document.getElementById('desk-status');
  const hint = document.getElementById('hint');
  const hintWalk = document.getElementById('hint-walk');

  let still = 0;            // set when the pointer was moved by hand, not by scroll

  // where the tip of the arrow sits for a given folder
  const slot = (el) => {
    const box = el.getBBox();
    return [box.x + box.width / 2 - 0.4, box.y + box.height * 0.58];
  };

  let current = -1;

  const park = (index, quiet) => {
    if (!apps.length || !cursor) return;
    const next = Math.max(0, Math.min(apps.length - 1, index));
    if (next === current) return;
    current = next;

    const [x, y] = slot(apps[next]);
    cursor.style.transform = `translate(${x}px, ${y}px)`;
    apps.forEach((el, i) => el.classList.toggle('is-active', i === next));
    if (status) status.textContent = apps[next].dataset.app || '';

    if (!quiet) {
      // a hover or a tab press should not be overruled by the next scroll event
      still = performance.now() + 1400;
    }
  };

  apps.forEach((el, i) => {
    el.addEventListener('mouseenter', () => park(i));
    el.addEventListener('focus', () => park(i));
  });

  /* ---------------- 3. the zoom, and the walk ---------- */

  const hero = document.querySelector('.hero');
  const sticky = hero ? hero.querySelector('.sticky') : null;
  const SCENE = { x: 6, y: 6, w: 208, h: 176 };
  const SCREEN = { x: 74, y: 50, w: 72, h: 42 };
  const clamp = (n, lo = 0, hi = 1) => Math.min(hi, Math.max(lo, n));
  const smooth = (t) => t * t * (3 - 2 * t);

  let framed = false;

  const draw = () => {
    framed = false;
    if (!hero) return;

    // the unit is the pinned screen itself, whatever unit the CSS used for it
    // (svh/dvh/px) — so the zoom and the walk stay in step on every platform
    const vh = (sticky ? sticky.offsetHeight : window.innerHeight) || 1;
    const { width, height } = svg.getBoundingClientRect();
    if (!width || !height) return;

    const aspect = width / height;
    const top = -hero.getBoundingClientRect().top;
    const raw = reduce.matches ? 1 : clamp(top / vh);
    const p = smooth(raw);

    // exponential width between the whole room and the monitor's picture, so the
    // zoom decelerates instead of crawling and then snapping
    const startW = Math.max(SCENE.w, SCENE.h * aspect);
    // contain-fit, so the whole screen lands in frame with the folders on it
    const endW = Math.max(SCREEN.w, SCREEN.h * aspect);
    const w = startW * Math.pow(endW / startW, p);
    const k = startW === endW ? 1 : (startW - w) / (startW - endW);
    const cx0 = SCENE.x + SCENE.w / 2;
    const cy0 = SCENE.y + SCENE.h / 2;
    const cx = cx0 + (SCREEN.x + SCREEN.w / 2 - cx0) * k;
    const cy = cy0 + (SCREEN.y + SCREEN.h / 2 - cy0) * k;
    const h = w / aspect;
    svg.setAttribute('viewBox', `${cx - w / 2} ${cy - h / 2} ${w} ${h}`);

    // one folder per tenth of a screen of extra scroll
    const walked = reduce.matches ? clamp(top / (vh * 0.9)) : clamp((top - vh) / (vh * 0.9));
    if (performance.now() > still) {
      park(Math.min(apps.length - 1, Math.floor(walked * apps.length)), true);
    }

    if (hint) hint.style.opacity = String(clamp(1 - raw * 5));
    if (hintWalk) {
      const show = raw > 0.92 && walked < 0.82 ? 1 : 0;
      hintWalk.style.opacity = String(show);
    }
  };

  const queue = () => {
    if (framed) return;
    framed = true;
    requestAnimationFrame(draw);
  };

  draw();
  window.addEventListener('scroll', queue, { passive: true });
  window.addEventListener('resize', queue);
  if (reduce.addEventListener) reduce.addEventListener('change', queue);
})();
