// Layered world pieces: skies, light, haze, terrain, foliage, atmosphere.
import { W, H, mulberry, rgba, mix, clamp, lerp, ellipse, roundRect, poly, wob } from './core.mjs';

export function sky(ctx, { top, mid, bot, glow, glowColor, horizon = 0.62, t = 0 }) {
  const g = ctx.createLinearGradient(0, 0, 0, H);
  g.addColorStop(0, top);
  g.addColorStop(0.34, mix(top, mid, 0.55));
  g.addColorStop(0.62, mid);
  g.addColorStop(1, bot);
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, W, H);
  if (glow) {
    const gy = H * horizon;
    const rg = ctx.createRadialGradient(W * 0.5, gy, 0, W * 0.5, gy, W * 1.05);
    rg.addColorStop(0, rgba(glowColor || glow, 0.3));
    rg.addColorStop(0.4, rgba(glowColor || glow, 0.1));
    rg.addColorStop(1, rgba(glowColor || glow, 0));
    ctx.fillStyle = rg;
    ctx.fillRect(0, 0, W, H);
  }
}

export function stars(ctx, seed = 7, t = 0, count = 90, alpha = 0.9) {
  const r = mulberry(seed);
  for (let i = 0; i < count; i++) {
    const x = r() * W;
    const y = r() * H * 0.72;
    const tw = 0.45 + 0.55 * Math.abs(Math.sin(t * (0.6 + r() * 1.4) + i));
    const size = 1.2 + r() * 2.6;
    ctx.fillStyle = `rgba(255,248,225,${alpha * tw * (0.4 + r() * 0.6)})`;
    ctx.beginPath();
    ctx.arc(x, y, size, 0, Math.PI * 2);
    ctx.fill();
  }
}

export function sunDisc(ctx, { x, y, r, color = '#ffd98a', core = '#fff3c4', t = 0, pulse = 0.02, rays = 0, rayColor }) {
  const p = 1 + pulse * Math.sin(t * 2.1);
  const g = ctx.createRadialGradient(x, y, r * 0.2, x, y, r * 3.6 * p);
  g.addColorStop(0, rgba(core, 0.85));
  g.addColorStop(0.14, rgba(color, 0.42));
  g.addColorStop(0.5, rgba(color, 0.1));
  g.addColorStop(1, rgba(color, 0));
  ctx.fillStyle = g;
  ctx.beginPath();
  ctx.arc(x, y, r * 3.6 * p, 0, Math.PI * 2);
  ctx.fill();

  if (rays) {
    ctx.save();
    ctx.translate(x, y);
    ctx.rotate(t * 0.07);
    ctx.globalCompositeOperation = 'lighter';
    for (let i = 0; i < rays; i++) {
      const a = (i / rays) * Math.PI * 2;
      const len = r * (3.6 + 1.4 * Math.sin(t * 0.5 + i));
      ctx.save();
      ctx.rotate(a);
      const rg = ctx.createLinearGradient(0, 0, len, 0);
      rg.addColorStop(0, rgba(rayColor || color, 0.12));
      rg.addColorStop(1, rgba(rayColor || color, 0));
      ctx.fillStyle = rg;
      ctx.beginPath();
      ctx.moveTo(0, -r * 0.35);
      ctx.lineTo(len, -r * 1.9);
      ctx.lineTo(len, r * 1.9);
      ctx.lineTo(0, r * 0.35);
      ctx.closePath();
      ctx.fill();
      ctx.restore();
    }
    ctx.restore();
  }

  ctx.fillStyle = radialCore(ctx, x, y, r, core, color);
  ctx.beginPath();
  ctx.arc(x, y, r * p, 0, Math.PI * 2);
  ctx.fill();
}

function radialCore(ctx, x, y, r, core, color) {
  const g = ctx.createRadialGradient(x - r * 0.25, y - r * 0.3, r * 0.1, x, y, r);
  g.addColorStop(0, core);
  g.addColorStop(0.55, mix(core, color, 0.55));
  g.addColorStop(1, color);
  return g;
}

export function clouds(ctx, { y, h = 120, color = '#ffffff', alpha = 0.14, t = 0, seed = 3, speed = 8, count = 7, spread = 1.3 }) {
  const r = mulberry(seed);
  for (let i = 0; i < count; i++) {
    const baseX = r() * W * spread;
    const drift = ((t * speed * (0.6 + r())) % (W * spread)) - W * 0.15;
    const x = baseX + drift - W * 0.2;
    const yy = y + (r() - 0.5) * h * 1.4;
    const rx = 240 + r() * 380;
    const ry = 34 + r() * 54;
    const g = ctx.createRadialGradient(x, yy, 0, x, yy, rx);
    g.addColorStop(0, rgba(color, alpha));
    g.addColorStop(0.55, rgba(color, alpha * 0.5));
    g.addColorStop(1, rgba(color, 0));
    ctx.save();
    ctx.translate(x, yy);
    ctx.scale(1, ry / rx);
    ctx.fillStyle = g;
    ctx.beginPath();
    ctx.arc(0, 0, rx, 0, Math.PI * 2);
    ctx.fill();
    ctx.restore();
  }
}

export function ridge(ctx, { y, amp = 70, color = '#000', seed = 1, phase = 0, freq = 2.1, base = H, waviness = 1 }) {
  const r = mulberry(seed);
  const a1 = 0.5 + r() * 0.7, a2 = 0.4 + r() * 0.9, p1 = r() * 6, p2 = r() * 6;
  ctx.beginPath();
  ctx.moveTo(-40, base);
  ctx.lineTo(-40, y);
  for (let x = -40; x <= W + 40; x += 12) {
    const u = x / W;
    const hh =
      Math.sin(u * Math.PI * freq + phase + p1) * amp * a1 +
      Math.sin(u * Math.PI * freq * 2.7 + phase * 1.4 + p2) * amp * 0.35 * a2 +
      Math.sin(u * Math.PI * freq * 5.3 + p2) * amp * 0.12 * waviness;
    ctx.lineTo(x, y + hh);
  }
  ctx.lineTo(W + 40, base);
  ctx.closePath();
  ctx.fillStyle = color;
  ctx.fill();
}

export function palmTree(ctx, x, y, s = 1, color = '#1b1b26', lean = 1, t = 0, sway = 0.05) {
  ctx.save();
  ctx.translate(x, y);
  ctx.scale(s, s);
  ctx.fillStyle = color;
  const hgt = 430;
  const bend = 62 * lean;

  // tapered trunk
  const trunk = (w0, w1) => {
    ctx.beginPath();
    ctx.moveTo(-w0, 0);
    ctx.quadraticCurveTo(-w0 * 0.7 + bend * 0.4, -hgt * 0.55, bend - w1, -hgt);
    ctx.lineTo(bend + w1, -hgt);
    ctx.quadraticCurveTo(w0 * 0.7 + bend * 0.4, -hgt * 0.55, w0, 0);
    ctx.closePath();
    ctx.fill();
  };
  trunk(20, 11);
  // trunk rings
  ctx.strokeStyle = 'rgba(0,0,0,0.18)';
  ctx.lineWidth = 3;
  for (let i = 1; i < 7; i++) {
    const u = i / 7;
    const cx = bend * (u * u) * 0.9;
    const cy = -hgt * u;
    ctx.beginPath();
    ctx.moveTo(cx - 15 + u * 4, cy);
    ctx.quadraticCurveTo(cx, cy + 6, cx + 15 - u * 4, cy);
    ctx.stroke();
  }

  const topx = bend, topy = -hgt;
  const w = Math.sin(t * 1.1) * sway;

  // fronds: tapered filled leaves
  for (let i = 0; i < 8; i++) {
    const a = -Math.PI / 2 + (i - 3.5) * 0.46 + w;
    const len = 250 - Math.abs(i - 3.5) * 20;
    const spread = 0.30 * (1 - Math.abs(i - 3.5) / 4.2) + 0.12;
    const ex = topx + Math.cos(a) * len;
    const ey = topy + Math.sin(a) * len * 0.62 + 60 + Math.abs(i - 3.5) * 12;
    const mx = topx + Math.cos(a) * len * 0.55;
    const my = topy + Math.sin(a) * len * 0.30 + 12 - 30;
    ctx.beginPath();
    ctx.moveTo(topx, topy);
    ctx.quadraticCurveTo(mx - Math.sin(a) * len * spread, my - Math.cos(a) * len * spread * 0.4, ex, ey);
    ctx.quadraticCurveTo(mx + Math.sin(a) * len * spread, my + Math.cos(a) * len * spread * 0.4, topx, topy);
    ctx.closePath();
    ctx.fill();
  }
  ctx.beginPath();
  ctx.arc(topx, topy + 8, 20, 0, Math.PI * 2);
  ctx.fill();
  for (let i = 0; i < 3; i++) {
    ctx.beginPath();
    ctx.arc(topx + Math.cos(i * 2.1) * 24, topy + 34 + i * 6, 11, 0, Math.PI * 2);
    ctx.fill();
  }
  ctx.restore();
}

export function groundShadow(ctx, x, y, rx, ry, alpha = 0.32) {
  const g = ctx.createRadialGradient(x, y, 0, x, y, Math.max(rx, ry));
  g.addColorStop(0, `rgba(0,0,0,${alpha})`);
  g.addColorStop(1, 'rgba(0,0,0,0)');
  ctx.save();
  ctx.translate(x, y);
  ctx.scale(1, ry / Math.max(1, rx));
  ctx.fillStyle = g;
  ctx.beginPath();
  ctx.arc(0, 0, Math.max(rx, ry), 0, Math.PI * 2);
  ctx.fill();
  ctx.restore();
}

export function grassField(ctx, { y = 1700, color = '#2a2a1c', seed = 5, count = 90, t = 0, minH = 26, maxH = 90 }) {
  const r = mulberry(seed);
  ctx.strokeStyle = color;
  ctx.lineCap = 'round';
  for (let i = 0; i < count; i++) {
    const x = r() * (W + 120) - 60;
    const hgt = lerp(minH, maxH, r());
    const sway = Math.sin(t * 1.6 + x * 0.01 + r() * 3) * (6 + hgt * 0.12);
    ctx.lineWidth = 3 + r() * 5;
    ctx.beginPath();
    ctx.moveTo(x, y + r() * 40);
    ctx.quadraticCurveTo(x + sway * 0.4, y - hgt * 0.6, x + sway, y - hgt);
    ctx.stroke();
  }
}

export function ground(ctx, { y = 1560, color = '#3a3324', color2, t = 0, seed = 2, rough = 26 }) {
  const r = mulberry(seed);
  ctx.beginPath();
  ctx.moveTo(-20, H + 20);
  ctx.lineTo(-20, y);
  for (let x = -20; x <= W + 20; x += 40) {
    const yy = y + Math.sin(x * 0.006 + r() * 0.2) * rough + Math.sin(x * 0.017) * rough * 0.35;
    ctx.lineTo(x, yy);
  }
  ctx.lineTo(W + 20, H + 20);
  ctx.closePath();
  const g = ctx.createLinearGradient(0, y - 40, 0, H);
  g.addColorStop(0, color);
  g.addColorStop(1, color2 || mix(color, '#000000', 0.45));
  ctx.fillStyle = g;
  ctx.fill();
}

export function dust(ctx, { x = 0, y = 700, w = W, h = 900, count = 60, t = 0, seed = 11, color = '#ffe8b0', size = 3, alpha = 0.4, rise = 30 }) {
  const r = mulberry(seed);
  for (let i = 0; i < count; i++) {
    const px = x + r() * w + Math.sin(t * 0.5 + i) * 22;
    const speed = 6 + r() * 16;
    const py = y + ((r() * h + t * speed) % h) - (t * rise) % h;
    const a = alpha * (0.35 + 0.65 * Math.abs(Math.sin(t * 0.8 + i * 1.7)));
    ctx.fillStyle = rgba(color, a);
    ctx.beginPath();
    ctx.arc(px, py, size * (0.5 + r()), 0, Math.PI * 2);
    ctx.fill();
  }
}

export function smokePlume(ctx, { x, y, t = 0, seed = 4, color = '#2a1a18', w = 120, h = 520, alpha = 0.5, drift = 40 }) {
  const r = mulberry(seed);
  for (let i = 0; i < 9; i++) {
    const u = ((i / 9 + (t * 0.09) % 1) % 1);
    const yy = y - u * h;
    const rr = w * (0.35 + u * 1.5);
    const off = Math.sin(u * 5 + seed) * drift * u;
    const g = ctx.createRadialGradient(x + off, yy, 0, x + off, yy, rr);
    g.addColorStop(0, rgba(color, alpha * (1 - u) * 0.85));
    g.addColorStop(1, rgba(color, 0));
    ctx.fillStyle = g;
    ctx.beginPath();
    ctx.arc(x + off, yy, rr, 0, Math.PI * 2);
    ctx.fill();
  }
}

export function fireGlow(ctx, { x, y, r = 90, t = 0, seed = 9, color = '#ff9a3c', core = '#fff0b0' }) {
  const fl = 0.85 + 0.15 * Math.sin(t * 13 + seed) + 0.08 * Math.sin(t * 21.7 + seed * 2);
  const g = ctx.createRadialGradient(x, y, 0, x, y, r * fl);
  g.addColorStop(0, rgba(core, 0.95));
  g.addColorStop(0.35, rgba(color, 0.55));
  g.addColorStop(1, rgba(color, 0));
  ctx.fillStyle = g;
  ctx.beginPath();
  ctx.arc(x, y, r * fl, 0, Math.PI * 2);
  ctx.fill();
  // embers
  const rr = mulberry(seed);
  for (let i = 0; i < 10; i++) {
    const u = ((i / 10 + (t * 0.25) % 1) % 1);
    const ex = x + (rr() - 0.5) * r * 0.9 + Math.sin(t * 2 + i) * 10;
    const ey = y - u * r * 2.4;
    ctx.fillStyle = rgba('#ffd27a', (1 - u) * 0.7);
    ctx.beginPath();
    ctx.arc(ex, ey, 2 + rr() * 3, 0, Math.PI * 2);
    ctx.fill();
  }
}

export function speedLines(ctx, { x = W / 2, y = H / 2, t = 0, count = 26, color = '#ffffff', alpha = 0.18, inner = 160, outer = 900, seed = 21 }) {
  const r = mulberry(seed);
  ctx.save();
  ctx.globalCompositeOperation = 'lighter';
  for (let i = 0; i < count; i++) {
    const a = r() * Math.PI * 2 + t * 0.15;
    const lw = 2 + r() * 8;
    const off = inner + ((t * 420 + r() * 800) % 700);
    const g = ctx.createLinearGradient(x + Math.cos(a) * off, y + Math.sin(a) * off, x + Math.cos(a) * (off + outer * 0.4), y + Math.sin(a) * (off + outer * 0.4));
    g.addColorStop(0, rgba(color, 0));
    g.addColorStop(0.5, rgba(color, alpha));
    g.addColorStop(1, rgba(color, 0));
    ctx.strokeStyle = g;
    ctx.lineWidth = lw;
    ctx.beginPath();
    ctx.moveTo(x + Math.cos(a) * off, y + Math.sin(a) * off);
    ctx.lineTo(x + Math.cos(a) * (off + outer * 0.45), y + Math.sin(a) * (off + outer * 0.45));
    ctx.stroke();
  }
  ctx.restore();
}

// cached overlays -----------------------------------------------------------
let vignetteCanvas = null;
export function vignette(ctx, strength = 0.62) {
  if (!vignetteCanvas) {
    const { createCanvas } = globalThis.__canvasLib;
    const c = createCanvas(W, H);
    const g = c.getContext('2d');
    const rg = g.createRadialGradient(W / 2, H * 0.5, W * 0.32, W / 2, H * 0.5, W * 1.02);
    rg.addColorStop(0, 'rgba(0,0,0,0)');
    rg.addColorStop(0.35, 'rgba(0,0,0,0.05)');
    rg.addColorStop(0.55, 'rgba(0,0,0,0.11)');
    rg.addColorStop(0.72, 'rgba(0,0,0,0.19)');
    rg.addColorStop(0.86, 'rgba(0,0,0,0.30)');
    rg.addColorStop(1, 'rgba(0,0,0,0.46)');
    g.fillStyle = rg;
    g.fillRect(0, 0, W, H);
    vignetteCanvas = c;
  }
  ctx.save();
  ctx.globalAlpha = strength;
  ctx.drawImage(vignetteCanvas, 0, 0);
  ctx.restore();
}

let grainPattern = null;
let grainCanvas = null;
function makeNoise(size, seed) {
  const { createCanvas } = globalThis.__canvasLib;
  const c = createCanvas(size, size);
  const g = c.getContext('2d');
  const img = g.createImageData(size, size);
  const r = mulberry(seed);
  for (let i = 0; i < img.data.length; i += 4) {
    const v = 96 + r() * 64;
    img.data[i] = v;
    img.data[i + 1] = v;
    img.data[i + 2] = v;
    img.data[i + 3] = 255;
  }
  g.putImageData(img, 0, 0);
  return c;
}

// Fine dither/grain pass. Breaks 8-bit gradient banding (sky bands) and adds texture.
export function grain(ctx, amount = 0.06, frame = 0) {
  if (!grainPattern) grainPattern = makeNoise(128, 99);
  if (!grainCanvas) {
    const { createCanvas } = globalThis.__canvasLib;
    grainCanvas = createCanvas(W, H);
    const g = grainCanvas.getContext('2d');
    const big = makeNoise(512, 41);
    g.fillStyle = '#808080';
    g.fillRect(0, 0, W, H);
    for (let x = 0; x < W; x += 512) for (let y = 0; y < H; y += 512) g.drawImage(big, x, y);
  }
  ctx.save();
  ctx.globalAlpha = amount;
  ctx.globalCompositeOperation = 'overlay';
  const ox = (frame * 41) % W, oy = (frame * 67) % H;
  ctx.drawImage(grainCanvas, -ox, -oy);
  ctx.drawImage(grainCanvas, W - ox, -oy);
  ctx.drawImage(grainCanvas, -ox, H - oy);
  ctx.drawImage(grainCanvas, W - ox, H - oy);
  ctx.restore();
}

export function glowPulse(ctx, x, y, r, color, alpha = 0.5) {
  const g = ctx.createRadialGradient(x, y, 0, x, y, r);
  g.addColorStop(0, rgba(color, alpha));
  g.addColorStop(1, rgba(color, 0));
  ctx.fillStyle = g;
  ctx.beginPath();
  ctx.arc(x, y, r, 0, Math.PI * 2);
  ctx.fill();
}

/**
 * Consistent environment staging: sky, clouds, sun, haze, mountain ridges, ground.
 * Returns the ground line so scenes can stand figures on it.
 */
export function stage(ctx, o = {}) {
  const {
    top = '#c4462a', mid = '#f0783c', bot = '#ffc98e',
    sunX = 0.5, sunY = 0.5, sunR = 110, sunColor = '#ffd489', sunCore = '#fff6d8', rays = 12,
    sunAlpha = 1, t = 0, cloudA = 0, cloudY = 0.26, cloudColor = '#ffd9ae', stars: starCount = 0,
    groundY = 1300, gTop = '#3a2418', gBot = '#120b07',
    haze = '#ff9a50', hazeA = 0.5,
    mountains = 2, mountainY = 0.58, mountainColor = '#8a4a3c', mountainColor2 = '#5e2f2c', mountainBase = null,
  } = o;

  sky(ctx, { top, mid, bot, glow: haze, glowColor: haze, horizon: sunY });
  if (starCount) stars(ctx, 31, t, starCount, 0.7);
  if (cloudA > 0) clouds(ctx, { y: H * cloudY, h: 240, color: cloudColor, alpha: cloudA, t, seed: 3, speed: 6 });
  if (sunR > 0) {
    ctx.save();
    ctx.globalAlpha = sunAlpha;
    sunDisc(ctx, { x: W * sunX, y: H * sunY, r: sunR, color: sunColor, core: sunCore, t, rays, rayColor: sunColor });
    ctx.restore();
  }
  // thin band of horizon light instead of a full-frame wash
  const hy = H * mountainY;
  const hg = ctx.createLinearGradient(0, hy - 190, 0, groundY + 90);
  hg.addColorStop(0, rgba(haze, 0));
  hg.addColorStop(0.62, rgba(haze, hazeA * 0.55));
  hg.addColorStop(1, rgba(haze, 0));
  ctx.fillStyle = hg;
  ctx.fillRect(0, hy - 190, W, groundY - hy + 280);

  if (mountains > 0) {
    ridge(ctx, { y: hy, amp: 76, color: mountainColor2, seed: 7, phase: 1.4, base: mountainBase || groundY + 40 });
    if (mountains > 1) ridge(ctx, { y: hy + 44, amp: 50, color: mountainColor, seed: 3, phase: 3.1, base: mountainBase || groundY + 40 });
  }
  ground(ctx, { y: groundY, color: gTop, color2: gBot, seed: 5, rough: 12 });
  return groundY;
}


// Filmic finish: warm highlight / cool shadow split, used on every frame.
export function grade(ctx, { warm = '#ffb066', cool = '#25344d', amount = 0.16 } = {}) {
  ctx.save();
  ctx.globalCompositeOperation = 'soft-light';
  ctx.globalAlpha = amount;
  const g = ctx.createLinearGradient(0, 0, 0, H);
  g.addColorStop(0, warm);
  g.addColorStop(0.55, '#8a8a8a');
  g.addColorStop(1, cool);
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, W, H);
  ctx.restore();
}
