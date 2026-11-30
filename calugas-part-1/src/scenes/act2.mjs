// Beats 7-12: cooking, silence, sixteen volunteers, the barrage, some turned back, the gun.
import { W, H, clamp, lerp, easeOut, rgba, mix, ellipse, roundRect, poly, mulberry } from '../lib/core.mjs';
import { sky, stars, sunDisc, clouds, ridge, palmTree, grassField, ground, groundShadow, dust, smokePlume, fireGlow, glowPulse, stage } from '../lib/world.mjs';
import { soldier, crowd, howitzer, shellBurst, dirtFountain, cookPot, fireUnder, crate, tent, phFlag } from '../lib/figures.mjs';

/* -------------------------------------------------------------- 7 cooking */
export function cooking(ctx, { t }) {
  stage(ctx, {
    top: '#7b3340', mid: '#c9663a', bot: '#f8c286',
    sunX: 0.72, sunY: 0.5, sunR: 112, rays: 12, sunColor: '#ffd489', sunCore: '#fff6d4',
    cloudA: 0, haze: '#ffb877', hazeA: 0.2,
    mountains: 2, mountainY: 0.57, mountainColor: '#7a3a30', mountainColor2: '#54261f',
    groundY: 1270, gTop: '#5c3f26', gBot: '#1d1209', t,
  });

  palmTree(ctx, 76, 1282, 1.0, '#2b1712', 1, t, 0.05);
  palmTree(ctx, 1010, 1288, 0.9, '#2b1712', -1, t, 0.05);
  tent(ctx, 640, 1288, 240, 130, '#4a3a2c', '#382b21');
  crate(ctx, 690, 1300, 90, 58);
  crate(ctx, 782, 1300, 68, 42, '#5a4a34');

  // firelight pool
  const glow = ctx.createRadialGradient(340, 1520, 0, 340, 1520, 640);
  glow.addColorStop(0, 'rgba(255,170,80,0.26)');
  glow.addColorStop(1, 'rgba(255,170,80,0)');
  ctx.fillStyle = glow;
  ctx.fillRect(0, 900, W, 900);

  fireUnder(ctx, 330, 1600, 1.1, t, 5);
  cookPot(ctx, 286, 1540, 1.12, { color: '#4e5348', rim: '#383c33', steam: 1, t });
  cookPot(ctx, 428, 1566, 0.88, { color: '#555a4c', rim: '#3c4038', steam: 0.8, t: t + 2 });

  const bob = Math.sin(t * 2.2) * 3;
  groundShadow(ctx, 580, 1822, 130, 22, 0.3);
  groundShadow(ctx, 850, 1812, 120, 20, 0.28);
  groundShadow(ctx, 960, 1826, 118, 20, 0.28);
  soldier(ctx, 580, 1820 + bob, 470, { pose: 'cook', facing: -1, apron: '#efe7d6', ladle: true, t, rim: { color: '#ffcf8a', dx: -6, dy: -2 } });
  soldier(ctx, 850, 1810, 408, { pose: 'carry', facing: -1, t, rim: { color: '#ffcf8a', dx: -6, dy: -2 }, palette: { uniformDark: '#6a7442' } });
  soldier(ctx, 960, 1824, 424, { pose: 'stand', facing: -1, t: t + 1, rim: { color: '#ffcf8a', dx: -6, dy: -2 } });

  dust(ctx, { y: 1100, h: 620, count: 38, t, seed: 19, color: '#ffd8a0', alpha: 0.34, size: 2.6 });
  grassField(ctx, { y: 1870, color: 'rgba(38,24,14,0.6)', seed: 23, count: 40, t, minH: 22, maxH: 58 });
}

/* --------------------------------------------------------------- 8 silent */
export function silent(ctx, { t }) {
  stage(ctx, {
    top: '#4a1210', mid: '#8a1e1a', bot: '#c0442c',
    sunX: 0.5, sunY: 0.46, sunR: 0, rays: 0,
    cloudA: 0, haze: '#c0402a', hazeA: 0.3,
    mountains: 2, mountainY: 0.56, mountainColor: '#3d0e0e', mountainColor2: '#280809',
    groundY: 1280, gTop: '#3a1a12', gBot: '#120705', t,
  });

  // dead guns, silhouetted on the ridge line
  howitzer(ctx, 250, 1300, 0.62, { angle: 0.2, flash: 0, t, body: '#2a0f0c', dark: '#1d0908', wheel: '#1a0807' });
  howitzer(ctx, 850, 1296, 0.58, { angle: -0.1, flash: 0, t, body: '#2a0f0c', dark: '#1d0908', wheel: '#1a0807' });

  smokePlume(ctx, { x: 200, y: 1250, t, seed: 2, color: '#1d0a08', w: 190, h: 900, alpha: 0.45, drift: 60 });
  smokePlume(ctx, { x: 890, y: 1250, t: t + 3, seed: 6, color: '#180806', w: 220, h: 960, alpha: 0.4, drift: 80 });

  const bob = Math.sin(t * 1.1) * 2;
  groundShadow(ctx, 540, 1800, 130, 22, 0.34);
  soldier(ctx, 540, 1798 + bob, 430, {
    pose: 'listen', facing: 1, t,
    palette: { uniform: '#6d7040', uniformDark: '#545733', helmet: '#68703c', pants: '#b7a67f' },
    rim: { color: '#ff8f6a', dx: 7, dy: -3 },
  });

  // the sound dying away
  for (let i = 0; i < 4; i++) {
    const u = ((t * 0.4 + i / 4) % 1);
    ctx.strokeStyle = `rgba(255,200,170,${0.22 * (1 - u)})`;
    ctx.lineWidth = 5 * (1 - u) + 1;
    ctx.beginPath();
    ctx.arc(540, 1560, 90 + u * 760, 0, Math.PI * 2);
    ctx.stroke();
  }
  glowPulse(ctx, 540, 1600, 520, '#ff7a50', 0.05);

  // foreground wreck, out of focus
  ctx.save();
  ctx.fillStyle = 'rgba(18,8,7,0.92)';
  ctx.beginPath();
  ctx.arc(150, 1810, 190, 0, Math.PI * 2);
  ctx.fill();
  ctx.strokeStyle = 'rgba(18,8,7,0.92)';
  ctx.lineWidth = 46;
  ctx.lineCap = 'round';
  ctx.beginPath();
  ctx.moveTo(210, 1700);
  ctx.lineTo(470, 1560);
  ctx.stroke();
  ctx.fillStyle = 'rgba(255,150,110,0.18)';
  ctx.beginPath();
  ctx.arc(150, 1800, 210, -1.4, -0.2);
  ctx.fill();
  ctx.restore();
  dust(ctx, { y: 700, h: 1000, count: 34, t, seed: 27, color: '#ffc7a0', alpha: 0.2, size: 2.2 });
  // drained colour
  ctx.fillStyle = 'rgba(40,8,10,0.12)';
  ctx.fillRect(0, 0, W, H);
}

/* -------------------------------------------------------------- 9 sixteen */
export function sixteen(ctx, { t }) {
  stage(ctx, {
    top: '#8c3316', mid: '#c9601f', bot: '#eeae62',
    sunX: 0.18, sunY: 0.5, sunR: 92, rays: 9, sunColor: '#ffd489', sunCore: '#fff4cc',
    cloudA: 0, haze: '#ffab5c', hazeA: 0.2,
    mountains: 2, mountainY: 0.58, mountainColor: '#7d3d20', mountainColor2: '#552616',
    groundY: 1280, gTop: '#5c4026', gBot: '#1c1109', t,
  });

  palmTree(ctx, 70, 1292, 0.94, '#2d1810', 1, t, 0.04);
  palmTree(ctx, 1014, 1296, 0.86, '#2d1810', -1, t, 0.04);

  crowd(ctx, { x0: -40, x1: 1120, y: 1440, rows: 3, perRow: 7, h: 250, seed: 41, t, palette: { uniform: '#8b8f4c', uniformDark: '#6b6f38' }, outline: false });

  groundShadow(ctx, 380, 1840, 140, 24, 0.3);
  groundShadow(ctx, 620, 1852, 130, 22, 0.3);
  groundShadow(ctx, 860, 1838, 126, 22, 0.3);
  soldier(ctx, 380, 1838, 470, { pose: 'point', facing: 1, t, apron: '#e7ddc6', rim: { color: '#ffd08a', dx: -6, dy: -2 } });
  soldier(ctx, 620, 1850, 440, { pose: 'aim', facing: 1, t: t + 0.5, rifle: true, rim: { color: '#ffd08a', dx: -6, dy: -2 } });
  soldier(ctx, 860, 1836, 452, { pose: 'cheer', facing: 1, t: t + 2, rim: { color: '#ffd08a', dx: -6, dy: -2 } });

  dust(ctx, { y: 1050, h: 700, count: 60, t, seed: 33, color: '#ffd3a0', alpha: 0.4, size: 3 });
  grassField(ctx, { y: 1876, color: 'rgba(44,28,14,0.55)', seed: 29, count: 44, t, minH: 24, maxH: 60 });
}

/* -------------------------------------------------------------- 10 barrage */
export function barrage(ctx, { t }) {
  stage(ctx, {
    top: '#480d0c', mid: '#8a1d14', bot: '#c8551f',
    sunX: 0.84, sunY: 0.44, sunR: 70, rays: 5, sunColor: '#ff9a4a', sunCore: '#ffd79a',
    cloudA: 0, haze: '#ff7a34', hazeA: 0.24,
    mountains: 2, mountainY: 0.58, mountainColor: '#4a1511', mountainColor2: '#310c09',
    groundY: 1290, gTop: '#4a2a1a', gBot: '#160b07', t,
  });

  smokePlume(ctx, { x: 150, y: 1250, t, seed: 5, color: '#280c0a', w: 190, h: 880, alpha: 0.5, drift: 80 });
  smokePlume(ctx, { x: 920, y: 1200, t: t + 2, seed: 8, color: '#240b09', w: 220, h: 920, alpha: 0.45, drift: 90 });

  const f1 = (t * 0.85) % 1;
  shellBurst(ctx, 250, 1120, 130 + f1 * 190, t, 14);
  const f2 = (t * 0.7 + 0.5) % 1;
  shellBurst(ctx, 830, 1040, 120 + f2 * 200, t, 22);
  dirtFountain(ctx, 240, 1480, 420, 130, t, 15, '#3a2317');
  dirtFountain(ctx, 850, 1510, 360, 110, t + 0.4, 19, '#3a2317');

  ctx.save();
  ctx.globalCompositeOperation = 'lighter';
  for (let i = 0; i < 3; i++) {
    const u = ((t * 0.9 + i / 3) % 1);
    const x = 900 - u * 460, y = 240 + u * 820;
    const g = ctx.createLinearGradient(x, y, x + 70, y - 130);
    g.addColorStop(0, 'rgba(255,210,140,0.55)');
    g.addColorStop(1, 'rgba(255,210,140,0)');
    ctx.strokeStyle = g;
    ctx.lineWidth = 6;
    ctx.beginPath();
    ctx.moveTo(x, y);
    ctx.lineTo(x + 70, y - 130);
    ctx.stroke();
  }
  ctx.restore();

  groundShadow(ctx, 380, 1846, 132, 22, 0.32);
  groundShadow(ctx, 600, 1862, 138, 24, 0.32);
  soldier(ctx, 380, 1844, 500, { pose: 'run', facing: 1, phase: t * 7.5, t, rifle: true, rim: { color: '#ffb066', dx: -6, dy: -3 } });
  soldier(ctx, 600, 1860, 520, { pose: 'run', facing: 1, phase: t * 7.5 + 1.4, t, rim: { color: '#ffb066', dx: -6, dy: -3 } });
  soldier(ctx, 210, 1856, 410, { pose: 'run', facing: 1, phase: t * 7.5 + 2.8, t });
  soldier(ctx, 830, 1820, 400, { pose: 'run', facing: 1, phase: t * 7.6 + 0.6, t });

  dust(ctx, { y: 1040, h: 780, count: 80, t, seed: 37, color: '#ffb887', alpha: 0.45, size: 3.4 });
  ctx.fillStyle = 'rgba(18,7,5,0.14)';
  ctx.fillRect(0, 0, W, H);
}

/* ---------------------------------------------------------------- 11 didnt */
export function didnt(ctx, { t }) {
  stage(ctx, {
    top: '#37204c', mid: '#7a3768', bot: '#c07a76',
    sunX: 0.5, sunY: 0.42, sunR: 0, rays: 0,
    cloudA: 0, haze: '#c0656a', hazeA: 0.18,
    mountains: 2, mountainY: 0.6, mountainColor: '#301a30', mountainColor2: '#1e1022',
    groundY: 1300, gTop: '#412640', gBot: '#150b14', t,
  });

  ctx.save();
  ctx.globalCompositeOperation = 'lighter';
  for (let i = 0; i < 4; i++) {
    const g = ctx.createLinearGradient(180 + i * 200, 0, 620 + i * 200, 1400);
    g.addColorStop(0, 'rgba(255,180,180,0.1)');
    g.addColorStop(1, 'rgba(255,180,180,0)');
    ctx.fillStyle = g;
    ctx.beginPath();
    ctx.moveTo(160 + i * 220, -50);
    ctx.lineTo(280 + i * 220, -50);
    ctx.lineTo(760 + i * 220, 1400);
    ctx.lineTo(520 + i * 220, 1400);
    ctx.closePath();
    ctx.fill();
  }
  ctx.restore();

  ctx.save();
  ctx.globalAlpha = 0.72;
  soldier(ctx, 300, 1520, 420, { pose: 'march', facing: -1, phase: t * 4.4, t });
  soldier(ctx, 170, 1560, 450, { pose: 'march', facing: -1, phase: t * 4.4 + 1.2, t });
  soldier(ctx, 430, 1590, 390, { pose: 'carry', facing: -1, phase: t * 4.4 + 2.4, t });
  ctx.restore();

  groundShadow(ctx, 700, 1854, 150, 26, 0.3);
  soldier(ctx, 700, 1852, 470, { pose: 'run', facing: 1, phase: t * 8.4, t, apron: '#e7ddc6', rim: { color: '#ffb347', dx: -7, dy: -3 } });
  glowPulse(ctx, 700, 1600, 380, '#ffb347', 0.1 + 0.03 * Math.sin(t * 3));

  ctx.save();
  ctx.globalAlpha = 0.26;
  for (let i = 0; i < 6; i++) {
    const y = 1400 + i * 76 + Math.sin(t * 6 + i) * 8;
    const g = ctx.createLinearGradient(520, y, 940, y);
    g.addColorStop(0, 'rgba(255,200,160,0)');
    g.addColorStop(0.6, 'rgba(255,200,160,0.6)');
    g.addColorStop(1, 'rgba(255,200,160,0)');
    ctx.strokeStyle = g;
    ctx.lineWidth = 4;
    ctx.beginPath();
    ctx.moveTo(470 + i * 12, y);
    ctx.lineTo(920, y);
    ctx.stroke();
  }
  ctx.restore();

  dust(ctx, { y: 1000, h: 760, count: 50, t, seed: 43, color: '#ffc7c7', alpha: 0.3, size: 2.8 });
  grassField(ctx, { y: 1876, color: 'rgba(22,12,24,0.7)', seed: 31, count: 42, t, minH: 22, maxH: 60 });
}

/* ------------------------------------------------------------------ 12 gun */
export function gun(ctx, { t }) {
  stage(ctx, {
    top: '#6b2410', mid: '#c25a20', bot: '#f2ae5e',
    sunX: 0.86, sunY: 0.46, sunR: 104, rays: 14, sunColor: '#ffd489', sunCore: '#fff6d4',
    cloudA: 0, haze: '#ffb35c', hazeA: 0.22,
    mountains: 2, mountainY: 0.57, mountainColor: '#7c3a20', mountainColor2: '#522314',
    groundY: 1280, gTop: '#5c3a1d', gBot: '#1a0f07', t,
  });

  palmTree(ctx, 70, 1292, 0.86, '#2a140e', 1, t, 0.03);

  // sandbag revetment
  ctx.fillStyle = '#6a5637';
  for (let i = 0; i < 9; i++) {
    const bx = 20 + i * 122 + (i % 2) * 18;
    roundRect(ctx, bx, 1330, 126, 44, 16);
    ctx.fill();
    roundRect(ctx, bx + 18, 1366, 126, 44, 16);
    ctx.fill();
  }

  const burst = (t * 2.2) % 1;
  const flash = burst < 0.26 ? 1 - burst / 0.26 : 0;
  howitzer(ctx, 430, 1640, 1.45, { angle: -0.42, flash, t, body: '#5c6440', dark: '#3a4028' });
  if (flash > 0) {
    glowPulse(ctx, 720, 1330, 520, '#ffd27a', 0.4 * flash);
    ctx.save();
    ctx.globalCompositeOperation = 'lighter';
    ctx.globalAlpha = flash * 0.42;
    ctx.fillStyle = '#fff3cc';
    ctx.fillRect(0, 0, W, H);
    ctx.restore();
  }

  groundShadow(ctx, 760, 1854, 140, 24, 0.3);
  groundShadow(ctx, 290, 1866, 130, 22, 0.28);
  soldier(ctx, 760, 1852, 470, { pose: 'aim', facing: -1, t, apron: '#e7ddc6', rim: { color: '#ffd08a', dx: 6, dy: -2 } });
  soldier(ctx, 290, 1864, 420, { pose: 'carry', facing: 1, t: t + 2, rim: { color: '#ffd08a', dx: -6, dy: -2 } });

  ctx.fillStyle = '#c9a45a';
  for (let i = 0; i < 5; i++) {
    ctx.save();
    ctx.translate(930 + i * 24, 1820 + (i % 2) * 16);
    ctx.rotate(1.2 + i * 0.3);
    roundRect(ctx, -30, -8, 60, 14, 6);
    ctx.fill();
    ctx.restore();
  }

  dust(ctx, { y: 1000, h: 780, count: 60, t, seed: 47, color: '#ffd0a0', alpha: 0.4, size: 3 });
  smokePlume(ctx, { x: 790, y: 1340, t: t + 6, seed: 17, color: '#4a3226', w: 100, h: 520, alpha: 0.3, drift: 70 });
  grassField(ctx, { y: 1872, color: 'rgba(36,22,12,0.65)', seed: 37, count: 40, t, minH: 20, maxH: 54 });
}
