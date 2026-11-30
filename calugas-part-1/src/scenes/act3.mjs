// Beats 13-18: back to cooking, burying the order, the escape, the medal, the legacy, the CTA.
import { W, H, clamp, lerp, easeOut, rgba, mix, ellipse, roundRect, poly, mulberry } from '../lib/core.mjs';
import { sky, stars, sunDisc, clouds, ridge, palmTree, grassField, ground, groundShadow, dust, smokePlume, fireGlow, glowPulse, stage } from '../lib/world.mjs';
import { soldier, crowd, cookPot, fireUnder, crate, tent, phFlag, flatFlag, globe, medal, starPath, samatCross, riceMill } from '../lib/figures.mjs';

/* --------------------------------------------------------------- 13 dinner */
export function dinner(ctx, { t }) {
  stage(ctx, {
    top: '#1b2340', mid: '#3a3454', bot: '#7a515a',
    sunX: 0.5, sunY: 0.5, sunR: 0, rays: 0,
    cloudA: 0, haze: '#a06a4a', hazeA: 0.16,
    mountains: 2, mountainY: 0.6, mountainColor: '#2a2838', mountainColor2: '#1b1a26',
    groundY: 1290, gTop: '#4e3c38', gBot: '#181215', stars: 40, t,
  });

  palmTree(ctx, 96, 1300, 0.92, '#12101c', 1, t, 0.04);
  palmTree(ctx, 1008, 1310, 0.8, '#12101c', -1, t, 0.04);

  fireUnder(ctx, 320, 1560, 1.0, t, 11);
  const glow = ctx.createRadialGradient(320, 1540, 0, 320, 1540, 620);
  glow.addColorStop(0, 'rgba(255,160,80,0.2)');
  glow.addColorStop(1, 'rgba(255,160,80,0)');
  ctx.fillStyle = glow;
  ctx.fillRect(0, 900, W, 900);

  cookPot(ctx, 276, 1500, 1.16, { color: '#41463c', rim: '#2e332b', steam: 1, t });
  cookPot(ctx, 424, 1532, 0.9, { color: '#484d42', rim: '#33372e', steam: 0.7, t: t + 1.5 });
  crate(ctx, 140, 1600, 94, 60, '#4b3c2c');

  groundShadow(ctx, 610, 1824, 136, 22, 0.3);
  soldier(ctx, 610, 1822, 486, { pose: 'serve', facing: -1, apron: '#e9e0cd', rim: { color: '#ffb877', dx: -6, dy: -2 }, t });
  groundShadow(ctx, 838, 1816, 126, 20, 0.28);
  soldier(ctx, 838, 1814, 424, { pose: 'carry', facing: -1, t: t + 1, rim: { color: '#ffb877', dx: -6, dy: -2 } });
  soldier(ctx, 962, 1828, 410, { pose: 'carry', facing: -1, t: t + 2, palette: { uniformDark: '#5b6238' } });

  dust(ctx, { y: 1150, h: 640, count: 34, t, seed: 53, color: '#ffd7a8', alpha: 0.26, size: 2.4 });
  grassField(ctx, { y: 1876, color: 'rgba(16,12,18,0.7)', seed: 41, count: 38, t, minH: 20, maxH: 56 });
}

/* --------------------------------------------------------------- 14 buried */
export function buried(ctx, { t }) {
  stage(ctx, {
    top: '#28323d', mid: '#4b5a64', bot: '#93a1a6',
    sunX: 0.72, sunY: 0.4, sunR: 96, rays: 7, sunColor: '#dfe4dc', sunCore: '#f4f4e8', sunAlpha: 0.7,
    cloudA: 0, haze: '#c6ccc6', hazeA: 0.18,
    mountains: 2, mountainY: 0.56, mountainColor: '#3f4b53', mountainColor2: '#2c363d',
    groundY: 1230, gTop: '#4e4a44', gBot: '#22201e', t,
  });

  palmTree(ctx, 940, 1240, 0.7, '#2b3338', -1, t, 0.02);
  palmTree(ctx, 110, 1250, 0.62, '#2b3338', 1, t, 0.02);

  // the column, near-silhouette
  crowd(ctx, {
    x0: -40, x1: 1120, y: 1360, rows: 2, perRow: 9, h: 220, seed: 83, t,
    palette: { uniform: '#1c2429', uniformDark: '#141a1e', skin: '#20272c', pants: '#232b30', helmet: '#1a2126', boot: '#12171a' },
    pose: 'march', facing: 1, outline: false,
  });
  smokePlume(ctx, { x: 150, y: 1230, t, seed: 13, color: '#3a444a', w: 70, h: 420, alpha: 0.22, drift: 40 });

  // dark earth, filling the foreground
  const g = ctx.createLinearGradient(0, 1420, 0, 1920);
  g.addColorStop(0, '#514840');
  g.addColorStop(0.5, '#2a2421');
  g.addColorStop(1, '#141110');
  ctx.fillStyle = g;
  ctx.beginPath();
  ctx.moveTo(-20, 1920);
  ctx.lineTo(-20, 1480);
  ctx.quadraticCurveTo(300, 1418, 560, 1420);
  ctx.quadraticCurveTo(830, 1422, 1100, 1490);
  ctx.lineTo(1100, 1920);
  ctx.closePath();
  ctx.fill();
  // turned earth texture
  ctx.fillStyle = 'rgba(12,10,9,0.5)';
  for (let i = 0; i < 26; i++) {
    const x = (i * 137) % W;
    const y = 1500 + ((i * 71) % 380);
    ellipse(ctx, x, y, 40 + (i % 5) * 12, 12 + (i % 3) * 5);
    ctx.fill();
  }

  // the folded order, half covered
  ctx.save();
  ctx.translate(548, 1584);
  ctx.rotate(-0.1);
  ctx.fillStyle = 'rgba(0,0,0,0.45)';
  ctx.fillRect(-118, -70, 244, 156);
  ctx.fillStyle = '#efe9d6';
  ctx.beginPath();
  ctx.moveTo(-124, -78);
  ctx.lineTo(110, -70);
  ctx.lineTo(118, 62);
  ctx.lineTo(-112, 74);
  ctx.closePath();
  ctx.fill();
  ctx.strokeStyle = 'rgba(120,110,95,0.75)';
  ctx.lineWidth = 3;
  for (let i = 0; i < 6; i++) {
    ctx.beginPath();
    ctx.moveTo(-96, -50 + i * 20);
    ctx.lineTo(48 - (i % 2) * 40, -52 + i * 20);
    ctx.stroke();
  }
  ctx.fillStyle = '#b8232a';
  ctx.beginPath();
  ctx.arc(66, 30, 21, 0, Math.PI * 2);
  ctx.fill();
  ctx.fillStyle = 'rgba(255,244,222,0.92)';
  starPath(ctx, 66, 30, 12, 5, 5);
  ctx.fill();
  ctx.restore();

  // dirt being pushed over it
  ctx.fillStyle = '#241e1a';
  ctx.beginPath();
  ctx.moveTo(340, 1660);
  ctx.quadraticCurveTo(470, 1620, 560, 1666);
  ctx.quadraticCurveTo(680, 1620, 790, 1668);
  ctx.quadraticCurveTo(600, 1730, 340, 1660);
  ctx.fill();

  // hands
  ctx.lineCap = 'round';
  for (const side of [-1, 1]) {
    ctx.strokeStyle = '#59613f';
    ctx.lineWidth = 92;
    ctx.beginPath();
    ctx.moveTo(560 + side * 620, 1960);
    ctx.quadraticCurveTo(560 + side * 330, 1840, 560 + side * 168, 1712);
    ctx.stroke();
    ctx.strokeStyle = '#c08c5f';
    ctx.lineWidth = 62;
    ctx.beginPath();
    ctx.moveTo(560 + side * 210, 1748);
    ctx.lineTo(560 + side * 150, 1672);
    ctx.stroke();
    ctx.fillStyle = '#c08c5f';
    ellipse(ctx, 560 + side * 132, 1660, 52, 44, side * 0.3);
    ctx.fill();
    ctx.fillStyle = '#a97a50';
    for (let f = 0; f < 4; f++) {
      ctx.beginPath();
      ctx.arc(560 + side * (74 + f * 20), 1640 + f * 12, 13, 0, Math.PI * 2);
      ctx.fill();
    }
  }

  dust(ctx, { y: 1300, h: 520, count: 28, t, seed: 59, color: '#cfd2c8', alpha: 0.22, size: 2.6 });
  ctx.fillStyle = 'rgba(70,86,98,0.14)';
  ctx.fillRect(0, 0, W, H);
}

/* --------------------------------------------------------------- 15 escape */
export function escape(ctx, { t }) {
  sky(ctx, { top: '#03060d', mid: '#0a1828', bot: '#16334f', glow: '#2f6a92', glowColor: '#3c7fa8', horizon: 0.6 });
  stars(ctx, 67, t, 120, 0.8);

  const mg = ctx.createRadialGradient(760, 600, 40, 760, 600, 420);
  mg.addColorStop(0, 'rgba(220,240,255,0.32)');
  mg.addColorStop(1, 'rgba(220,240,255,0)');
  ctx.fillStyle = mg;
  ctx.fillRect(0, 0, W, H);
  ctx.fillStyle = '#eef6ff';
  ctx.beginPath();
  ctx.arc(760, 600, 92, 0, Math.PI * 2);
  ctx.fill();
  ctx.fillStyle = 'rgba(190,210,225,0.5)';
  for (const [cx, cy, r] of [[736, 576, 19], [790, 626, 27], [770, 566, 11]]) {
    ctx.beginPath();
    ctx.arc(cx, cy, r, 0, Math.PI * 2);
    ctx.fill();
  }

  ridge(ctx, { y: 1090, amp: 56, color: '#0a1626', seed: 91, phase: 1.4, base: 1320 });
  ground(ctx, { y: 1264, color: '#1e2f39', color2: '#0a1218', seed: 28, rough: 14 });

  riceMill(ctx, 140, 1280, 330, 300, '#0b141c');
  // moonlight pool on the ground
  const pool = ctx.createRadialGradient(700, 1600, 20, 700, 1600, 420);
  pool.addColorStop(0, 'rgba(190,220,255,0.16)');
  pool.addColorStop(1, 'rgba(190,220,255,0)');
  ctx.fillStyle = pool;
  ctx.fillRect(200, 1200, 900, 700);
  ctx.strokeStyle = 'rgba(16,32,36,0.9)';
  ctx.lineWidth = 4;
  for (let i = 0; i < 44; i++) {
    const x = 490 + i * 14 + Math.sin(i) * 10;
    const sway = Math.sin(t * 1.4 + i) * 14;
    ctx.beginPath();
    ctx.moveTo(x, 1440);
    ctx.quadraticCurveTo(x + sway * 0.5, 1330, x + sway, 1230 + (i % 5) * 20);
    ctx.stroke();
  }

  groundShadow(ctx, 520, 1826, 130, 22, 0.34);
  soldier(ctx, 520, 1824, 450, { pose: 'kneel', facing: 1, t, apron: '#d8cfbb', helmetOn: false, bandana: '#c8bfa8', rim: { color: '#bcd8f0', dx: 6, dy: -3 } });
  soldier(ctx, 880, 1820, 404, { pose: 'aim', facing: -1, uniform: '#16242a', uniformDark: '#101b20', skin: '#16242a', pants: '#16242a', boot: '#0d1518', helmet: '#16242a', rifle: true, rim: { color: '#8fbcd8', dx: 5, dy: -2 } });
  soldier(ctx, 980, 1840, 388, { pose: 'stand', facing: -1, uniform: '#16242a', uniformDark: '#101b20', skin: '#16242a', pants: '#16242a', boot: '#0d1518', helmet: '#16242a', rim: { color: '#8fbcd8', dx: 5, dy: -2 } });

  const r = mulberry(77);
  for (let i = 0; i < 20; i++) {
    const x = r() * W;
    const y = 1200 + r() * 520;
    const ph = t * (1.2 + r() * 2) + i;
    const a = 0.2 + 0.7 * Math.max(0, Math.sin(ph));
    glowPulse(ctx, x + Math.sin(t * 0.7 + i) * 24, y + Math.cos(t * 0.5 + i) * 14, 24, '#c8ffb0', a * 0.45);
  }

  ctx.save();
  ctx.globalCompositeOperation = 'lighter';
  const lr = ctx.createLinearGradient(140, 1000, 470, 1260);
  lr.addColorStop(0, 'rgba(180,220,255,0.12)');
  lr.addColorStop(1, 'rgba(180,220,255,0)');
  ctx.fillStyle = lr;
  ctx.fillRect(110, 960, 420, 380);
  ctx.restore();
  grassField(ctx, { y: 1860, color: 'rgba(6,14,18,0.85)', seed: 51, count: 46, t, minH: 28, maxH: 76 });
}

/* ---------------------------------------------------------------- 16 medal */
export function medalScene(ctx, { t }) {
  stage(ctx, {
    top: '#0f5488', mid: '#2f92bf', bot: '#a8d8e6',
    sunX: 0.5, sunY: 0.3, sunR: 0, rays: 0,
    cloudA: 0, haze: '#ffe4a0', hazeA: 0.16,
    mountains: 0, groundY: 1360, gTop: '#8a7850', gBot: '#3a3120', t,
  });

  // ceremonial rays
  ctx.save();
  ctx.translate(W / 2, 520);
  ctx.globalCompositeOperation = 'lighter';
  for (let i = 0; i < 16; i++) {
    const a = (i / 16) * Math.PI * 2 + t * 0.06;
    const g = ctx.createLinearGradient(0, 0, Math.cos(a) * 900, Math.sin(a) * 900);
    g.addColorStop(0, 'rgba(255,235,170,0.14)');
    g.addColorStop(1, 'rgba(255,235,170,0)');
    ctx.fillStyle = g;
    ctx.beginPath();
    ctx.moveTo(0, 0);
    ctx.lineTo(Math.cos(a - 0.06) * 1100, Math.sin(a - 0.06) * 1100);
    ctx.lineTo(Math.cos(a + 0.06) * 1100, Math.sin(a + 0.06) * 1100);
    ctx.closePath();
    ctx.fill();
  }
  ctx.restore();

  // flags behind the ceremony
  ctx.strokeStyle = '#6b6252';
  ctx.lineWidth = 7;
  ctx.beginPath();
  ctx.moveTo(210, 760);
  ctx.lineTo(210, 1400);
  ctx.stroke();
  phFlag(ctx, 216, 768, 168, 100, { t, wave: 0.85 });
  ctx.beginPath();
  ctx.moveTo(870, 760);
  ctx.lineTo(870, 1400);
  ctx.stroke();
  flatFlag(ctx, 'us', 876, 768, 168, 100);

  // grandstand band
  ctx.fillStyle = 'rgba(20,50,72,0.28)';
  ctx.fillRect(0, 1300, W, 200);

  const pin = Math.max(0, Math.sin(t * 1.1));
  groundShadow(ctx, 400, 1850, 140, 24, 0.28);
  groundShadow(ctx, 700, 1850, 140, 24, 0.28);
  soldier(ctx, 400, 1848, 480, { pose: 'stand', facing: 1, t, palette: { uniform: '#8a8f52', uniformDark: '#6b6f3d' }, rim: { color: '#ffe6a8', dx: -6, dy: -3 } });
  soldier(ctx, 700, 1848, 500, { pose: 'salute', facing: -1, t, palette: { uniform: '#4a5a7a', uniformDark: '#3a4762', pants: '#3d4a63', helmet: '#46506b' }, rim: { color: '#ffe6a8', dx: 6, dy: -3 } });

  ctx.save();
  ctx.translate(462, 1596);
  ctx.scale(0.46, 0.46);
  medal(ctx, 0, 0, 1, t);
  ctx.restore();
  glowPulse(ctx, 462, 1596, 170, '#ffe8a0', 0.2 + 0.1 * pin);

  dust(ctx, { y: 900, h: 700, count: 44, t, seed: 61, color: '#fff2cf', alpha: 0.36, size: 2.8 });
}

/* ---------------------------------------------------------------- 17 fifty */
export function fifty(ctx, { t }) {
  sky(ctx, { top: '#0d3b46', mid: '#2f8480', bot: '#b6d8c8', glow: '#ffe3a0', glowColor: '#ffd98a', horizon: 0.64 });
  sunDisc(ctx, { x: 540, y: 1220, r: 150, color: '#ffe0a0', core: '#fff6d8', t, rays: 16, rayColor: '#ffe9b8' });
  clouds(ctx, { y: 600, h: 200, color: '#d8f0e4', alpha: 0.14, t, seed: 25, speed: 6 });

  ctx.fillStyle = '#1d4a48';
  ctx.beginPath();
  ctx.moveTo(-40, H);
  ctx.lineTo(-40, 1520);
  ctx.quadraticCurveTo(280, 1300, 540, 1300);
  ctx.quadraticCurveTo(820, 1300, 1120, 1520);
  ctx.lineTo(1120, H);
  ctx.closePath();
  ctx.fill();
  ctx.fillStyle = '#2b615c';
  ctx.beginPath();
  ctx.moveTo(-40, H);
  ctx.lineTo(-40, 1580);
  ctx.quadraticCurveTo(300, 1400, 540, 1400);
  ctx.quadraticCurveTo(800, 1400, 1120, 1580);
  ctx.lineTo(1120, H);
  ctx.closePath();
  ctx.fill();

  samatCross(ctx, 540, 1372, 0.96);

  ctx.strokeStyle = '#8a8168';
  ctx.lineWidth = 7;
  ctx.beginPath();
  ctx.moveTo(210, 1560);
  ctx.lineTo(210, 1270);
  ctx.stroke();
  phFlag(ctx, 216, 1276, 128, 78, { t, wave: 0.8 });

  ctx.strokeStyle = 'rgba(18,58,58,0.6)';
  ctx.lineWidth = 5;
  for (let i = 0; i < 5; i++) {
    const bx = 170 + i * 88 + Math.sin(t * 0.5 + i) * 20;
    const by = 620 + i * 26 + Math.cos(t * 0.4 + i) * 10;
    const flap = Math.sin(t * 4 + i * 2) * 9;
    ctx.beginPath();
    ctx.moveTo(bx - 20, by + flap);
    ctx.quadraticCurveTo(bx, by - 11, bx, by);
    ctx.quadraticCurveTo(bx, by - 11, bx + 20, by + flap);
    ctx.stroke();
  }

  grassField(ctx, { y: 1830, color: 'rgba(10,44,42,0.8)', seed: 71, count: 52, t, minH: 28, maxH: 84 });
  dust(ctx, { y: 900, h: 680, count: 36, t, seed: 73, color: '#fff4cf', alpha: 0.26, size: 2.4 });
}

/* ------------------------------------------------------------------ 18 cta */
export function cta(ctx, { t }) {
  ctx.fillStyle = '#05070c';
  ctx.fillRect(0, 0, W, H);
  stars(ctx, 79, t, 90, 0.5);
  glowPulse(ctx, W / 2, 700, 1100, '#22365c', 0.13);
  glowPulse(ctx, W / 2, 1250, 800, '#4a3a1a', 0.07);
  ctx.save();
  ctx.globalAlpha = 0.05;
  globe(ctx, 1010, 1900, 300, { t, rot: t * 0.02, ocean: '#0e1c2c', land: '#22323f', landDark: '#182430', glow: '#3a6a92' });
  ctx.restore();
}
