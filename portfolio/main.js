/* ============================================================
   Juanie Cuenca — portfolio scripts
   1. the wall clock and the day/night window (Asia/Manila)
   2. the hero: scroll zooms the room into the monitor
   3. then the same scroll walks the road, one layer at its own speed
   4. the mailbox at the end of the road opens the three letters
   ============================================================ */

(() => {
  'use strict';

  const svg = document.getElementById('scene');
  if (!svg) return;

  const reduce = window.matchMedia('(prefers-reduced-motion: reduce)');
  const clamp = (n, lo = 0, hi = 1) => Math.min(hi, Math.max(lo, n));
  const smooth = (t) => t * t * (3 - 2 * t);

  /* ---------------- 1. Philippine time, wherever you are reading this ---------- */

  const setDigits = (group, value) => {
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
  const hudClock = document.getElementById('hud-clock');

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
    if (hudClock) hudClock.textContent = `${two(hour)}:${two(minute)}`;
    setDigits(hourGroup, two(hour));
    setDigits(minuteGroup, two(minute));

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

  /* ---------------- 2. the mailbox ---------------- */

  const mailbox = document.getElementById('mailbox');
  const mail = document.getElementById('mail');
  const mailClose = document.getElementById('mail-close');
  const firstLetter = mail ? mail.querySelector('.letter') : null;

  const openMail = () => {
    if (!mail) return;
    mail.hidden = false;
    document.body.classList.add('is-mail');
    if (mailbox) mailbox.setAttribute('aria-expanded', 'true');
    if (firstLetter) firstLetter.focus();
  };

  const closeMail = () => {
    if (!mail || mail.hidden) return;
    mail.hidden = true;
    document.body.classList.remove('is-mail');
    if (mailbox) {
      mailbox.setAttribute('aria-expanded', 'false');
      mailbox.focus();
    }
  };

  if (mailbox) {
    mailbox.addEventListener('click', openMail);
    mailbox.addEventListener('keydown', (event) => {
      if (event.key === 'Enter' || event.key === ' ' || event.key === 'Spacebar') {
        event.preventDefault();
        openMail();
      }
    });
  }

  if (mailClose) mailClose.addEventListener('click', closeMail);
  if (mail) {
    // a click on the paper stays, a click on the dark closes
    mail.addEventListener('click', (event) => {
      if (event.target === mail) closeMail();
    });
    // picking a letter takes you there and shuts the box
    mail.addEventListener('click', (event) => {
      if (event.target.closest('.letter')) closeMail();
    });
  }

  document.addEventListener('keydown', (event) => {
    if (event.key === 'Escape') closeMail();
  });

  /* ---------------- 3. the zoom, then the walk ---------------- */

  const hero = document.querySelector('.hero');
  const sticky = hero ? hero.querySelector('.sticky') : null;
  const hills = document.getElementById('w-hills');
  const field = document.getElementById('w-field');
  const cursor = document.getElementById('cursor');
  const titleCard = document.getElementById('titlecard');
  const hudStage = document.getElementById('hud-stage');
  const journeyFill = document.getElementById('journey-fill');
  const journey = document.querySelector('.journey');
  const hint = document.getElementById('hint');
  const hintWalk = document.getElementById('hint-walk');
  const hintMail = document.getElementById('hint-mail');

  // the stage is 9:16 (see .scene in styles.css), and the room is drawn 1:1 in it
  const SCENE = { x: 0, y: 0, w: 180, h: 320 };
  const SCREEN = { x: 54, y: 122, w: 72, h: 42 };

  const FIELD_W = 288;              // world width of the ground layer, in units
  const TRAVEL = FIELD_W - SCREEN.w; // 216 units of road to walk
  const HILLS_PARALLAX = 0.45;

  // where the pointer stands: on the road while walking, on the box at the end
  const CURSOR_ROAD = [30, 32];
  const CURSOR_BOX = [277, 30];

  let framed = false;
  let parked = false;

  const draw = () => {
    framed = false;
    if (!hero) return;

    // the pinned screen is the unit, whatever the CSS measured it with
    const unit = (sticky ? sticky.offsetHeight : window.innerHeight) || 1;
    const { width, height } = svg.getBoundingClientRect();
    if (!width || !height) return;

    const aspect = width / height;
    const top = -hero.getBoundingClientRect().top;

    // 2a. zoom: one screen of scroll, room -> monitor
    const raw = reduce.matches ? 1 : clamp(top / unit);
    const p = smooth(raw);

    const startW = Math.max(SCENE.w, SCENE.h * aspect);
    const endW = Math.max(SCREEN.w, SCREEN.h * aspect);
    const w = startW * Math.pow(endW / startW, p);
    const k = startW === endW ? 1 : (startW - w) / (startW - endW);
    const cx0 = SCENE.x + SCENE.w / 2;
    const cy0 = SCENE.y + SCENE.h / 2;
    const cx = cx0 + (SCREEN.x + SCREEN.w / 2 - cx0) * k;
    const cy = cy0 + (SCREEN.y + SCREEN.h / 2 - cy0) * k;
    const h = w / aspect;
    svg.setAttribute('viewBox', `${cx - w / 2} ${cy - h / 2} ${w} ${h}`);

    // 2b. the walk: the next 0.9 of a screen of scroll carries you down the road
    const walked = reduce.matches
      ? clamp(top / (unit * 0.9))
      : clamp((top - unit) / (unit * 0.9));
    const pan = walked * TRAVEL;

    if (field) field.style.transform = `translate(${-pan}px, 0)`;
    if (hills) hills.style.transform = `translate(${-pan * HILLS_PARALLAX}px, 0)`;

    if (cursor) {
      const atBox = walked > 0.96;
      if (atBox !== parked) {
        parked = atBox;
        cursor.style.transform = `translate(${(atBox ? CURSOR_BOX : CURSOR_ROAD).join('px, ')}px)`;
      }
    }

    // 2c. the game layer: the attract screen leaves, the stage label follows,
    // and the journey bar fills as the camera goes in and the road goes past
    if (titleCard) titleCard.style.opacity = String(clamp(1 - raw * 2.6));
    if (journeyFill) {
      journeyFill.style.width = `${Math.round((raw * 0.45 + walked * 0.55) * 100)}%`;
    }
    // the journey bar belongs to the game, not the attract screen
    if (journey) journey.style.opacity = String(clamp(raw * 6));
    if (hudStage) {
      const stage = walked > 0.96 ? '04 MAILBOX' : walked > 0 ? '03 LANE' : p > 0.55 ? '02 DESK' : '01 ROOM';
      if (hudStage.textContent !== stage) hudStage.textContent = stage;
    }

    // 2d. the three hints, one at a time
    // the attract screen carries the first prompt; this one takes over mid-zoom
    if (hint) {
      hint.style.opacity = String(clamp((raw - 0.22) * 5) * clamp((0.9 - raw) * 6));
    }
    if (hintWalk) hintWalk.style.opacity = String(raw > 0.92 && walked < 0.96 ? 1 : 0);
    if (hintMail) hintMail.style.opacity = String(walked > 0.96 ? 1 : 0);
  };

  const queue = () => {
    if (framed) return;
    framed = true;
    requestAnimationFrame(draw);
  };

  // park the pointer on the road before the first frame
  if (cursor) cursor.style.transform = `translate(${CURSOR_ROAD.join('px, ')}px)`;

  draw();
  window.addEventListener('scroll', queue, { passive: true });
  window.addEventListener('resize', queue);
  if (reduce.addEventListener) reduce.addEventListener('change', queue);
})();
