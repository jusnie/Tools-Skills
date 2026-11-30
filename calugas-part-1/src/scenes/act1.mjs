// Beats 1-6: hook, globe, Bataan map, scouts, the retreat, the shelling.
import { W, H, clamp, lerp, easeOut, rgba, mix, ellipse, roundRect, poly, mulberry } from '../lib/core.mjs';
import { sky, stars, sunDisc, clouds, ridge, palmTree, grassField, ground, groundShadow, dust, smokePlume, glowPulse, stage } from '../lib/world.mjs';
import { soldier, crowd, howitzer, shellBurst, dirtFountain, tent, phFlag, globe, phMap, PH_ISLANDS, pin } from '../lib/figures.mjs';

const SIL = '#05070c';
const OLIVE = { uniform: '#8d9a5c', uniformDark: '#6b7440', helmet: '#7e8a4c', pants: '#cbb78d' };

/* ------------------------------------------------------------------ 1 hook */
export function hook(ctx, { t }) {
  sky(ctx, { top: '#03050a', mid: '#080e1a', bot: '#0d1726', glow: '#27406b', glowColor: '#3b5c96', horizon: 0.62 });

  ctx.save();
  ctx.globalAlpha = 0.32;
  phFlag(ctx, -70, 870, 1220, 430, { t, wave: 1.2 });
  ctx.restore();
  const fade = ctx.createLinearGradient(0, 700, 0, 1420);
  fade.addColorStop(0, 'rgba(3,5,10,0.95)');
  fade.addColorStop(0.24, 'rgba(3,5,10,0)');
  fade.addColorStop(0.76, 'rgba(3,5,10,0)');
  fade.addColorStop(1, 'rgba(3,5,10,0.95)');
  ctx.fillStyle = fade;
  ctx.fillRect(0, 700, W, 720);

  const cx = 540, feet = 1310, hh = 500;
  glowPulse(ctx, cx, feet - hh * 0.5, 420, '#f2b01e', 0.07 + 0.02 * Math.sin(t * 1.7));

  const sil = { uniform: '#f2b01e', uniformDark: '#f2b01e', helmet: '#f2b01e', skin: '#f2b01e', pants: '#f2b01e', boot: '#f2b01e' };
  for (const [dx, dy] of [[-9, -2], [9, 2], [0, -8]]) soldier(ctx, cx + dx, feet + dy, hh, { ...sil, alpha: 0.28, outline: false, pose: 'stand', ladle: true });
  soldier(ctx, cx, feet, hh, { uniform: SIL, uniformDark: SIL, helmet: '#0a0e15', skin: SIL, pants: SIL, boot: SIL, pose: 'stand', ladle: true, outline: false });

  const hz = ctx.createRadialGradient(cx, feet, 0, cx, feet, 600);
  hz.addColorStop(0, 'rgba(242,176,30,0.1)');
  hz.addColorStop(1, 'rgba(242,176,30,0)');
  ctx.fillStyle = hz;
  ctx.fillRect(0, 800, W, 900);

  dust(ctx, { y: 760, h: 780, count: 40, t, seed: 8, color: '#ffe6ad', alpha: 0.28, size: 2.4 });
}

/* ----------------------------------------------------------------- 2 globe */
export function globeScene(ctx, { t }) {
  sky(ctx, { top: '#04070f', mid: '#071526', bot: '#0a1e33', glow: '#1e5f8a', glowColor: '#2e7fb0', horizon: 0.68 });
  stars(ctx, 33, t, 120, 0.7);

  ctx.save();
  ctx.translate(540, 930);
  ctx.rotate(-0.26);
  for (let i = 0; i < 3; i++) {
    ctx.strokeStyle = `rgba(120,200,220,${0.09 - i * 0.02})`;
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.ellipse(0, 0, 450 + i * 44, 140 + i * 14, 0, 0, Math.PI * 2);
    ctx.stroke();
  }
  ctx.restore();

  globe(ctx, 540, 930, 330, { t, rot: 0.1 + t * 0.012, ocean: '#12496f', land: '#2f6b52', landDark: '#1d4a39', glow: '#57c8e8' });
  glowPulse(ctx, 548, 930, 380, '#6fe0c0', 0.1);
  phMap(ctx, { x: 548, y: 940, scale: 0.58, flag: true, stroke: 'rgba(255,255,255,0.92)' });

  const rr = 268 + 8 * Math.sin(t * 1.4);
  ctx.strokeStyle = 'rgba(255,255,255,0.2)';
  ctx.lineWidth = 3;
  ctx.setLineDash([14, 20]);
  ctx.beginPath();
  ctx.arc(548, 940, rr, t * 0.3, t * 0.3 + Math.PI * 1.55);
  ctx.stroke();
  ctx.setLineDash([]);

  ctx.strokeStyle = 'rgba(255,255,255,0.3)';
  ctx.lineWidth = 4;
  for (const [x, y, sx, sy] of [[110, 700, 1, 1], [970, 700, -1, 1], [110, 1220, 1, -1], [970, 1220, -1, -1]]) {
    ctx.beginPath();
    ctx.moveTo(x + 40 * sx, y);
    ctx.lineTo(x, y);
    ctx.lineTo(x, y + 40 * sy);
    ctx.stroke();
  }
}

/* ---------------------------------------------------------------- 3 bataan */
export function bataan(ctx, { t }) {
  sky(ctx, { top: '#05131a', mid: '#081f26', bot: '#0b2a2e', glow: '#0f4a44', glowColor: '#1d6b5c', horizon: 0.72 });
  ctx.strokeStyle = 'rgba(120,214,192,0.05)';
  ctx.lineWidth = 1;
  for (let x = 0; x < W; x += 72) {
    ctx.beginPath();
    ctx.moveTo(x, 0);
    ctx.lineTo(x, H);
    ctx.stroke();
  }
  for (let y = 0; y < H; y += 72) {
    ctx.beginPath();
    ctx.moveTo(0, y);
    ctx.lineTo(W, y);
    ctx.stroke();
  }
  stars(ctx, 44, t, 40, 0.25);

  const ox = 540, oy = 1000, s = 1.16;
  const TX = (px, py) => [ox + (px - 500) * s, oy + (py - 520) * s];
  glowPulse(ctx, ox, oy - 40, 480, '#5fe0c0', 0.07);

  phMap(ctx, { x: ox, y: oy, scale: s, fill: '#17564d', stroke: '#93ecd4', only: ['luzon'] });
  ctx.save();
  ctx.globalAlpha = 0.35;
  phMap(ctx, { x: ox, y: oy, scale: s * 0.99, fill: '#123c40', stroke: 'rgba(150,220,205,0.3)', only: ['mindoro', 'panay', 'negros', 'cebu', 'bohol', 'leyte', 'samar', 'mindanao', 'palawan'] });
  ctx.restore();

  const [lx, ly] = TX(505, 300);
  ctx.font = '600 46px OswaldBold';
  ctx.textAlign = 'center';
  ctx.fillStyle = 'rgba(255,255,255,0.9)';
  ctx.fillText('LUZON', lx, ly);

  const [mx, my] = TX(500, 445);
  ctx.fillStyle = '#ffffff';
  ctx.beginPath();
  ctx.arc(mx, my, 7, 0, Math.PI * 2);
  ctx.fill();
  ctx.font = '500 24px Oswald';
  ctx.fillStyle = 'rgba(255,255,255,0.78)';
  ctx.textAlign = 'left';
  ctx.fillText('MANILA', mx + 16, my + 8);

  const [bx, by] = TX(390, 592);
  ctx.strokeStyle = 'rgba(255,255,255,0.3)';
  ctx.lineWidth = 3;
  ctx.setLineDash([10, 12]);
  ctx.beginPath();
  ctx.moveTo(mx, my);
  ctx.quadraticCurveTo(bx + 170, by - 170, bx, by);
  ctx.stroke();
  ctx.setLineDash([]);
  pin(ctx, bx, by, 1.25, '#e8322c', t);

  ctx.font = '600 40px OswaldBold';
  const label = 'BATAAN';
  const lw = ctx.measureText(label).width;
  const lx2 = Math.max(70, bx - 50 - lw), ly2 = by - 66;
  ctx.fillStyle = 'rgba(6,18,22,0.9)';
  roundRect(ctx, lx2 - 18, ly2 - 34, lw + 36, 54, 4);
  ctx.fill();
  ctx.fillStyle = '#e8322c';
  ctx.fillRect(lx2 - 18, ly2 - 34, 6, 54);
  ctx.fillStyle = '#ffffff';
  ctx.fillText(label, lx2, ly2 + 4);

  const sy = ((t * 0.3) % 1) * H;
  const g = ctx.createLinearGradient(0, sy - 140, 0, sy + 140);
  g.addColorStop(0, 'rgba(140,240,220,0)');
  g.addColorStop(0.5, 'rgba(140,240,220,0.045)');
  g.addColorStop(1, 'rgba(140,240,220,0)');
  ctx.fillStyle = g;
  ctx.fillRect(0, sy - 140, W, 280);
}

/* ---------------------------------------------------------------- 4 scouts */
export function scouts(ctx, { t }) {
  stage(ctx, {
    top: '#c24a24', mid: '#f28a3e', bot: '#ffd9a4',
    sunX: 0.64, sunY: 0.56, sunR: 128, rays: 14, sunColor: '#ffd489', sunCore: '#fff7d6',
    cloudA: 0, haze: '#ff9e4c', hazeA: 0.42,
    mountains: 2, mountainY: 0.575, mountainColor: '#6b2f28', mountainColor2: '#4a1f1e',
    groundY: 1430, gTop: '#4a2f1c', gBot: '#180e08', t,
  });

  palmTree(ctx, 78, 1442, 1.12, '#1d100c', 1, t, 0.04);
  palmTree(ctx, 186, 1452, 0.8, '#180d09', -1, t, 0.05);
  palmTree(ctx, 1004, 1438, 1.0, '#1d100c', -1, t, 0.04);

  tent(ctx, 600, 1440, 200, 104, '#2b1a12', '#1e120c');
  tent(ctx, 810, 1446, 160, 86, '#241610', '#1a0f0a');

  // flagpole
  ctx.strokeStyle = '#6b5535';
  ctx.lineWidth = 8;
  ctx.beginPath();
  ctx.moveTo(1010, 1436);
  ctx.lineTo(1010, 1010);
  ctx.stroke();
  phFlag(ctx, 906, 1016, 150, 92, { t, wave: 0.8 });

  // ranks of recruits
  crowd(ctx, { x0: -40, x1: 1120, y: 1560, rows: 2, perRow: 6, h: 214, seed: 12, t, palette: OLIVE, outline: false });

  // the young Calugas saluting, front rank
  groundShadow(ctx, 320, 1800, 128, 22, 0.32);
  groundShadow(ctx, 480, 1802, 118, 20, 0.3);
  groundShadow(ctx, 660, 1806, 112, 18, 0.3);
  groundShadow(ctx, 820, 1804, 120, 20, 0.3);
  soldier(ctx, 320, 1800, 420, { pose: 'salute', facing: 1, t, rim: { color: '#ffd08a', dx: -5, dy: -2 } });
  soldier(ctx, 480, 1802, 392, { pose: 'stand', facing: 1, t, rim: { color: '#ffd08a', dx: -5, dy: -2 } });
  soldier(ctx, 660, 1806, 372, { pose: 'stand', hat: '#5e6b3c', helmetOn: false, facing: 1, rifle: true, rim: { color: '#ffd08a', dx: -5, dy: -2 } });
  soldier(ctx, 820, 1804, 402, { pose: 'stand', facing: -1, t, rim: { color: '#ffd08a', dx: 5, dy: -2 } });

  dust(ctx, { y: 940, h: 700, count: 48, t, seed: 3, color: '#fff2c8', alpha: 0.34, size: 2.6 });

  ctx.save();
  ctx.globalCompositeOperation = 'lighter';
  for (let i = 0; i < 4; i++) {
    const x = W * 0.64 + (i - 1.5) * 150;
    const g = ctx.createLinearGradient(x, H * 0.57, x + (i - 1.5) * 220, 1800);
    g.addColorStop(0, 'rgba(255,225,160,0.1)');
    g.addColorStop(1, 'rgba(255,225,160,0)');
    ctx.fillStyle = g;
    ctx.beginPath();
    ctx.moveTo(x - 42, H * 0.57);
    ctx.lineTo(x + 42, H * 0.57);
    ctx.lineTo(x + 300, 1800);
    ctx.lineTo(x - 190, 1800);
    ctx.closePath();
    ctx.fill();
  }
  ctx.restore();
  grassField(ctx, { y: 1860, color: 'rgba(64,44,24,0.5)', seed: 6, count: 40, t, minH: 16, maxH: 40 });
}

/* -------------------------------------------------------------- 5 fallback */
export function fallback(ctx, { t }) {
  stage(ctx, {
    top: '#b23a20', mid: '#e87038', bot: '#ffc282',
    sunX: 0.2, sunY: 0.5, sunR: 86, rays: 9, sunColor: '#ffcf88', sunCore: '#fff0c8',
    cloudA: 0, haze: '#ff9440', hazeA: 0.4,
    mountains: 2, mountainY: 0.57, mountainColor: '#652b22', mountainColor2: '#431d18',
    groundY: 1460, gTop: '#432a16', gBot: '#170d06', t,
  });

  smokePlume(ctx, { x: 250, y: 1250, t: t + 1, seed: 3, color: '#4a2a20', w: 120, h: 720, alpha: 0.45, drift: 50 });
  smokePlume(ctx, { x: 830, y: 1230, t: t + 4, seed: 7, color: '#3f2419', w: 150, h: 760, alpha: 0.4, drift: 60 });

  palmTree(ctx, 88, 1470, 1.0, '#301a11', 1, t, 0.05);
  palmTree(ctx, 1000, 1470, 0.86, '#2a150e', -1, t, 0.05);
  ctx.save();
  ctx.translate(560, 1478);
  ctx.rotate(0.36);
  palmTree(ctx, 0, 0, 0.6, '#251309', 1, t, 0.02);
  ctx.restore();

  crowd(ctx, { x0: -30, x1: 1120, y: 1580, rows: 2, perRow: 6, h: 224, seed: 31, t, palette: { uniform: '#7c7f46', uniformDark: '#5d5f34', pants: '#b3a077' }, pose: 'march', facing: -1, outline: false });

  groundShadow(ctx, 300, 1806, 132, 22, 0.3);
  groundShadow(ctx, 640, 1826, 140, 24, 0.3);
  soldier(ctx, 300, 1804, 420, { pose: 'march', facing: -1, phase: t * 4.2, t, rim: { color: '#ffbe7a', dx: 5, dy: -2 } });
  soldier(ctx, 640, 1824, 450, { pose: 'march', facing: -1, phase: t * 4.2 + 1.6, t, rifle: true, rim: { color: '#ffbe7a', dx: 5, dy: -2 } });
  soldier(ctx, 900, 1800, 398, { pose: 'carry', facing: -1, phase: t * 4.2 + 3, t, rim: { color: '#ffbe7a', dx: 5, dy: -2 } });

  dust(ctx, { y: 1240, h: 600, count: 55, t, seed: 14, color: '#ffd0a0', alpha: 0.32, size: 3 });
  grassField(ctx, { y: 1850, color: 'rgba(46,28,16,0.6)', seed: 17, count: 44, t, minH: 24, maxH: 64 });
}

/* --------------------------------------------------------------- 6 shelled */
export function shelled(ctx, { t }) {
  stage(ctx, {
    top: '#7a1610', mid: '#c03c18', bot: '#f08a3c',
    sunX: 0.78, sunY: 0.44, sunR: 74, rays: 6, sunColor: '#ffa55a', sunCore: '#ffdca0',
    cloudA: 0, haze: '#ff7a2c', hazeA: 0.42,
    mountains: 2, mountainY: 0.56, mountainColor: '#54170f', mountainColor2: '#360d0a',
    groundY: 1450, gTop: '#3d2517', gBot: '#140b07', t,
  });

  const b1 = (t * 0.7) % 1;
  shellBurst(ctx, 240 + 40 * Math.sin(t), 1000, 110 + b1 * 120, t, 3);
  const b2 = (t * 0.9 + 0.4) % 1;
  shellBurst(ctx, 880 + 30 * Math.cos(t * 1.3), 940, 95 + b2 * 130, t, 8);
  smokePlume(ctx, { x: 290, y: 1180, t, seed: 4, color: '#331612', w: 150, h: 800, alpha: 0.5, drift: 70 });
  smokePlume(ctx, { x: 820, y: 1150, t: t + 3, seed: 9, color: '#2a1210', w: 175, h: 860, alpha: 0.45, drift: 80 });

  palmTree(ctx, 66, 1462, 0.9, '#241010', 1, t, 0.02);
  ctx.save();
  ctx.translate(1020, 1478);
  ctx.rotate(0.45);
  palmTree(ctx, 0, 0, 0.72, '#220f0f', -1, t, 0.01);
  ctx.restore();

  ctx.fillStyle = 'rgba(18,9,7,0.45)';
  for (const [cx, cy, rx] of [[250, 1600, 150], [720, 1560, 110], [930, 1650, 120]]) {
    ellipse(ctx, cx, cy, rx, rx * 0.24);
    ctx.fill();
  }

  howitzer(ctx, 800, 1520, 0.98, { angle: -0.16, flash: 0.25 + 0.75 * Math.abs(Math.sin(t * 3.1)), t, body: '#4a4f36', dark: '#31351f' });
  howitzer(ctx, 260, 1490, 0.76, { angle: 0.14, flash: 0, t, body: '#3e4230', dark: '#282b1c', alpha: 0.92 });

  ctx.fillStyle = '#20170f';
  for (const [cx, cy, s, flip] of [[470, 1620, 1, 1], [596, 1646, 0.9, -1], [690, 1612, 0.8, 1]]) {
    ctx.save();
    ctx.translate(cx, cy);
    ctx.scale(flip * s, s);
    roundRect(ctx, -70, -26, 140, 30, 14);
    ctx.fill();
    ctx.beginPath();
    ctx.arc(-78, -18, 21, 0, Math.PI * 2);
    ctx.fill();
    roundRect(ctx, -30, -52, 46, 28, 12);
    ctx.fill();
    ctx.restore();
  }

  dirtFountain(ctx, 540, 1560, 380, 130, t, 7, '#3b2418');
  dirtFountain(ctx, 880, 1580, 280, 100, t + 0.5, 4, '#3b2418');
  const f = (t * 1.4) % 1;
  if (f < 0.5) shellBurst(ctx, 540, 1510, 80 + f * 240, t, 12);
  dust(ctx, { y: 1080, h: 700, count: 42, t, seed: 23, color: '#ffb066', alpha: 0.45, size: 2.6 });
  smokePlume(ctx, { x: 1030, y: 1400, t: t + 2, seed: 12, color: '#5a3a2a', w: 90, h: 440, alpha: 0.32, drift: 60 });
}
