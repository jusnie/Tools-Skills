// Slim, reference-accurate soldier rig: realistic-ish proportions, clean vector
// outlines, gradient shading and rim light — matched to the painted plates.
import { starPath } from './figures.mjs';
import { ellipse, clamp, mix as mixHex } from './core.mjs';

const OL = '#241a12';          // outline
const SKIN = '#d9a778';
const SKIN_D = '#b07c52';

function grad(ctx, x1, y1, x2, y2, c1, c2) {
  const g = ctx.createLinearGradient(x1, y1, x2, y2);
  g.addColorStop(0, c1);
  g.addColorStop(1, c2);
  return g;
}

// tapered limb drawn as outline pass + fill pass
function limb(ctx, pts, w, fill, { outline = OL, ol = 4 } = {}) {
  ctx.lineCap = 'round';
  ctx.lineJoin = 'round';
  if (outline) {
    ctx.strokeStyle = outline;
    ctx.lineWidth = w + ol * 2;
    ctx.beginPath();
    ctx.moveTo(pts[0][0], pts[0][1]);
    for (let i = 1; i < pts.length; i++) ctx.lineTo(pts[i][0], pts[i][1]);
    ctx.stroke();
  }
  ctx.strokeStyle = fill;
  ctx.lineWidth = w;
  ctx.beginPath();
  ctx.moveTo(pts[0][0], pts[0][1]);
  for (let i = 1; i < pts.length; i++) ctx.lineTo(pts[i][0], pts[i][1]);
  ctx.stroke();
}

function boot(ctx, x, y, dir, s, color, ow = 3) {
  ctx.save();
  ctx.fillStyle = color;
  ctx.strokeStyle = OL;
  ctx.lineWidth = ow;
  const w = s * 0.042, hb = s * 0.115;
  ctx.beginPath();
  ctx.moveTo(x - w * 0.8, y - hb);
  ctx.lineTo(x + w * 0.8, y - hb);
  ctx.lineTo(x + w * 0.9, y - s * 0.012);
  ctx.lineTo(x + dir * s * 0.075, y - s * 0.006);
  ctx.quadraticCurveTo(x + dir * s * 0.09, y + s * 0.008, x + dir * s * 0.05, y + s * 0.014);
  ctx.lineTo(x - w, y + s * 0.014);
  ctx.closePath();
  ctx.fill();
  ctx.stroke();
  ctx.restore();
}

/* Poses: stand | march | run | kneel | aim | salute | carry | listen | dig | cheer */
export function soldier(ctx, x, y, h, opts = {}) {
  const {
    facing = 1, pose = 'stand', phase = 0, t = 0,
    palette = {}, apron = false, helmetOn = true, rifle = false, ladle = false,
    backpack = false, outline = true, alpha = 1, rim = null, hat = false, coat = false, face = true,
  } = opts;

  const P = {
    uniform: '#7c8a4e', uniformDark: '#5e6a3a', pants: '#8a8f5e', pantsDark: '#666b44',
    helmet: '#77824a', helmetDark: '#565f36', boot: '#4a3a2c', skin: SKIN, skinDark: SKIN_D,
    ...palette,
  };

  const s = h;
  const head = s * 0.088;
  const shoulderY = -s * 0.775;
  const waistY = -s * 0.455;
  const hipY = -s * 0.46;
  const kneeY = -s * 0.225;
  const footY = 0;
  const shoulderW = s * 0.125;
  const limbW = s * 0.058;
  const legW = s * 0.06;
  const OW = Math.max(2.2, s * 0.013);

  ctx.save();
  ctx.globalAlpha = alpha;
  ctx.translate(x, y);
  ctx.scale(facing, 1);

  const t2 = t + phase;
  const bob = pose === 'stand' ? Math.sin(t2 * 2) * s * 0.004 : 0;
  const step = Math.sin(t2 * 7);

  // ---- shadow on the ground
  ctx.save();
  ctx.globalAlpha = alpha * 0.35;
  ctx.fillStyle = '#000';
  ellipse(ctx, 0, 2, s * 0.22, s * 0.045);
  ctx.fill();
  ctx.restore();

  // ---- legs
  let l1 = 0, l2 = 0, k1 = 0, k2 = 0;
  if (pose === 'march' || pose === 'run') {
    const a = pose === 'run' ? 0.75 : 0.38;
    l1 = step * a; l2 = -step * a;
    k1 = Math.max(0, step) * a * 0.8; k2 = Math.max(0, -step) * a * 0.8;
  } else if (pose === 'kneel') {
    l1 = 0.1; l2 = -0.9; k2 = 1.4;
  } else if (pose === 'aim') {
    l1 = 0.26; l2 = -0.28;
  } else if (pose === 'dig') {
    l1 = 0.22; l2 = -0.2;
  }
  const legColor = grad(ctx, -s * 0.06, hipY, s * 0.06, footY, P.pants, P.pantsDark);
  const hipL = -s * 0.055, hipR = s * 0.055;

  const drawLeg = (hx, sw, bend) => {
    const kx = hx + Math.sin(sw) * s * 0.21;
    const ky = kneeY + Math.cos(sw) * s * 0.0 - Math.abs(Math.sin(sw)) * s * 0.02;
    const fx = kx + Math.sin(sw - bend * 0.5) * s * 0.2;
    limb(ctx, [[hx, hipY + bob], [kx, ky], [fx, pose === 'kneel' ? footY - s * 0.02 : footY - s * 0.03]], legW, legColor, { outline: outline ? OL : null, ol: OW });
    boot(ctx, fx, footY + bob * 0.2, 1, s, P.boot, OW);
    return fx;
  };
  drawLeg(hipL, -l2, k2);
  drawLeg(hipR, -l1, k1);

  // ---- backpack
  if (backpack) {
    ctx.save();
    ctx.fillStyle = P.uniformDark;
    ctx.strokeStyle = OL;
    ctx.lineWidth = 3.5;
    const bx = -s * 0.145, by = shoulderY + s * 0.03;
    ctx.beginPath();
    ctx.roundRect(bx, by, s * 0.085, s * 0.19, s * 0.02);
    ctx.fill();
    ctx.stroke();
    ctx.restore();
  }

  // ---- rifle (drawn behind the torso, slung across the back)
  if (rifle) {
    ctx.save();
    ctx.translate(-s * 0.02, -s * 0.30);
    ctx.rotate(pose === 'aim' ? -1.35 : -0.92);
    const bl = s * 0.40;
    ctx.strokeStyle = OL;
    ctx.lineWidth = 2.4;
    // stock
    ctx.fillStyle = '#6b4a2e';
    ctx.beginPath();
    ctx.moveTo(-s * 0.10, -s * 0.028);
    ctx.lineTo(-s * 0.10, s * 0.028);
    ctx.lineTo(s * 0.02, s * 0.022);
    ctx.lineTo(s * 0.02, -s * 0.022);
    ctx.closePath();
    ctx.fill();
    ctx.stroke();
    // body + barrel
    ctx.fillStyle = '#4a4a44';
    ctx.beginPath();
    ctx.rect(s * 0.02, -s * 0.020, bl * 0.5, s * 0.040);
    ctx.fill();
    ctx.stroke();
    ctx.fillStyle = '#2f2f2c';
    ctx.beginPath();
    ctx.rect(s * 0.22, -s * 0.013, bl * 0.55, s * 0.024);
    ctx.fill();
    ctx.stroke();
    // sling
    ctx.strokeStyle = '#3d2f22';
    ctx.lineWidth = s * 0.013;
    ctx.beginPath();
    ctx.moveTo(-s * 0.07, s * 0.02);
    ctx.quadraticCurveTo(s * 0.10, s * 0.10, s * 0.30, s * 0.02);
    ctx.stroke();
    ctx.restore();
  }

  // ---- torso
  const torsoPath = () => {
    ctx.beginPath();
    ctx.moveTo(-shoulderW, shoulderY + bob);
    ctx.quadraticCurveTo(0, shoulderY + bob - s * 0.018, shoulderW, shoulderY + bob);
    ctx.lineTo(shoulderW * 0.74, waistY + bob);
    ctx.quadraticCurveTo(0, waistY + bob + s * 0.012, -shoulderW * 0.74, waistY + bob);
    ctx.closePath();
  };
  const shirt = grad(ctx, -shoulderW, shoulderY, shoulderW, waistY, P.uniform, P.uniformDark);
  if (outline) {
    ctx.strokeStyle = OL;
    ctx.lineWidth = 5;
    torsoPath();
    ctx.stroke();
  }
  ctx.fillStyle = shirt;
  torsoPath();
  ctx.fill();

  // shoulder straps
  ctx.strokeStyle = P.uniformDark;
  ctx.lineWidth = s * 0.026;
  ctx.beginPath();
  ctx.moveTo(-shoulderW * 0.42, shoulderY + bob + s * 0.008);
  ctx.lineTo(-shoulderW * 0.3, waistY + bob);
  ctx.moveTo(shoulderW * 0.42, shoulderY + bob + s * 0.008);
  ctx.lineTo(shoulderW * 0.3, waistY + bob);
  ctx.stroke();
  // belt
  ctx.fillStyle = P.boot;
  ctx.fillRect(-shoulderW * 0.76, waistY + bob - s * 0.012, shoulderW * 1.52, s * 0.036);

  // apron
  if (apron) {
    ctx.fillStyle = '#e7e2d2';
    ctx.strokeStyle = OL;
    ctx.lineWidth = OW * 0.8;
    ctx.beginPath();
    ctx.moveTo(-s * 0.058, shoulderY + s * 0.055);
    ctx.lineTo(s * 0.058, shoulderY + s * 0.055);
    ctx.lineTo(s * 0.072, waistY + s * 0.03);
    ctx.lineTo(-s * 0.072, waistY + s * 0.03);
    ctx.closePath();
    ctx.fill();
    ctx.stroke();
  }

  // ---- arms
  const armW = limbW;
  const armColor = grad(ctx, -s * 0.15, shoulderY, s * 0.15, waistY, P.uniform, P.uniformDark);
  const shX = shoulderW * 0.86;
  const drawArm = (sign, angle, elbow, handOpts = {}) => {
    const sx = sign * shX;
    const sy = shoulderY + bob + s * 0.02;
    const ex = sx + Math.sin(angle) * s * 0.155 * sign;
    const ey = sy + Math.cos(angle) * s * 0.155;
    const hx = ex + Math.sin(angle + elbow) * s * 0.15 * sign;
    const hy = ey + Math.cos(angle + elbow) * s * 0.15;
    limb(ctx, [[sx, sy], [ex, ey], [hx, hy]], armW, armColor, { outline: outline ? OL : null, ol: OW });
    // hand
    ctx.fillStyle = P.skin;
    if (outline) { ctx.strokeStyle = OL; ctx.lineWidth = 3; }
    ctx.beginPath();
    ctx.arc(hx, hy, armW * 0.46, 0, Math.PI * 2);
    ctx.fill();
    if (outline) ctx.stroke();
    if (handOpts.ladle) {
      ctx.strokeStyle = '#c9c2b0';
      ctx.lineWidth = s * 0.012;
      ctx.beginPath();
      ctx.moveTo(hx, hy);
      ctx.lineTo(hx + s * 0.12, hy + s * 0.06);
      ctx.stroke();
      ctx.fillStyle = '#b9b2a0';
      ctx.beginPath();
      ctx.ellipse(hx + s * 0.13, hy + s * 0.068, s * 0.022, s * 0.014, 0.4, 0, Math.PI * 2);
      ctx.fill();
    }
    return [hx, hy];
  };

  let handIcon = {};
  let a1 = 0.16, e1 = 0.25, a2 = -0.16, e2 = -0.25;
  if (pose === 'march' || pose === 'run') {
    const sw = (pose === 'run' ? 0.9 : 0.6) * step;
    a1 = sw; e1 = 0.5; a2 = -sw; e2 = -0.5;
  } else if (pose === 'aim') {
    a1 = 1.15; e1 = 0.85; a2 = 1.45; e2 = 0.75;
  } else if (pose === 'salute') {
    a1 = 2.5; e1 = -1.0;
  } else if (pose === 'carry') {
    a1 = 1.1; e1 = 1.0; a2 = 1.0; e2 = 1.05;
  } else if (pose === 'listen') {
    a1 = 1.2; e1 = 0.9;
  } else if (pose === 'cheer') {
    a1 = 2.5; e1 = 0.45; a2 = 2.3; e2 = 0.5;
  } else if (pose === 'dig') {
    a1 = 0.75; e1 = 0.95; a2 = 0.55; e2 = 1.0;
  } else if (pose === 'kneel') {
    a1 = 0.9; e1 = 0.8; a2 = 0.2; e2 = 0.4;
  }
  if (ladle) handIcon.ladle = true;
  drawArm(-1, a2, e2, {});
  const hand = drawArm(1, a1, e1, handIcon);

  // ---- head + neck
  const headY = shoulderY - s * 0.055 + bob;
  ctx.fillStyle = P.skinDark;
  ctx.fillRect(-s * 0.03, headY, s * 0.06, s * 0.05);
  ctx.fillStyle = grad(ctx, -head, headY, head, headY + head * 2, P.skin, P.skinDark);
  if (outline) { ctx.strokeStyle = OL; ctx.lineWidth = 3.5; }
  ctx.beginPath();
  ctx.ellipse(s * 0.008, headY - head * 0.55, head * 0.92, head, 0, 0, Math.PI * 2);
  ctx.fill();
  if (outline) ctx.stroke();

  // face
  const fy = headY - head * 0.52;
  if (!face) { ctx.restore(); return; }
  {
  ctx.fillStyle = '#241a12';
  ctx.beginPath();
  ctx.ellipse(s * 0.025, fy, head * 0.13, head * 0.17, 0, 0, Math.PI * 2);
  ctx.fill();
  ctx.beginPath();
  ctx.ellipse(s * 0.085, fy - head * 0.02, head * 0.12, head * 0.16, 0, 0, Math.PI * 2);
  ctx.fill();
  ctx.fillStyle = 'rgba(255,255,255,0.75)';
  ctx.beginPath();
  ctx.arc(s * 0.005, fy - head * 0.05, head * 0.045, 0, Math.PI * 2);
  ctx.fill();
  // nose + mouth
  ctx.strokeStyle = '#a5713f';
  ctx.lineWidth = head * 0.1;
  ctx.beginPath();
  ctx.moveTo(s * 0.055, fy + head * 0.12);
  ctx.lineTo(s * 0.06, fy + head * 0.26);
  ctx.stroke();
  ctx.strokeStyle = '#7d4c2c';
  ctx.lineWidth = head * 0.09;
  ctx.beginPath();
  ctx.moveTo(s * 0.03, fy + head * 0.55);
  ctx.quadraticCurveTo(s * 0.058, fy + head * 0.66, s * 0.086, fy + head * 0.5);
  ctx.stroke();
  }

  // helmet / hat
  if (helmetOn) {
    const hy = headY - head * 0.78;
    ctx.fillStyle = grad(ctx, -head, hy, head, hy, P.helmet, P.helmetDark);
    if (outline) { ctx.strokeStyle = OL; ctx.lineWidth = 3.5; }
    ctx.beginPath();
    ctx.ellipse(s * 0.008, hy - head * 0.1, head * 1.12, head * 0.92, 0, Math.PI, Math.PI * 2);
    ctx.fill();
    if (outline) ctx.stroke();
    // brim
    ctx.beginPath();
    ctx.ellipse(s * 0.008, hy - head * 0.1, head * 1.36, head * 0.22, 0, 0, Math.PI * 2);
    ctx.fill();
    if (outline) ctx.stroke();
  } else if (hat) {
    ctx.fillStyle = '#8b7a52';
    ctx.strokeStyle = OL;
    ctx.lineWidth = 3;
    ctx.beginPath();
    ctx.ellipse(s * 0.01, headY - head * 0.95, head * 1.7, head * 0.3, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.stroke();
    ctx.beginPath();
    ctx.ellipse(s * 0.01, headY - head * 1.15, head * 0.8, head * 0.45, 0, Math.PI, Math.PI * 2);
    ctx.fill();
    ctx.stroke();
  }

  // rim light on the sun side
  if (rim) {
    ctx.globalCompositeOperation = 'lighter';
    ctx.strokeStyle = rim.color || '#ffd9a0';
    ctx.lineWidth = s * 0.012;
    ctx.globalAlpha = alpha * (rim.a || 0.55);
    ctx.beginPath();
    ctx.moveTo(shoulderW * 0.9, shoulderY + bob + s * 0.02);
    ctx.quadraticCurveTo(shoulderW * 1.02, waistY * 0.6, shoulderW * 0.8, waistY + bob);
    ctx.stroke();
    ctx.restore();
    ctx.save();
    ctx.globalAlpha = alpha;
  }

  ctx.restore();
}

// small silhouette crowd for background columns
export function column(ctx, { x0, x1, y, n = 8, h = 150, t = 0, color = '#1d2429', speed = 0.4, seed = 1 }) {
  ctx.save();
  ctx.fillStyle = color;
  for (let i = 0; i < n; i++) {
    const p = ((i / n) + (t * speed * 0.06) + seed * 0.01) % 1;
    const x = x0 + (x1 - x0) * p;
    const sc = 0.72 + 0.28 * (1 - Math.abs(p - 0.5) * 1.4);
    drawSilhouette(ctx, x, y, h * sc, Math.sin(t * 4 + i) * 0.08);
  }
  ctx.restore();
}

function drawSilhouette(ctx, x, y, h, swing) {
  ctx.save();
  ctx.translate(x, y);
  const r = h * 0.075;
  ctx.beginPath();
  ctx.arc(0, -h * 0.9, r, 0, Math.PI * 2);
  ctx.fill();
  ctx.beginPath();
  ctx.moveTo(-h * 0.09, -h * 0.82);
  ctx.lineTo(h * 0.09, -h * 0.82);
  ctx.lineTo(h * 0.075, -h * 0.42);
  ctx.lineTo(-h * 0.075, -h * 0.42);
  ctx.closePath();
  ctx.fill();
  ctx.lineWidth = h * 0.055;
  ctx.lineCap = 'round';
  ctx.strokeStyle = ctx.fillStyle;
  ctx.beginPath();
  ctx.moveTo(-h * 0.04, -h * 0.44);
  ctx.lineTo(-h * 0.04 + swing * h * 0.1, 0);
  ctx.moveTo(h * 0.04, -h * 0.44);
  ctx.lineTo(h * 0.04 - swing * h * 0.1, 0);
  ctx.stroke();
  // rifle
  ctx.lineWidth = h * 0.022;
  ctx.beginPath();
  ctx.moveTo(-h * 0.02, -h * 0.5);
  ctx.lineTo(h * 0.16, -h * 0.86);
  ctx.stroke();
  ctx.restore();
}
