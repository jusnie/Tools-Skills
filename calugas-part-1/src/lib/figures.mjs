// Figures and props: soldiers, crowds, guns, kitchens, flags, maps, monuments.
import { W, H, lerp, clamp, mulberry, rgba, mix, ellipse, roundRect, poly, wob } from './core.mjs';

function mixHex(a, b, k) {
  const p = (h) => { const n = parseInt(h.replace('#',''), 16); return [(n>>16)&255,(n>>8)&255,n&255]; };
  const x = p(a), y = p(b);
  return `rgb(${Math.round(x[0]+(y[0]-x[0])*k)},${Math.round(x[1]+(y[1]-x[1])*k)},${Math.round(x[2]+(y[2]-x[2])*k)})`;
}

const PAL = {
  skin: '#d8a072',
  skinDark: '#b9814f',
  uniform: '#8f9a5c',
  uniformDark: '#727c45',
  helmet: '#7e8a4c',
  pants: '#cfbb92',
  boot: '#4a3a2a',
};

/**
 * Chunky parametric soldier. (x,y) = between the feet, h = full body height.
 * Drawn in a 300-unit design space.
 */
export function soldier(ctx, x, y, h, o = {}) {
  const {
    facing = 1,
    pose = 'stand',
    phase = 0,
    t = 0,
    alpha = 1,
    apron = null,
    bandana = null,
    helmetOn = true,
    hat = null,
    rifle = false,
    ladle = false,
    outline = true,
    rim = null,
    palette = null,
  } = o;

  const pal = { ...PAL, ...(palette || {}) };
  for (const k of ['skin', 'uniform', 'uniformDark', 'helmet', 'pants', 'boot']) if (o[k]) pal[k] = o[k];

  const A = poseAngles(pose, phase, t);
  ctx.save();
  ctx.globalAlpha = alpha;
  ctx.translate(x, y);
  ctx.scale(facing * (h / 300), h / 300);
  ctx.lineCap = 'round';
  ctx.lineJoin = 'round';

  if (rim) {
    ctx.save();
    ctx.translate(rim.dx ?? 5, rim.dy ?? -2);
    ctx.scale(1.02, 1.02);
    const rc = rim.color || '#ffd9a0';
    paint(ctx, A, { skin: rc, uniform: rc, uniformDark: rc, helmet: rc, pants: rc, boot: rc }, { apron: null, bandana: null, helmetOn, hat: null, rifle: false, ladle: false });
    ctx.restore();
  }

  if (outline) {
    ctx.save();
    ctx.translate(0, 5);
    ctx.scale(1.045, 1.045);
    paint(ctx, A, {
      skin: 'rgba(20,16,12,0.55)', uniform: 'rgba(20,16,12,0.55)', uniformDark: 'rgba(20,16,12,0.55)',
      helmet: 'rgba(20,16,12,0.55)', pants: 'rgba(20,16,12,0.55)', boot: 'rgba(20,16,12,0.55)',
    }, { apron: null, bandana: null, helmetOn, hat: null, rifle: false, ladle: false });
    ctx.restore();
  }

  paint(ctx, A, pal, { apron, bandana, helmetOn, hat, rifle, ladle });
  ctx.restore();
}

function paint(ctx, A, pal, extras) {
  const hipY = -112;
  const shoY = -228;
  const headY = -266;
  const headR = 37;

  const limb = (ox, oy, a1, l1, a2, l2, w, col, capRound = true) => {
    const kx = ox + Math.sin(a1) * l1;
    const ky = oy + Math.cos(a1) * l1;
    const ex = kx + Math.sin(a1 + a2) * l2;
    const ey = ky + Math.cos(a1 + a2) * l2;
    ctx.strokeStyle = col;
    ctx.lineWidth = w;
    ctx.beginPath();
    ctx.moveTo(ox, oy);
    ctx.lineTo(kx, ky);
    ctx.stroke();
    ctx.beginPath();
    ctx.moveTo(kx, ky);
    ctx.lineTo(ex, ey);
    ctx.stroke();
    return [ex, ey, kx, ky];
  };

  // ---- back leg & arm
  limb(-18, hipY, A.legB[0], 58, A.legB[1], 56, 27, mixHex(pal.pants, '#000000', 0.22));
  const backFoot = [Math.sin(A.legB[0]) * 58 + Math.sin(A.legB[0] + A.legB[1]) * 56 - 18 + hipY * 0, 0];
  const bfx = -18 + Math.sin(A.legB[0]) * 58 + Math.sin(A.legB[0] + A.legB[1]) * 56;
  const bfy = hipY + Math.cos(A.legB[0]) * 58 + Math.cos(A.legB[0] + A.legB[1]) * 56;
  ctx.fillStyle = pal.boot;
  ellipse(ctx, bfx, bfy + 3, 23, 12);
  ctx.fill();
  limb(-34, shoY + 10, A.armB[0], 50, A.armB[1], 48, 19, pal.uniformDark);

  // ---- torso
  ctx.fillStyle = pal.uniform;
  ctx.beginPath();
  ctx.moveTo(-30, shoY - 6);
  ctx.quadraticCurveTo(-46, shoY + 60, -40, hipY + 4);
  ctx.lineTo(38, hipY + 4);
  ctx.quadraticCurveTo(44, shoY + 60, 30, shoY - 6);
  ctx.quadraticCurveTo(0, shoY - 20, -30, shoY - 6);
  ctx.closePath();
  ctx.fill();
  ctx.fillStyle = rgba('#000000', 0.1);
  ctx.beginPath();
  ctx.moveTo(8, shoY - 12);
  ctx.quadraticCurveTo(30, shoY + 50, 40, hipY + 4);
  ctx.lineTo(38, hipY + 4);
  ctx.quadraticCurveTo(44, shoY + 60, 30, shoY - 6);
  ctx.closePath();
  ctx.fill();

  // belt
  ctx.fillStyle = '#6b5638';
  roundRect(ctx, -42, hipY - 12, 84, 18, 6);
  ctx.fill();

  // apron
  if (extras.apron) {
    ctx.fillStyle = extras.apron;
    ctx.beginPath();
    ctx.moveTo(-28, shoY + 34);
    ctx.lineTo(28, shoY + 34);
    ctx.lineTo(38, hipY + 42);
    ctx.lineTo(-42, hipY + 42);
    ctx.closePath();
    ctx.fill();
    ctx.strokeStyle = 'rgba(0,0,0,0.10)';
    ctx.lineWidth = 3;
    ctx.stroke();
    // neck strap
    ctx.strokeStyle = extras.apron;
    ctx.lineWidth = 8;
    ctx.beginPath();
    ctx.moveTo(-22, shoY + 36);
    ctx.lineTo(-4, shoY - 6);
    ctx.moveTo(22, shoY + 36);
    ctx.lineTo(4, shoY - 6);
    ctx.stroke();
  }

  // ---- front leg
  const [fx, fy] = limb(18, hipY, A.legA[0], 58, A.legA[1], 56, 28, pal.pants);
  ctx.fillStyle = pal.boot;
  ellipse(ctx, fx + 7, fy + 3, 25, 13);
  ctx.fill();

  // ---- head
  ctx.fillStyle = pal.skin;
  roundRect(ctx, -12, headY + 26, 26, 24, 10);
  ctx.fill();
  ctx.beginPath();
  ctx.arc(4, headY, headR, 0, Math.PI * 2);
  ctx.fill();
  // cheek shade
  ctx.fillStyle = rgba('#000000', 0.06);
  ctx.beginPath();
  ctx.arc(4, headY + 6, headR * 0.92, 0.1, Math.PI - 0.1);
  ctx.fill();

  // eyes
  ctx.fillStyle = '#241a12';
  ellipse(ctx, 17, headY + 4, 3.6, 4.6);
  ctx.fill();
  ellipse(ctx, 33, headY + 4, 3.4, 4.4);
  ctx.fill();
  ctx.strokeStyle = '#241a12';
  ctx.lineWidth = 2.4;
  ctx.beginPath();
  ctx.arc(25, headY + 17, 7, 0.3, Math.PI - 0.3);
  ctx.stroke();

  if (extras.bandana) {
    ctx.fillStyle = extras.bandana;
    ctx.beginPath();
    ctx.arc(4, headY - 4, headR + 1, Math.PI, Math.PI * 2);
    ctx.fill();
    ctx.fillRect(-headR + 2, headY - 8, headR * 2 + 6, 12);
  }

  if (extras.helmetOn) {
    ctx.fillStyle = pal.helmet;
    ctx.beginPath();
    ctx.arc(4, headY - 4, headR + 6, Math.PI * 1.03, Math.PI * 1.97);
    ctx.fill();
    ellipse(ctx, 4, headY - 14, headR + 15, 9);
    ctx.fill();
    ctx.fillStyle = rgba('#ffffff', 0.18);
    ctx.beginPath();
    ctx.ellipse(-8, headY - 20, 18, 7, -0.5, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = rgba('#000000', 0.18);
    ellipse(ctx, 4, headY + 4, headR + 15, 4);
    ctx.fill();
  }
  if (extras.hat) {
    ctx.fillStyle = extras.hat;
    ellipse(ctx, 4, headY - 2, headR + 18, 11);
    ctx.fill();
    roundRect(ctx, -14, headY - 30, 44, 26, 9);
    ctx.fill();
  }

  // ---- front arm
  const [hx, hy] = limb(34, shoY + 10, A.armA[0], 50, A.armA[1], 48, 20, pal.uniform);
  ctx.fillStyle = pal.skin;
  ctx.beginPath();
  ctx.arc(hx, hy, 10, 0, Math.PI * 2);
  ctx.fill();

  if (extras.rifle) {
    const ang = A.rifle ?? 1.15;
    ctx.save();
    ctx.translate(hx, hy);
    ctx.rotate(ang);
    ctx.fillStyle = '#4a3626';
    roundRect(ctx, -7, -52, 13, 104, 4);
    ctx.fill();
    ctx.fillStyle = '#2b2118';
    roundRect(ctx, -4, 26, 6, 40, 2);
    ctx.fill();
    ctx.restore();
  }
  if (extras.ladle) {
    ctx.save();
    ctx.translate(hx, hy);
    ctx.rotate(A.armA[0] + A.armA[1] - 0.15);
    ctx.strokeStyle = '#cfc6ae';
    ctx.lineWidth = 7;
    ctx.beginPath();
    ctx.moveTo(0, 0);
    ctx.lineTo(0, 62);
    ctx.stroke();
    ctx.fillStyle = '#cfc6ae';
    ellipse(ctx, 0, 72, 17, 11);
    ctx.fill();
    ctx.restore();
  }
}

function poseAngles(pose, phase, t) {
  const sw = Math.sin(phase);
  const cw = Math.cos(phase);
  switch (pose) {
    case 'march':
      return {
        legA: [sw * 0.4, 0.1 + Math.max(0, cw) * 0.55],
        legB: [-sw * 0.4, 0.1 + Math.max(0, -cw) * 0.55],
        armA: [-sw * 0.4, 0.3],
        armB: [sw * 0.4, 0.3],
        rifle: -0.5,
      };
    case 'run':
      return {
        legA: [sw * 0.7, 0.3 + Math.max(0, -cw) * 0.9],
        legB: [-sw * 0.7, 0.3 + Math.max(0, cw) * 0.9],
        armA: [-0.85 - sw * 0.5, 1.45],
        armB: [0.85 + sw * 0.5, 1.45],
        rifle: -0.8,
      };
    case 'salute':
      return { legA: [0.06, 0.02], legB: [-0.06, 0.04], armA: [2.45, 1.05], armB: [0.14, 0.16] };
    case 'aim':
      return { legA: [0.34, 0.28], legB: [-0.36, 0.3], armA: [1.32, 0.3], armB: [1.1, 0.62], rifle: 1.35 };
    case 'point':
      return { legA: [0.16, 0.06], legB: [-0.16, 0.08], armA: [1.62, 0.05], armB: [0.24, 0.3] };
    case 'cheer':
      return { legA: [0.14, 0.04], legB: [-0.14, 0.04], armA: [2.85, 0.2], armB: [2.65, 0.3] };
    case 'cook':
      return { legA: [0.12, 0.05], legB: [-0.12, 0.06], armA: [1.35 + Math.sin(t * 2.6) * 0.22, 0.7], armB: [0.95, 1.1] };
    case 'serve':
      return { legA: [0.18, 0.05], legB: [-0.18, 0.06], armA: [1.5, 0.15], armB: [1.28, 0.5] };
    case 'carry':
      return { legA: [0.14, 0.06], legB: [-0.14, 0.06], armA: [1.2, 0.85], armB: [1.1, 0.9] };
    case 'kneel':
      return { legA: [1.32, 1.55], legB: [-0.28, 0.22], armA: [1.2, 0.6], armB: [0.9, 0.9] };
    case 'dig':
      return { legA: [0.45, 0.5], legB: [-0.36, 0.25], armA: [1.5 + Math.sin(t * 3) * 0.45, 0.5], armB: [1.3 + Math.sin(t * 3) * 0.4, 0.55] };
    case 'listen':
      return { legA: [0.08, 0.04], legB: [-0.08, 0.05], armA: [0.55, 1.85], armB: [0.16, 0.2] };
    default:
      return { legA: [0.08, 0.03], legB: [-0.08, 0.05], armA: [0.18, 0.12], armB: [-0.16, 0.12] };
  }
}

export function crowd(ctx, {
  x0 = 0, x1 = W, y = 1500, rows = 4, perRow = 9, h = 150, seed = 3, t = 0,
  palette = {}, facing = 1, pose = 'stand', jitter = 8, alpha = 1, rowScale = 0.86, outline = false,
}) {
  const r = mulberry(seed);
  const items = [];
  for (let row = 0; row < rows; row++) {
    for (let i = 0; i < perRow; i++) {
      const spread = (i + 0.5 + (row % 2) * 0.5) / perRow;
      const px = lerp(x0, x1, spread) + (r() - 0.5) * jitter * 4;
      const py = y - row * h * 0.4 + (r() - 0.5) * 8;
      const ph = h * Math.pow(rowScale, rows - 1 - row) * (0.94 + r() * 0.12);
      items.push({ px, py, ph, phase: r() * 6.28, row });
    }
  }
  items.sort((a, b) => a.py - b.py);
  for (const it of items) {
    soldier(ctx, it.px, it.py, it.ph, {
      pose,
      phase: it.phase + t * (pose === 'march' ? 4.2 : pose === 'run' ? 7 : 0),
      t,
      facing,
      palette,
      alpha: alpha * (1 - it.row * 0.04),
      helmetOn: true,
      outline,
      rifle: pose === 'march' || pose === 'aim',
    });
  }
  return items;
}

// --------------------------------------------------------------- howitzer ---
export function howitzer(ctx, x, y, s = 1, o = {}) {
  const { angle = -0.32, flash = 0, t = 0, body = '#5c6440', dark = '#3d4430', wheel = '#3a3226', alpha = 1 } = o;
  ctx.save();
  ctx.globalAlpha = alpha;
  ctx.translate(x, y);
  ctx.scale(s, s);

  ctx.strokeStyle = dark;
  ctx.lineWidth = 18;
  ctx.lineCap = 'round';
  ctx.beginPath();
  ctx.moveTo(-40, -70);
  ctx.lineTo(-165, -4);
  ctx.moveTo(-40, -70);
  ctx.lineTo(-128, 8);
  ctx.stroke();

  // shield
  ctx.fillStyle = body;
  ctx.beginPath();
  ctx.moveTo(-100, -160);
  ctx.lineTo(34, -160);
  ctx.lineTo(48, -58);
  ctx.lineTo(-112, -58);
  ctx.closePath();
  ctx.fill();
  ctx.fillStyle = rgba('#000000', 0.14);
  ctx.beginPath();
  ctx.moveTo(12, -160);
  ctx.lineTo(34, -160);
  ctx.lineTo(48, -58);
  ctx.lineTo(24, -58);
  ctx.closePath();
  ctx.fill();
  ctx.strokeStyle = rgba('#000000', 0.25);
  ctx.lineWidth = 3;
  ctx.stroke();

  // barrel
  ctx.save();
  ctx.translate(-12, -136);
  ctx.rotate(angle);
  ctx.fillStyle = dark;
  roundRect(ctx, -12, -24, 96, 48, 14);
  ctx.fill();
  ctx.fillStyle = body;
  roundRect(ctx, 66, -22, 150, 44, 14);
  ctx.fill();
  ctx.fillStyle = dark;
  roundRect(ctx, 196, -30, 36, 60, 12);
  ctx.fill();
  ctx.fillStyle = rgba('#ffffff', 0.1);
  roundRect(ctx, 70, -18, 130, 10, 5);
  ctx.fill();
  if (flash > 0) {
    ctx.save();
    ctx.translate(232, 0);
    const fs = 0.55 + flash * 0.75;
    ctx.scale(fs, fs);
    const g = ctx.createRadialGradient(0, 0, 0, 0, 0, 170);
    g.addColorStop(0, 'rgba(255,255,240,1)');
    g.addColorStop(0.22, 'rgba(255,226,140,0.95)');
    g.addColorStop(0.55, 'rgba(255,140,50,0.4)');
    g.addColorStop(1, 'rgba(255,90,20,0)');
    ctx.fillStyle = g;
    ctx.beginPath();
    ctx.arc(0, 0, 170, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = 'rgba(255,246,205,0.95)';
    for (let i = 0; i < 8; i++) {
      const a = (i / 8) * Math.PI * 2 + t * 3;
      ctx.beginPath();
      ctx.moveTo(0, 0);
      ctx.lineTo(Math.cos(a) * 120, Math.sin(a) * 120);
      ctx.lineTo(Math.cos(a + 0.28) * 46, Math.sin(a + 0.28) * 46);
      ctx.closePath();
      ctx.fill();
    }
    ctx.restore();
  }
  ctx.restore();

  // wheels
  const wy = -48;
  for (const wx of [-62, 26]) {
    ctx.fillStyle = wheel;
    ctx.beginPath();
    ctx.arc(wx, wy, 54, 0, Math.PI * 2);
    ctx.fill();
    ctx.strokeStyle = '#241d15';
    ctx.lineWidth = 10;
    ctx.stroke();
    ctx.strokeStyle = '#6b5f45';
    ctx.lineWidth = 5;
    for (let i = 0; i < 6; i++) {
      const a = (i / 6) * Math.PI * 2 + t * 0.4;
      ctx.beginPath();
      ctx.moveTo(wx + Math.cos(a) * 8, wy + Math.sin(a) * 8);
      ctx.lineTo(wx + Math.cos(a) * 44, wy + Math.sin(a) * 44);
      ctx.stroke();
    }
    ctx.fillStyle = '#8a7a5c';
    ctx.beginPath();
    ctx.arc(wx, wy, 10, 0, Math.PI * 2);
    ctx.fill();
  }
  ctx.restore();
}

export function shellBurst(ctx, x, y, r, t = 0, seed = 2, tint = '#ffd27a') {
  const rnd = mulberry(seed);
  ctx.save();
  ctx.globalCompositeOperation = 'lighter';
  const g = ctx.createRadialGradient(x, y, 0, x, y, r);
  g.addColorStop(0, rgba('#fffbe8', 0.95));
  g.addColorStop(0.22, rgba(tint, 0.75));
  g.addColorStop(0.55, rgba('#ff6a2a', 0.3));
  g.addColorStop(1, rgba('#ff4a10', 0));
  ctx.fillStyle = g;
  ctx.beginPath();
  ctx.arc(x, y, r, 0, Math.PI * 2);
  ctx.fill();
  ctx.fillStyle = rgba('#ffe7a8', 0.7);
  for (let i = 0; i < 9; i++) {
    const a = rnd() * Math.PI * 2;
    const len = r * (0.6 + rnd() * 0.8);
    ctx.beginPath();
    ctx.moveTo(x + Math.cos(a) * r * 0.25, y + Math.sin(a) * r * 0.25);
    ctx.lineTo(x + Math.cos(a + 0.16) * len, y + Math.sin(a + 0.16) * len);
    ctx.lineTo(x + Math.cos(a - 0.16) * len * 0.7, y + Math.sin(a - 0.16) * len * 0.7);
    ctx.closePath();
    ctx.fill();
  }
  ctx.restore();
}

export function dirtFountain(ctx, x, y, hgt, spread, t, seed = 5, color = '#5a4632') {
  const r = mulberry(seed);
  for (let i = 0; i < 14; i++) {
    const a = -Math.PI / 2 + (r() - 0.5) * 1.5;
    const speed = 0.5 + r();
    const life = (t * speed + r()) % 1;
    const px = x + Math.cos(a) * spread * life * 1.5;
    const py = y + Math.sin(a) * hgt * life + life * life * 260;
    ctx.fillStyle = rgba(color, 0.5 * (1 - life));
    ctx.beginPath();
    ctx.arc(px, py, 5 + r() * 14 * (1 - life), 0, Math.PI * 2);
    ctx.fill();
  }
}

// ------------------------------------------------------------ kitchen props ---
export function cookPot(ctx, x, y, s = 1, o = {}) {
  const { color = '#5a5f52', rim = '#3d4238', steam = 1, t = 0 } = o;
  ctx.save();
  ctx.translate(x, y);
  ctx.scale(s, s);
  if (steam > 0) {
    for (let i = 0; i < 5; i++) {
      const u = ((i / 5 + (t * 0.22) % 1) % 1);
      const yy = -44 - u * 210;
      const rr = 16 + u * 46;
      const xx = Math.sin(u * 4 + i) * 22;
      const g = ctx.createRadialGradient(xx, yy, 0, xx, yy, rr);
      g.addColorStop(0, `rgba(255,246,228,${0.26 * steam * (1 - u)})`);
      g.addColorStop(1, 'rgba(255,246,228,0)');
      ctx.fillStyle = g;
      ctx.beginPath();
      ctx.arc(xx, yy, rr, 0, Math.PI * 2);
      ctx.fill();
    }
  }
  ctx.fillStyle = color;
  ctx.beginPath();
  ctx.moveTo(-52, -22);
  ctx.quadraticCurveTo(-46, 48, 0, 50);
  ctx.quadraticCurveTo(46, 48, 52, -22);
  ctx.closePath();
  ctx.fill();
  ctx.fillStyle = rgba('#000000', 0.18);
  ctx.beginPath();
  ctx.moveTo(20, -22);
  ctx.quadraticCurveTo(26, 32, 0, 50);
  ctx.quadraticCurveTo(46, 48, 52, -22);
  ctx.closePath();
  ctx.fill();
  ctx.fillStyle = rim;
  ellipse(ctx, 0, -24, 56, 15);
  ctx.fill();
  ctx.fillStyle = '#efe6d2';
  ellipse(ctx, 0, -26, 48, 11);
  ctx.fill();
  ctx.fillStyle = 'rgba(190,160,110,0.55)';
  ellipse(ctx, 0, -26, 40, 8);
  ctx.fill();
  ctx.restore();
}

export function fireUnder(ctx, x, y, s = 1, t = 0, seed = 8) {
  ctx.save();
  ctx.translate(x, y);
  ctx.scale(s, s);
  const g = ctx.createRadialGradient(0, 0, 0, 0, 0, 130);
  g.addColorStop(0, 'rgba(255,214,120,0.9)');
  g.addColorStop(0.4, 'rgba(255,130,40,0.42)');
  g.addColorStop(1, 'rgba(255,90,20,0)');
  ctx.fillStyle = g;
  ctx.beginPath();
  ctx.arc(0, 0, 130, 0, Math.PI * 2);
  ctx.fill();
  const r = mulberry(seed);
  for (let i = 0; i < 7; i++) {
    const fx = -56 + i * 19 + Math.sin(t * 7 + i) * 5;
    const fh = 32 + Math.sin(t * 11 + i * 2 + r() * 3) * 14 + r() * 10;
    ctx.fillStyle = i % 2 ? 'rgba(255,170,60,0.85)' : 'rgba(255,232,145,0.9)';
    ctx.beginPath();
    ctx.moveTo(fx - 11, 8);
    ctx.quadraticCurveTo(fx - 4, -fh, fx, -fh * 1.25);
    ctx.quadraticCurveTo(fx + 6, -fh * 0.5, fx + 11, 8);
    ctx.closePath();
    ctx.fill();
  }
  ctx.restore();
}

export function crate(ctx, x, y, w, h, color = '#6b5a3e') {
  ctx.fillStyle = color;
  roundRect(ctx, x, y - h, w, h, 4);
  ctx.fill();
  ctx.strokeStyle = rgba('#000000', 0.25);
  ctx.lineWidth = 3;
  ctx.beginPath();
  ctx.moveTo(x, y - h * 0.66);
  ctx.lineTo(x + w, y - h * 0.66);
  ctx.moveTo(x + w * 0.5, y - h);
  ctx.lineTo(x + w * 0.5, y);
  ctx.stroke();
}

export function tent(ctx, x, y, w, h, color = '#4c5030', dark = '#3a3d24') {
  ctx.fillStyle = color;
  ctx.beginPath();
  ctx.moveTo(x, y);
  ctx.lineTo(x + w * 0.5, y - h);
  ctx.lineTo(x + w, y);
  ctx.closePath();
  ctx.fill();
  ctx.fillStyle = dark;
  ctx.beginPath();
  ctx.moveTo(x + w * 0.5, y - h);
  ctx.lineTo(x + w, y);
  ctx.lineTo(x + w * 0.52, y);
  ctx.closePath();
  ctx.fill();
  ctx.fillStyle = rgba('#000000', 0.45);
  ctx.beginPath();
  ctx.moveTo(x + w * 0.46, y);
  ctx.lineTo(x + w * 0.5, y - h * 0.55);
  ctx.lineTo(x + w * 0.56, y);
  ctx.closePath();
  ctx.fill();
}

// ------------------------------------------------------------------ flags ---
export function phFlag(ctx, x, y, w, h, o = {}) {
  const { t = 0, wave = 1, alpha = 1, pole = false, silhouette = false } = o;
  const amp = 6 * wave;
  const wv = (u) => Math.sin(u * 5.4 + t * 3.0) * amp * u;
  const strips = 28;
  ctx.save();
  ctx.globalAlpha = alpha;
  const blue = silhouette ? '#0a0e14' : '#1f4f9e';
  const red = silhouette ? '#0a0e14' : '#c8102e';
  for (let i = 0; i < strips; i++) {
    const u0 = i / strips, u1 = (i + 1) / strips;
    const y0 = y + wv(u0), y1 = y + wv(u1);
    ctx.fillStyle = blue;
    ctx.beginPath();
    ctx.moveTo(x + u0 * w, y0);
    ctx.lineTo(x + u1 * w + 1, y1);
    ctx.lineTo(x + u1 * w + 1, y1 + h / 2);
    ctx.lineTo(x + u0 * w, y0 + h / 2);
    ctx.closePath();
    ctx.fill();
    ctx.fillStyle = red;
    ctx.beginPath();
    ctx.moveTo(x + u0 * w, y0 + h / 2);
    ctx.lineTo(x + u1 * w + 1, y1 + h / 2);
    ctx.lineTo(x + u1 * w + 1, y1 + h);
    ctx.lineTo(x + u0 * w, y0 + h);
    ctx.closePath();
    ctx.fill();
  }
  // white hoist triangle
  const apexU = 0.46;
  ctx.fillStyle = silhouette ? '#0a0e14' : '#ffffff';
  ctx.beginPath();
  ctx.moveTo(x, y + wv(0));
  ctx.lineTo(x + w * apexU, y + (wv(0) + wv(apexU)) / 2 + h / 2);
  ctx.lineTo(x, y + wv(0) + h);
  ctx.closePath();
  ctx.fill();
  if (!silhouette) {
    const sx = x + w * 0.14, sy = y + wv(0.14) + h / 2;
    ctx.fillStyle = '#f7d117';
    ctx.beginPath();
    ctx.arc(sx, sy, h * 0.085, 0, Math.PI * 2);
    ctx.fill();
    ctx.strokeStyle = '#f7d117';
    ctx.lineWidth = Math.max(2, h * 0.022);
    for (let i = 0; i < 8; i++) {
      const a = (i / 8) * Math.PI * 2;
      ctx.beginPath();
      ctx.moveTo(sx + Math.cos(a) * h * 0.105, sy + Math.sin(a) * h * 0.105);
      ctx.lineTo(sx + Math.cos(a) * h * 0.15, sy + Math.sin(a) * h * 0.15);
      ctx.stroke();
    }
    ctx.fillStyle = '#f7d117';
    for (const [px, py] of [[0.07, 0.19], [0.19, 0.11], [0.07, 0.83]]) {
      ctx.beginPath();
      ctx.arc(x + w * px, y + wv(px) + h * py, h * 0.03, 0, Math.PI * 2);
      ctx.fill();
    }
  }
  if (pole) {
    ctx.fillStyle = '#8a8168';
    ctx.fillRect(x - 9, y - h * 0.06, 9, h * 1.7);
    ctx.fillStyle = '#b9ae8e';
    ctx.beginPath();
    ctx.arc(x - 4, y - h * 0.08, 10, 0, Math.PI * 2);
    ctx.fill();
  }
  ctx.restore();
}

export function usFlag(ctx, x, y, w, h) {
  ctx.save();
  ctx.fillStyle = '#f7f5ef';
  ctx.fillRect(x, y, w, h);
  ctx.fillStyle = '#b22234';
  const sh = h / 13;
  for (let i = 0; i < 7; i++) ctx.fillRect(x, y + i * 2 * sh, w, sh);
  ctx.fillStyle = '#3c3b6e';
  ctx.fillRect(x, y, w * 0.42, sh * 7);
  ctx.fillStyle = '#ffffff';
  for (let r = 0; r < 5; r++) {
    for (let c = 0; c < 6; c++) {
      ctx.beginPath();
      ctx.arc(x + w * 0.05 + c * w * 0.075, y + sh * 0.7 + r * sh * 1.4, Math.max(1, h * 0.012), 0, Math.PI * 2);
      ctx.fill();
    }
  }
  ctx.restore();
}

export function flatFlag(ctx, kind, x, y, w, h) {
  ctx.save();
  if (kind === 'ph') {
    ctx.fillStyle = '#1f4f9e';
    ctx.fillRect(x, y, w, h / 2);
    ctx.fillStyle = '#c8102e';
    ctx.fillRect(x, y + h / 2, w, h / 2);
    ctx.fillStyle = '#ffffff';
    ctx.beginPath();
    ctx.moveTo(x, y);
    ctx.lineTo(x + w * 0.5, y + h / 2);
    ctx.lineTo(x, y + h);
    ctx.closePath();
    ctx.fill();
    ctx.fillStyle = '#f7d117';
    ctx.beginPath();
    ctx.arc(x + w * 0.13, y + h / 2, h * 0.08, 0, Math.PI * 2);
    ctx.fill();
  } else if (kind === 'jp') {
    ctx.fillStyle = '#f7f5ef';
    ctx.fillRect(x, y, w, h);
    ctx.fillStyle = '#bc002d';
    ctx.beginPath();
    ctx.arc(x + w / 2, y + h / 2, h * 0.3, 0, Math.PI * 2);
    ctx.fill();
  } else if (kind === 'de') {
    ctx.fillStyle = '#111111';
    ctx.fillRect(x, y, w, h / 3);
    ctx.fillStyle = '#dd0000';
    ctx.fillRect(x, y + h / 3, w, h / 3);
    ctx.fillStyle = '#ffce00';
    ctx.fillRect(x, y + (2 * h) / 3, w, h / 3);
  } else if (kind === 'it') {
    ctx.fillStyle = '#008c45';
    ctx.fillRect(x, y, w / 3, h);
    ctx.fillStyle = '#f4f5f0';
    ctx.fillRect(x + w / 3, y, w / 3, h);
    ctx.fillStyle = '#cd212a';
    ctx.fillRect(x + (2 * w) / 3, y, w / 3, h);
  } else if (kind === 'us') {
    usFlag(ctx, x, y, w, h);
  }
  ctx.restore();
}

// ------------------------------------------------------------------ globe ---
const CONTINENTS = [
  [[-0.62, -0.55], [-0.35, -0.68], [-0.1, -0.6], [-0.05, -0.35], [-0.28, -0.15], [-0.5, -0.2], [-0.68, -0.38]],
  [[-0.2, -0.62], [0.15, -0.72], [0.5, -0.6], [0.62, -0.3], [0.4, -0.05], [0.62, 0.12], [0.5, 0.3], [0.2, 0.2], [0.1, -0.1], [-0.05, -0.3]],
  [[-0.25, 0.15], [0.0, 0.1], [0.12, 0.3], [0.02, 0.52], [-0.2, 0.5], [-0.33, 0.32]],
  [[0.45, 0.35], [0.7, 0.32], [0.78, 0.5], [0.6, 0.62], [0.45, 0.52]],
  [[-0.75, 0.3], [-0.55, 0.28], [-0.5, 0.5], [-0.68, 0.55], [-0.8, 0.45]],
];

export function globe(ctx, cx, cy, r, o = {}) {
  const { t = 0, rot = 0.0, ocean = '#1f6fa8', land = '#2f7f4a', landDark = '#1d5c36', alpha = 1, glow = '#4fb8e0' } = o;
  ctx.save();
  ctx.globalAlpha = alpha;

  const ag = ctx.createRadialGradient(cx, cy, r * 0.9, cx, cy, r * 1.22);
  ag.addColorStop(0, rgba(glow, 0.28));
  ag.addColorStop(1, rgba(glow, 0));
  ctx.fillStyle = ag;
  ctx.beginPath();
  ctx.arc(cx, cy, r * 1.22, 0, Math.PI * 2);
  ctx.fill();

  const og = ctx.createRadialGradient(cx - r * 0.35, cy - r * 0.4, r * 0.1, cx, cy, r);
  og.addColorStop(0, mix(ocean, '#ffffff', 0.32));
  og.addColorStop(0.62, ocean);
  og.addColorStop(1, mix(ocean, '#000000', 0.5));
  ctx.beginPath();
  ctx.arc(cx, cy, r, 0, Math.PI * 2);
  ctx.fillStyle = og;
  ctx.fill();

  ctx.save();
  ctx.beginPath();
  ctx.arc(cx, cy, r, 0, Math.PI * 2);
  ctx.clip();
  ctx.translate(cx, cy);
  const shift = ((rot % 1) + 1) % 1;
  for (let k = -1; k <= 1; k++) {
    const dx = (shift * 2 - 1 + k * 2) * r * 1.05;
    ctx.save();
    ctx.translate(dx, 0);
    for (const blob of CONTINENTS) {
      poly(ctx, blob.map(([bx, by]) => [bx * r * 0.95, by * r * 0.95]));
      ctx.fillStyle = land;
      ctx.fill();
      ctx.strokeStyle = landDark;
      ctx.lineWidth = r * 0.014;
      ctx.stroke();
    }
    ctx.restore();
  }
  ctx.strokeStyle = 'rgba(255,255,255,0.07)';
  ctx.lineWidth = r * 0.006;
  for (let i = -2; i <= 2; i++) {
    const ry = (i / 3) * r * 0.9;
    ctx.beginPath();
    ctx.ellipse(0, ry, Math.sqrt(Math.max(0, 1 - (ry / r) ** 2)) * r, r * 0.05, 0, 0, Math.PI * 2);
    ctx.stroke();
  }
  const sg = ctx.createRadialGradient(-r * 0.3, -r * 0.35, r * 0.2, 0, 0, r);
  sg.addColorStop(0, 'rgba(255,255,255,0.2)');
  sg.addColorStop(0.5, 'rgba(0,0,0,0)');
  sg.addColorStop(1, 'rgba(0,0,0,0.6)');
  ctx.fillStyle = sg;
  ctx.beginPath();
  ctx.arc(0, 0, r, 0, Math.PI * 2);
  ctx.fill();
  ctx.restore();

  ctx.strokeStyle = rgba(glow, 0.5);
  ctx.lineWidth = 3;
  ctx.beginPath();
  ctx.arc(cx, cy, r, 0, Math.PI * 2);
  ctx.stroke();
  ctx.restore();
}

// ------------------------------------------------------------- Philippines ---
export const PH_ISLANDS = {
  luzon: [
    [455, 95], [505, 85], [540, 110], [555, 150], [540, 190], [560, 225], [548, 265], [568, 305], [552, 345],
    [570, 385], [555, 425], [575, 460], [560, 500], [585, 520], [560, 545], [530, 560], [505, 540], [495, 575],
    [470, 590], [458, 560], [470, 520], [455, 495], [450, 505], [430, 530], [415, 565], [400, 600], [382, 615],
    [370, 598], [382, 570], [395, 535], [410, 505], [420, 480], [405, 455], [415, 420], [395, 390], [410, 355],
    [392, 325], [405, 295], [388, 265], [400, 235], [382, 205], [398, 175], [415, 160], [405, 130], [425, 108],
  ],
  mindoro: [[400, 620], [455, 615], [470, 645], [455, 690], [425, 700], [400, 675]],
  palawan: [[330, 690], [352, 700], [300, 800], [280, 845], [262, 838], [290, 780], [315, 715]],
  panay: [[455, 700], [510, 695], [525, 730], [500, 775], [465, 775], [448, 735]],
  negros: [[520, 760], [575, 752], [590, 790], [560, 830], [525, 820], [512, 790]],
  cebu: [[585, 700], [605, 700], [612, 760], [600, 790], [588, 760]],
  bohol: [[610, 790], [650, 785], [655, 805], [618, 815]],
  leyte: [[640, 700], [668, 690], [675, 735], [650, 745], [636, 725]],
  samar: [[672, 660], [720, 650], [730, 700], [700, 720], [676, 705]],
  mindanao: [[560, 840], [610, 825], [660, 840], [700, 870], [710, 920], [680, 960], [620, 965], [580, 940], [555, 900], [548, 865]],
};

export function phMap(ctx, o = {}) {
  const { x = 540, y = 960, scale = 1.1, fill = '#2f7f4a', stroke = '#ffffff', flag = false, alpha = 1, only = null } = o;
  ctx.save();
  ctx.globalAlpha = alpha;
  ctx.translate(x, y);
  ctx.scale(scale, scale);
  ctx.translate(-500, -520);
  const keys = only || Object.keys(PH_ISLANDS);
  for (const key of keys) {
    poly(ctx, PH_ISLANDS[key]);
    if (flag) {
      ctx.save();
      ctx.clip();
      ctx.fillStyle = '#1f4f9e';
      ctx.fillRect(0, 0, 1000, 480);
      ctx.fillStyle = '#c8102e';
      ctx.fillRect(0, 480, 1000, 540);
      ctx.fillStyle = '#ffffff';
      ctx.beginPath();
      ctx.moveTo(240, 300);
      ctx.lineTo(520, 480);
      ctx.lineTo(240, 660);
      ctx.closePath();
      ctx.fill();
      ctx.restore();
      poly(ctx, PH_ISLANDS[key]);
    }
    if (!flag) {
      ctx.fillStyle = fill;
      ctx.fill();
    }
    if (stroke) {
      ctx.strokeStyle = stroke;
      ctx.lineWidth = 4;
      ctx.stroke();
    }
  }
  ctx.restore();
}

export function pin(ctx, x, y, s = 1, color = '#e8322c', t = 0, pulse = true) {
  ctx.save();
  ctx.translate(x, y);
  if (pulse) {
    const u = (t * 0.8) % 1;
    ctx.strokeStyle = rgba(color, 0.5 * (1 - u));
    ctx.lineWidth = 4;
    ctx.beginPath();
    ctx.arc(0, -22 * s, (22 + u * 80) * s, 0, Math.PI * 2);
    ctx.stroke();
  }
  const g = ctx.createRadialGradient(0, 0, 0, 0, 0, 26 * s);
  g.addColorStop(0, rgba('#000000', 0.25));
  g.addColorStop(1, rgba('#000000', 0));
  ctx.fillStyle = g;
  ctx.beginPath();
  ctx.ellipse(0, 0, 26 * s, 9 * s, 0, 0, Math.PI * 2);
  ctx.fill();
  ctx.fillStyle = color;
  ctx.beginPath();
  ctx.arc(0, -40 * s, 22 * s, 0, Math.PI * 2);
  ctx.fill();
  ctx.beginPath();
  ctx.moveTo(-11 * s, -26 * s);
  ctx.lineTo(0, 0);
  ctx.lineTo(11 * s, -26 * s);
  ctx.closePath();
  ctx.fill();
  ctx.fillStyle = 'rgba(255,255,255,0.9)';
  ctx.beginPath();
  ctx.arc(-6 * s, -46 * s, 7 * s, 0, Math.PI * 2);
  ctx.fill();
  ctx.restore();
}

// ---------------------------------------------------------- medal / monument ---
export function medal(ctx, x, y, s = 1, t = 0) {
  ctx.save();
  ctx.translate(x, y);
  ctx.scale(s, s);
  const gl = ctx.createRadialGradient(0, 0, 0, 0, 0, 160);
  gl.addColorStop(0, `rgba(255,228,150,${0.3 + 0.12 * Math.sin(t * 2)})`);
  gl.addColorStop(1, 'rgba(255,228,150,0)');
  ctx.fillStyle = gl;
  ctx.beginPath();
  ctx.arc(0, 0, 160, 0, Math.PI * 2);
  ctx.fill();

  ctx.fillStyle = '#2f5fa8';
  ctx.beginPath();
  ctx.moveTo(-46, -150);
  ctx.lineTo(-6, -150);
  ctx.lineTo(0, -60);
  ctx.lineTo(-40, -60);
  ctx.closePath();
  ctx.fill();
  ctx.fillStyle = '#b8232a';
  ctx.beginPath();
  ctx.moveTo(46, -150);
  ctx.lineTo(6, -150);
  ctx.lineTo(0, -60);
  ctx.lineTo(40, -60);
  ctx.closePath();
  ctx.fill();

  const rg = ctx.createRadialGradient(-16, -16, 4, 0, 0, 74);
  rg.addColorStop(0, '#ffeaa0');
  rg.addColorStop(0.6, '#e8b93c');
  rg.addColorStop(1, '#9c7420');
  ctx.fillStyle = rg;
  ctx.beginPath();
  ctx.arc(0, 0, 74, 0, Math.PI * 2);
  ctx.fill();
  ctx.strokeStyle = '#8a6418';
  ctx.lineWidth = 5;
  ctx.stroke();

  ctx.fillStyle = '#fff6d0';
  starPath(ctx, 0, 0, 46, 20, 5);
  ctx.fill();
  ctx.restore();
}

export function starPath(ctx, x, y, rOuter, rInner, points = 5, rot = -Math.PI / 2) {
  ctx.beginPath();
  for (let i = 0; i < points * 2; i++) {
    const r = i % 2 ? rInner : rOuter;
    const a = rot + (i * Math.PI) / points;
    const px = x + Math.cos(a) * r;
    const py = y + Math.sin(a) * r;
    if (i) ctx.lineTo(px, py);
    else ctx.moveTo(px, py);
  }
  ctx.closePath();
}

export function samatCross(ctx, x, y, s = 1) {
  ctx.save();
  ctx.translate(x, y);
  ctx.scale(s, s);
  ctx.fillStyle = '#33514c';
  for (let i = 0; i < 4; i++) {
    const w = 250 - i * 42;
    ctx.fillRect(-w / 2, -22 - i * 32, w, 32);
  }
  ctx.fillStyle = '#41615a';
  ctx.fillRect(-30, -500, 60, 480);
  ctx.fillRect(-108, -430, 216, 48);
  ctx.fillStyle = 'rgba(255,240,190,0.3)';
  ctx.fillRect(-30, -500, 20, 480);
  ctx.restore();
}

export function riceMill(ctx, x, y, w = 300, h = 220, color = '#2a3038') {
  ctx.fillStyle = color;
  for (const sx of [0.12, 0.38, 0.62, 0.88]) ctx.fillRect(x + w * sx - 7, y - h * 0.42, 14, h * 0.46);
  ctx.fillRect(x, y - h, w, h * 0.62);
  ctx.beginPath();
  ctx.moveTo(x - 30, y - h);
  ctx.lineTo(x + w / 2, y - h - h * 0.46);
  ctx.lineTo(x + w + 30, y - h);
  ctx.closePath();
  ctx.fill();
  ctx.fillStyle = 'rgba(0,0,0,0.45)';
  ctx.fillRect(x + w * 0.4, y - h * 0.6, w * 0.2, h * 0.22);
}
