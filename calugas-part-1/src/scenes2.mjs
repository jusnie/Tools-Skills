// Plate-driven scenes: painted environment + animated vector figures + FX.
import { W, H, clamp, range, mulberry, ellipse, rgba } from './lib/core.mjs';
import { plate, ken } from './lib/plate.mjs';
import { dust, smokePlume, fireGlow, speedLines, grassField, glowPulse } from './lib/world.mjs';
import { shellBurst, dirtFountain, cookPot, crate, medal, starPath, fireUnder, phFlag, usFlag } from './lib/figures.mjs';
import { soldier, column } from './lib/figures2.mjs';
import { hook } from './scenes/act1.mjs';
import { cta } from './scenes/act3.mjs';

// ground lines (feet) per plate, tuned to each painted environment
const G = { p01: 1495, p02: 1440, p03: 1505, p04: 1500, p05: 1465, p06: 1495, p07: 1495, p08: 1515, p09: 1480 };

function plateBg(ctx, name, u, { from = 1.0, to = 1.04, panX = 0, panY = 0, cx = 0.5, cy = 0.5 } = {}) {
  const k = ken(u, { from, to, panX, panY });
  plate(ctx, name, { zoom: k.zoom, dx: k.dx, dy: k.dy, cx, cy });
}

function ember(ctx, x, y, t, seed, color = '#ffb066') {
  const r = mulberry(seed);
  for (let i = 0; i < 10; i++) {
    const p = ((t * (0.25 + r() * 0.4)) + i / 10) % 1;
    const px = x + (r() - 0.5) * 260 + Math.sin(p * 6 + i) * 18;
    const py = y - p * 420;
    ctx.globalAlpha = (1 - p) * 0.8;
    ctx.fillStyle = color;
    ctx.beginPath();
    ctx.arc(px, py, 2 + r() * 2.2, 0, Math.PI * 2);
    ctx.fill();
  }
  ctx.globalAlpha = 1;
}

function tint(ctx, color, alpha) {
  ctx.fillStyle = rgba(color, alpha);
  ctx.fillRect(0, 0, W, H);
}

/* 1 hook — painted dusk, near-black silhouette, flag band */
export const hookScene = (ctx, { t, u }) => {
  plate(ctx, 'p05_gun', { zoom: 1.12 + u * 0.05, cx: 0.5, cy: 0.62 });
  ctx.fillStyle = 'rgba(8,10,18,0.55)';
  ctx.fillRect(0, 0, W, H);
  // soft tricolour glow behind the figure
  const band = ctx.createLinearGradient(0, 820, 0, 1500);
  band.addColorStop(0, 'rgba(28,64,160,0.0)');
  band.addColorStop(0.18, 'rgba(28,64,160,0.55)');
  band.addColorStop(0.55, 'rgba(240,240,232,0.16)');
  band.addColorStop(1, 'rgba(190,30,40,0.42)');
  ctx.save();
  ctx.globalAlpha = 0.75;
  ctx.fillStyle = band;
  ctx.fillRect(0, 820, W, 700);
  ctx.restore();
  ctx.fillStyle = 'rgba(6,8,14,0.3)';
  ctx.fillRect(0, 0, W, H);
  // silhouette
  ctx.save();
  ctx.filter = 'none';
  soldier(ctx, 540, 1545, 560, {
    pose: 'stand', t, palette: { uniform: '#0b0f16', uniformDark: '#070a10', pants: '#0b0f16', pantsDark: '#070a10', helmet: '#0b0f16', helmetDark: '#070a10', boot: '#05070b', skin: '#0b0f16', skinDark: '#070a10' },
    ladle: true, outline: false, face: false, rim: { color: '#ffce7a', a: 0.5 },
  });
  ctx.restore();
  dust(ctx, { y: 900, h: 900, count: 30, t, seed: 3, color: '#ffcf9a', alpha: 0.22, size: 2.6 });
};

/* 2 globe */
export const globe2 = (ctx, { t, u }) => {
  plateBg(ctx, 'p10_globe', u, { from: 1.02, to: 1.12, cx: 0.5, cy: 0.62 });
  // marker over the Philippines
  const px = 592, py = 1128;
  const pulse = 1 + Math.sin(t * 4) * 0.18;
  ctx.save();
  ctx.strokeStyle = 'rgba(242,176,30,0.9)';
  ctx.lineWidth = 4;
  ctx.beginPath();
  ctx.arc(px, py, 26 * pulse, 0, Math.PI * 2);
  ctx.stroke();
  ctx.globalAlpha = 0.35;
  ctx.beginPath();
  ctx.arc(px, py, 52 * pulse, 0, Math.PI * 2);
  ctx.stroke();
  ctx.restore();
  ctx.fillStyle = '#f2b01e';
  ctx.beginPath();
  ctx.arc(px, py, 9, 0, Math.PI * 2);
  ctx.fill();
  dust(ctx, { y: 300, h: 1400, count: 26, t, seed: 41, color: '#bcd8ff', alpha: 0.22, size: 2 });
};

/* 3 bataan — satellite push-in (uses zoomed plate until the map plate lands) */
export const bataan2 = (ctx, { t, u }) => {
  plate(ctx, 'p10_globe', { zoom: 3.6 + u * 0.25, dx: 60 * u, cx: 0.56, cy: 0.63 });
  tint(ctx, '#04121c', 0.45);
  // red target ring + callout on Luzon
  const x = 668, y = 1240;
  ctx.save();
  ctx.strokeStyle = '#ff4b3e';
  ctx.lineWidth = 5;
  ctx.globalAlpha = 0.85;
  ctx.beginPath();
  ctx.ellipse(x, y, 74, 70, 0, 0, Math.PI * 2);
  ctx.stroke();
  ctx.globalAlpha = 0.35 + Math.sin(t * 3) * 0.12;
  ctx.beginPath();
  ctx.ellipse(x, y, 104, 98, 0, 0, Math.PI * 2);
  ctx.stroke();
  ctx.restore();
  ctx.strokeStyle = 'rgba(255,232,200,0.9)';
  ctx.lineWidth = 3;
  ctx.beginPath();
  ctx.moveTo(x + 56, y - 56);
  ctx.lineTo(x + 150, y - 150);
  ctx.lineTo(x + 330, y - 150);
  ctx.stroke();
  ctx.fillStyle = '#fff8ea';
  ctx.font = '600 30px OswaldBold';
  ctx.textAlign = 'left';
  ctx.fillText('BATAAN', x + 156, y - 106);
  // pin at the ring edge
  const bobY = y - 96 + Math.sin(t * 3) * 5;
  ctx.fillStyle = '#e8322c';
  ctx.strokeStyle = '#fff1dc';
  ctx.lineWidth = 3;
  ctx.beginPath();
  ctx.arc(x + 150, bobY, 18, 0, Math.PI * 2);
  ctx.fill();
  ctx.stroke();
  ctx.fillStyle = '#ffe9c4';
  ctx.beginPath();
  ctx.arc(x + 150, bobY, 6, 0, Math.PI * 2);
  ctx.fill();
};

/* 4 scouts */
export const scouts2 = (ctx, { t, u }) => {
  plateBg(ctx, 'p01_parade', u, { from: 1.02, to: 1.09, panX: -30 });
  column(ctx, { x0: 180, x1: 940, y: G.p01 - 120, n: 9, h: 96, t, color: '#4a4436', speed: 0.5, seed: 3 });
  ctx.globalAlpha = 0.9;
  const men = [
    { x: 240, h: 300, ph: 0.0, pose: 'march' },
    { x: 430, h: 322, ph: 0.35, pose: 'march' },
    { x: 640, h: 306, ph: 0.7, pose: 'march' },
    { x: 850, h: 288, ph: 1.05, pose: 'march' },
  ];
  for (const m of men) {
    soldier(ctx, m.x, G.p01 + (m.h - 300) * 0.02, m.h, {
      pose: m.pose, phase: m.ph, t, rifle: true, backpack: true,
      rim: { color: '#ffd9a0', a: 0.5 },
    });
  }
  ctx.globalAlpha = 1;
  dust(ctx, { y: 1200, h: 420, count: 40, t, seed: 12, color: '#ffe0b0', alpha: 0.26, size: 3 });
};

/* 5 fallback */
export const fallback2 = (ctx, { t, u }) => {
  plateBg(ctx, 'p04_ground', u, { from: 1.06, to: 1.0, panX: 60 });
  column(ctx, { x0: 60, x1: 1020, y: G.p04 - 90, n: 11, h: 88, t, color: '#3a3026', speed: 0.9, seed: 7 });
  soldier(ctx, 300, G.p04 - 6, 300, { pose: 'run', phase: 0, t, rifle: true, backpack: true, rim: { a: 0.4 } });
  soldier(ctx, 520, G.p04 + 2, 316, { pose: 'run', phase: 0.5, t, rifle: true, backpack: true, rim: { a: 0.4 } });
  dust(ctx, { y: 1150, h: 560, count: 54, t, seed: 21, color: '#e8c9a0', alpha: 0.3, size: 3.4 });
};

/* 6 shelled */
export const shelled2 = (ctx, { t, u }) => {
  plateBg(ctx, 'p02_shelled', u, { from: 1.0, to: 1.06, panY: 10 });
  const cyc = (t * 0.8) % 2;
  if (cyc < 0.5) {
    const p = cyc / 0.5;
    shellBurst(ctx, 250 + p * 40, 1240 - p * 40, 90 + p * 150, p, 3);
    dirtFountain(ctx, 250, 1300, 150 + p * 220, 90, p, 4, '#4a3a2c');
  }
  if (((t * 0.8) + 0.9) % 2 < 0.45) {
    const p = (((t * 0.8) + 0.9) % 2) / 0.45;
    shellBurst(ctx, 790, 1210, 70 + p * 130, p, 9);
  }
  ember(ctx, 420, 1380, t, 5);
  soldier(ctx, 600, G.p02, 300, { pose: 'kneel', phase: 0.2, t, rifle: true, rim: { color: '#ffb066', a: 0.7 } });
  soldier(ctx, 760, G.p02 - 4, 286, { pose: 'kneel', phase: 0.8, t, rifle: true, rim: { color: '#ffb066', a: 0.6 } });
  dust(ctx, { y: 900, h: 900, count: 46, t, seed: 33, color: '#ffcfa0', alpha: 0.3, size: 3 });
};

/* 7 cooking */
export const cooking2 = (ctx, { t, u }) => {
  plateBg(ctx, 'p03_camp', u, { from: 1.0, to: 1.08, panX: -20 });
  const gx = 300, gy = G.p03 + 40;
  crate(ctx, 120, G.p03 - 40, 110, 84, '#5a4a34');
  fireGlow(ctx, { x: gx + 40, y: gy - 60, r: 250, t, seed: 12, color: '#ffb066' });
  cookPot(ctx, gx + 40, gy - 20, 0.8, { t });
  fireUnder(ctx, gx + 40, gy, 0.7, t, 6);
  soldier(ctx, gx - 30, gy, 330, { pose: 'stand', t, apron: true, ladle: true, rim: { color: '#ffc27a', a: 0.6 } });
  soldier(ctx, gx + 300, gy + 4, 300, { pose: 'stand', t, phase: 1.2, rifle: true, rim: { color: '#ffc27a', a: 0.45 } });
  soldier(ctx, gx + 420, gy + 8, 292, { pose: 'stand', t, phase: 2.4, rifle: true, rim: { color: '#ffc27a', a: 0.4 } });
  smokePlume(ctx, { x: gx + 30, y: gy - 30, t, seed: 17, color: '#cfc7bb', w: 46, h: 330, alpha: 0.2, drift: 26 });
};

/* 8 silent */
export const silent2 = (ctx, { t, u }) => {
  plateBg(ctx, 'p02_shelled', u, { from: 1.08, to: 1.0, panX: 20 });
  tint(ctx, '#1b1f38', 0.34);
  ctx.globalCompositeOperation = 'saturation';
  ctx.fillStyle = 'rgba(40,50,80,0.55)';
  ctx.fillRect(0, 0, W, H);
  ctx.globalCompositeOperation = 'source-over';
  smokePlume(ctx, { x: 420, y: 1180, t, seed: 23, color: '#6a6a78', w: 150, h: 620, alpha: 0.24, drift: 60 });
  smokePlume(ctx, { x: 760, y: 1160, t, seed: 29, color: '#5c5c6a', w: 120, h: 540, alpha: 0.2, drift: 44 });
  soldier(ctx, 560, G.p02 + 8, 330, { pose: 'listen', t, rifle: true, rim: { color: '#b9caff', a: 0.5 } });
  // fading listening rings
  for (let i = 0; i < 3; i++) {
    const p = ((t * 0.5) + i / 3) % 1;
    ctx.strokeStyle = `rgba(200,220,255,${0.22 * (1 - p)})`;
    ctx.lineWidth = 3;
    ctx.beginPath();
    ctx.arc(560, G.p02 - 300, 40 + p * 260, 0, Math.PI * 2);
    ctx.stroke();
  }
  ember(ctx, 300, 1300, t * 0.5, 51, '#9fb4d8');
};

/* 9 sixteen */
export const sixteen2 = (ctx, { t, u }) => {
  plateBg(ctx, 'p01_parade', u, { from: 1.04, to: 1.1, cy: 0.56 });
  tint(ctx, '#3a1e12', 0.3);
  const men = [];
  for (let i = 0; i < 6; i++) men.push({ x: 190 + i * 145, h: 270 + (i % 3) * 16, ph: i * 0.4 });
  for (const m of men) {
    soldier(ctx, m.x, G.p01, m.h, { pose: 'cheer', phase: m.ph, t, rifle: false, rim: { color: '#ffb066', a: 0.5 } });
  }
  column(ctx, { x0: 120, x1: 980, y: G.p01 - 130, n: 10, h: 102, t, color: '#3b3326', speed: 0.15, seed: 11 });
  dust(ctx, { y: 1200, h: 400, count: 30, t, seed: 61, color: '#ffd2a0', alpha: 0.2, size: 3 });
};

/* 10 barrage */
export const barrage2 = (ctx, { t, u }) => {
  plateBg(ctx, 'p04_ground', u, { from: 1.0, to: 1.05, panX: -40 });
  const r = mulberry(77);
  for (let i = 0; i < 3; i++) {
    const p = ((t * 0.9) + i * 0.33) % 1;
    if (p < 0.55) {
      const bx = 160 + i * 330 + Math.sin(i * 2 + t) * 20;
      shellBurst(ctx, bx, 1200 - i * 30, 70 + p * 120, p, 12 + i);
      dirtFountain(ctx, bx, 1290, 120 + p * 200, 80, p, 13 + i, '#4a3a2c');
    }
  }
  soldier(ctx, 360, G.p04 + 6, 286, { pose: 'run', phase: 0, t, rifle: true, rim: { color: '#ffb066', a: 0.55 } });
  soldier(ctx, 520, G.p04, 300, { pose: 'run', phase: 0.35, t, rifle: true, backpack: true, rim: { color: '#ffb066', a: 0.55 } });
  soldier(ctx, 690, G.p04 + 4, 280, { pose: 'run', phase: 0.7, t, rifle: true, rim: { color: '#ffb066', a: 0.5 } });
  dust(ctx, { y: 1150, h: 560, count: 48, t, seed: 71, color: '#e8c9a0', alpha: 0.3, size: 3.2 });
};

/* 11 didnt */
export const didnt2 = (ctx, { t, u }) => {
  plateBg(ctx, 'p04_ground', u, { from: 1.05, to: 1.0, panX: 30 });
  tint(ctx, '#221233', 0.4);
  // two turning back, smaller and dimmer, behind
  ctx.globalAlpha = 0.5;
  soldier(ctx, 170, G.p04 - 40, 224, { pose: 'run', facing: -1, phase: 0.6, t, rifle: true });
  soldier(ctx, 372, G.p04 - 26, 210, { pose: 'run', facing: -1, phase: 1.1, t, rifle: true });
  ctx.globalAlpha = 1;
  soldier(ctx, 690, G.p04, 330, { pose: 'run', facing: 1, phase: 0, t, rifle: true, backpack: true, rim: { color: '#ffb066', a: 0.75 } });
  dust(ctx, { y: 1150, h: 560, count: 40, t, seed: 81, color: '#c9b0d8', alpha: 0.24, size: 3 });
};

/* 12 gun */
export const gun2 = (ctx, { t, u }) => {
  plateBg(ctx, 'p05_gun', u, { from: 1.03, to: 1.1, panX: -20 });
  const gx = 520, gy = G.p05 - 30;
  // muzzle flash + recoil puff
  const cyc = (t * 1.1) % 1.6;
  if (cyc < 0.3) {
    const p = cyc / 0.3;
    shellBurst(ctx, 860, 760, 50 + p * 150, p, 27, '#ffe6a0');
  }
  smokePlume(ctx, { x: 800, y: 800, t, seed: 31, color: '#cfc3b0', w: 90, h: 420, alpha: 0.18, drift: 70 });
  soldier(ctx, gx - 120, gy + 6, 300, { pose: 'aim', phase: 0.3, t, rim: { color: '#ffd9a0', a: 0.6 } });
  soldier(ctx, gx + 150, gy, 292, { pose: 'dig', phase: 0.9, t, rifle: true, rim: { color: '#ffd9a0', a: 0.6 } });
  ember(ctx, 700, 1300, t, 37, '#ffd9a0');
  dust(ctx, { y: 1100, h: 480, count: 34, t, seed: 91, color: '#ffd2a0', alpha: 0.26, size: 3 });
};

/* 13 dinner */
export const dinner2 = (ctx, { t, u }) => {
  plateBg(ctx, 'p03_camp', u, { from: 1.06, to: 1.0, panX: 26 });
  const gx = 330, gy = G.p03 + 40;
  fireGlow(ctx, { x: gx + 40, y: gy - 60, r: 270, t, seed: 13, color: '#ffb066' });
  cookPot(ctx, gx + 40, gy - 20, 0.8, { t });
  fireUnder(ctx, gx + 40, gy, 0.7, t, 7);
  soldier(ctx, gx - 30, gy, 330, { pose: 'stand', t, apron: true, ladle: true, rim: { color: '#ffc27a', a: 0.65 } });
  soldier(ctx, gx + 300, gy + 4, 300, { pose: 'stand', t, phase: 1.4, rifle: true, rim: { color: '#ffc27a', a: 0.45 } });
  soldier(ctx, gx + 420, gy + 8, 292, { pose: 'stand', t, phase: 2.6, rifle: true, rim: { color: '#ffc27a', a: 0.4 } });
  smokePlume(ctx, { x: gx + 30, y: gy - 30, t, seed: 19, color: '#cfc7bb', w: 44, h: 340, alpha: 0.2, drift: 24 });
};

/* 14 buried */
export const buried2 = (ctx, { t, u }) => {
  plateBg(ctx, 'p06_road', u, { from: 1.0, to: 1.06, panX: -18 });
  column(ctx, { x0: 80, x1: 1000, y: G.p06 - 40, n: 12, h: 132, t, color: '#232a30', speed: 0.35, seed: 5 });
  soldier(ctx, 640, G.p06 - 6, 300, { pose: 'march', phase: 0.4, t, rifle: true, rim: { color: '#9fb4d8', a: 0.35 } });
  soldier(ctx, 820, G.p06, 288, { pose: 'march', phase: 1.4, t, rifle: true, rim: { color: '#9fb4d8', a: 0.3 } });
  dust(ctx, { y: 1150, h: 520, count: 36, t, seed: 43, color: '#c9d0d8', alpha: 0.2, size: 2.6 });

  // the order, half buried in the foreground
  ctx.save();
  ctx.translate(548, 1700);
  ctx.rotate(-0.1);
  ctx.fillStyle = 'rgba(0,0,0,0.42)';
  ctx.fillRect(-116, -66, 240, 152);
  ctx.fillStyle = '#efe9d6';
  ctx.beginPath();
  ctx.moveTo(-122, -74);
  ctx.lineTo(108, -66);
  ctx.lineTo(116, 60);
  ctx.lineTo(-110, 72);
  ctx.closePath();
  ctx.fill();
  ctx.strokeStyle = 'rgba(120,110,95,0.75)';
  ctx.lineWidth = 3;
  for (let i = 0; i < 5; i++) {
    ctx.beginPath();
    ctx.moveTo(-92, -44 + i * 22);
    ctx.lineTo(44 - (i % 2) * 34, -46 + i * 22);
    ctx.stroke();
  }
  ctx.fillStyle = '#b8232a';
  ctx.beginPath();
  ctx.arc(64, 28, 20, 0, Math.PI * 2);
  ctx.fill();
  ctx.fillStyle = 'rgba(255,244,222,0.92)';
  starPath(ctx, 64, 28, 11, 5, 5);
  ctx.fill();
  ctx.restore();

  // hands pushing dirt over it
  ctx.lineCap = 'round';
  for (const side of [-1, 1]) {
    ctx.strokeStyle = '#4a5136';
    ctx.lineWidth = 84;
    ctx.beginPath();
    ctx.moveTo(548 + side * 620, 1980);
    ctx.quadraticCurveTo(548 + side * 330, 1850, 548 + side * 170, 1722);
    ctx.stroke();
    ctx.strokeStyle = '#c08c5f';
    ctx.lineWidth = 58;
    ctx.beginPath();
    ctx.moveTo(548 + side * 208, 1758);
    ctx.lineTo(548 + side * 150, 1690);
    ctx.stroke();
    ctx.fillStyle = '#c08c5f';
    ellipse(ctx, 548 + side * 132, 1678, 48, 42, side * 0.3);
    ctx.fill();
  }
};

/* 15 escape */
export const escape2 = (ctx, { t, u }) => {
  plateBg(ctx, 'p07_mill', u, { from: 1.1, to: 1.02, panX: 24 });
  glowPulse(ctx, 800, 380, 420, '#bcd8ff', 0.14);
  soldier(ctx, 300, G.p07, 300, { pose: 'run', phase: 0, t, rim: { color: '#bcd8ff', a: 0.6 } });
  soldier(ctx, 470, G.p07 - 4, 288, { pose: 'run', phase: 0.6, t, rifle: true, rim: { color: '#bcd8ff', a: 0.5 } });
  dust(ctx, { y: 1150, h: 480, count: 30, t, seed: 57, color: '#a8c4e8', alpha: 0.2, size: 2.4 });
};

/* 16 medal */
export const medal2 = (ctx, { t, u }) => {
  plateBg(ctx, 'p08_ceremony', u, { from: 1.05, to: 1.12, cy: 0.55 });
  soldier(ctx, 430, G.p08, 330, { pose: 'salute', t, rim: { color: '#fff0c0', a: 0.5 } });
  soldier(ctx, 610, G.p08 + 2, 320, { pose: 'stand', t, phase: 1.2, rim: { color: '#fff0c0', a: 0.4 } });
  // the medal, glowing on his chest
  const mx = 442, my = G.p08 - 232;
  glowPulse(ctx, mx, my, 96, '#ffd27a', 0.45 + Math.sin(t * 3) * 0.1);
  medal(ctx, mx, my, 0.2, t);
  dust(ctx, { y: 900, h: 700, count: 26, t, seed: 67, color: '#fff4d0', alpha: 0.24, size: 2.4 });
};

/* 17 fifty */
export const fifty2 = (ctx, { t, u }) => {
  plateBg(ctx, 'p09_memorial', u, { from: 1.0, to: 1.07, cy: 0.52 });
  // one old soldier, small, walking the path
  ctx.globalAlpha = 0.92;
  soldier(ctx, 470, G.p09 - 10, 210, { pose: 'stand', t, hat: true, rim: { color: '#ffd9a0', a: 0.5 } });
  ctx.globalAlpha = 1;
  dust(ctx, { y: 1000, h: 600, count: 30, t, seed: 73, color: '#ffe6b0', alpha: 0.3, size: 2.6 });
  glowPulse(ctx, 640, 700, 520, '#ffd9a0', 0.16);
};

/* 18 cta */
export const cta2 = (ctx, o) => cta(ctx, o);

export const SCENES2 = {
  hook: hookScene,
  globe: globe2,
  bataan: bataan2,
  scouts: scouts2,
  fallback: fallback2,
  shelled: shelled2,
  cooking: cooking2,
  silent: silent2,
  sixteen: sixteen2,
  barrage: barrage2,
  didnt: didnt2,
  gun: gun2,
  dinner: dinner2,
  buried: buried2,
  escape: escape2,
  medal: medal2,
  fifty: fifty2,
  cta: cta2,
};
