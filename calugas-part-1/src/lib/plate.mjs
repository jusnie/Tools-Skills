// Painted environment plates + Ken Burns camera.
import { loadImage } from '@napi-rs/canvas';
import { W, H, clamp } from './core.mjs';

export const PLATES = new Map();

const FILES = [
  'p01_parade', 'p02_shelled', 'p03_camp', 'p04_ground', 'p05_gun',
  'p06_road', 'p07_mill', 'p08_ceremony', 'p09_memorial', 'p10_globe',
];

export async function initPlates(dir) {
  await Promise.all(FILES.map(async (name) => {
    for (const p of [`${dir}/proc/${name}.jpg`, `${dir}/${name}.jpg`]) {
      try {
        PLATES.set(name, await loadImage(p));
        return;
      } catch (e) { /* try next */ }
    }
    console.error('plate missing', name);
  }));
}

// Draw a plate covering the frame, slowly pushing in and drifting.
export function plate(ctx, name, { zoom = 1, dx = 0, dy = 0, cx = 0.5, cy = 0.5 } = {}) {
  const img = PLATES.get(name);
  if (!img) {
    ctx.fillStyle = '#20242c';
    ctx.fillRect(0, 0, W, H);
    return;
  }
  const cov = Math.max(W / img.width, H / img.height);
  const s = cov * zoom;
  const sw = W / s, sh = H / s;
  const sx = clamp(img.width * cx - sw / 2 + dx / s * -1, 0, img.width - sw);
  const sy = clamp(img.height * cy - sh / 2 + dy / s * -1, 0, img.height - sh);
  ctx.drawImage(img, sx, sy, sw, sh, 0, 0, W, H);
}

// slow camera move over a beat: returns {zoom, dx, dy}
export function ken(p, { from = 1.0, to = 1.05, panX = 0, panY = 0 } = {}) {
  const e = p * p * (3 - 2 * p);
  return {
    zoom: from + (to - from) * e,
    dx: panX * e,
    dy: panY * e,
  };
}
