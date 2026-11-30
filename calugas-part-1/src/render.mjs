// Frame renderer: composes a scene under a virtual camera, then burns type overlays.
import { createCanvas, GlobalFonts } from '@napi-rs/canvas';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { W, H, FPS, clamp, lerp, easeOut, easeInOut, rgba } from './lib/core.mjs';
import { vignette, grain, speedLines, grade } from './lib/world.mjs';
import * as T from './lib/type.mjs';
import * as A1 from './scenes/act1.mjs';
import * as A2 from './scenes/act2.mjs';
import * as A3 from './scenes/act3.mjs';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
globalThis.__canvasLib = { createCanvas };

const FONT_DIR = path.join(ROOT, 'assets', 'fonts');
let fontsReady = false;
export function loadFonts() {
  if (fontsReady) return;
  const reg = [
    ['Anton-Regular.ttf', 'Anton'],
    ['BebasNeue-Regular.ttf', 'Bebas'],
    ['Oswald-Medium.ttf', 'Oswald'],
    ['Oswald-Bold.ttf', 'OswaldBold'],
    ['Inter-SemiBold.ttf', 'InterSemi'],
    ['Inter-ExtraBold.ttf', 'InterExtra'],
    ['Inter-Regular.ttf', 'Inter'],
  ];
  for (const [f, name] of reg) GlobalFonts.registerFromPath(path.join(FONT_DIR, f), name);
  fontsReady = true;
}

export const BEATS = JSON.parse(fs.readFileSync(path.join(ROOT, 'data', 'beats.json'), 'utf8')).beats;

const SCENES = {
  hook: A1.hook,
  globe: A1.globeScene,
  bataan: A1.bataan,
  scouts: A1.scouts,
  fallback: A1.fallback,
  shelled: A1.shelled,
  cooking: A2.cooking,
  silent: A2.silent,
  sixteen: A2.sixteen,
  barrage: A2.barrage,
  didnt: A2.didnt,
  gun: A2.gun,
  dinner: A3.dinner,
  buried: A3.buried,
  escape: A3.escape,
  medal: A3.medalScene,
  fifty: A3.fifty,
  cta: A3.cta,
};

// Fixed estimate used before the voice track exists.
export const EST_DUR = [4.1, 3.0, 3.0, 4.1, 3.3, 3.7, 3.0, 3.0, 3.0, 3.3, 3.0, 4.1, 3.3, 3.3, 4.1, 3.3, 4.8, 4.5];

export function loadTimeline() {
  const p = path.join(ROOT, 'data', 'timeline.json');
  if (fs.existsSync(p)) return JSON.parse(fs.readFileSync(p, 'utf8'));
  let t = 0;
  const beats = BEATS.map((b, i) => {
    const dur = EST_DUR[i] ?? 4;
    const o = { ...b, start: t, dur, wordTimes: T.wordTimes(b.caption, dur * 0.86, 0.18) };
    t += dur;
    return o;
  });
  return { total: t, beats };
}

function applyCamera(ctx, beat, u, t, frame) {
  const cam = beat.cam || {};
  const eased = cam.type === 'zoomPin' ? easeInOut(Math.pow(u, 0.8)) : easeInOut(u);
  const panLike = cam.type === 'pan' || cam.type === 'whip';
  let zoom = panLike ? lerp(1.0, 1.05, eased) : lerp(cam.from ?? 1, cam.to ?? 1, eased);
  let dx = 0;
  let dy = 0;
  if (cam.type === 'pan') dx = lerp(cam.from ?? 0, cam.to ?? 0, easeInOut(u));
  if (cam.type === 'rise') {
    dy = lerp(26, -22, easeInOut(u));
    dx = Math.sin(u * 2.2) * 8;
  }
  if (cam.type === 'whip') {
    dx = lerp(cam.from ?? 0, cam.to ?? 0, easeOut(clamp(u * 2.6)));
  }
  if (beat.shake) {
    const amp = 16 * (1 - clamp(t / Math.max(0.8, beat.dur * 0.9))) + 3;
    dx += Math.sin(frame * 2.1) * amp;
    dy += Math.cos(frame * 2.7) * amp * 0.7;
    zoom *= 1 + Math.sin(frame * 1.3) * 0.004;
  }
  const [ox, oy] = cam.origin || [W / 2, H * 0.52];
  ctx.translate(ox + dx, oy + dy);
  ctx.scale(zoom, zoom);
  ctx.translate(-ox, -oy);
}

const GRADES = {
  hook: { warm: '#f2b01e', cool: '#14264a', amount: 0.14 },
  globe: { warm: '#4fb8e0', cool: '#0b2038', amount: 0.14 },
  bataan: { warm: '#5fe0c0', cool: '#08202a', amount: 0.12 },
  recovered: { warm: '#ffb066', cool: '#25344d', amount: 0.16 },
};
function getGrade(beat) {
  if (beat.scene === 'hook') return GRADES.hook;
  if (beat.scene === 'globe') return GRADES.globe;
  if (beat.scene === 'bataan') return GRADES.bataan;
  if (['silent', 'buried', 'escape', 'dinner'].includes(beat.scene)) return { warm: '#8fa8c8', cool: '#1a2230', amount: 0.14 };
  return GRADES.recovered;
}

export function renderFrame(ctx, beat, tLocal, frame, globalT) {
  const u = clamp(tLocal / beat.dur);
  ctx.save();
  applyCamera(ctx, beat, u, tLocal, frame);
  const fn = SCENES[beat.scene];
  fn(ctx, { t: tLocal, u, dur: beat.dur, beat, frame, W, H });
  ctx.restore();

  // cut flash
  if (beat.flash) {
    const a = 1 - clamp(tLocal / 0.16);
    if (a > 0) T.flash(ctx, a * 0.55);
  }

  grade(ctx, getGrade(beat));
  vignette(ctx, 0.5);
  // cinematic bottom scrim so figures never collide with the frame edge
  const scrim = ctx.createLinearGradient(0, H * 0.82, 0, H);
  scrim.addColorStop(0, 'rgba(0,0,0,0)');
  scrim.addColorStop(1, 'rgba(0,0,0,0.5)');
  ctx.fillStyle = scrim;
  ctx.fillRect(0, H * 0.82, W, H * 0.18);

  // ---- type layer ----
  if (beat.plate) T.plate(ctx, { l1: beat.plate.l1, l2: beat.plate.l2, t: tLocal });
  if (beat.big) T.bigNumber(ctx, { text: beat.big.text, sub: beat.big.sub, t: tLocal, y: beat.big.y, size: beat.big.text.length > 3 ? 170 : 250, start: 0.12 });
  if (beat.stamp) T.stamp(ctx, { text: beat.stamp.text, t: tLocal, y: beat.stamp.y, rot: beat.stamp.rot ?? -0.12, start: 0.5 });
  if (beat.scene === 'hook') T.seriesTitle(ctx, { t: tLocal, y: 260 });
  if (beat.scene === 'globe') T.partLabel(ctx, { t: tLocal });
  if (beat.scene === 'cta') {
    T.endCard(ctx, { t: tLocal - 0.05, headline: ['WHICH', 'COUNTRY', 'NEXT?'] });
  }

  if (beat.scene !== 'cta') {
    T.caption(ctx, {
      text: beat.caption,
      highlight: beat.highlight || [],
      times: beat.wordTimes,
      t: tLocal,
      y: beat.captionY || 1340,
      size: beat.caption.length > 52 ? 76 : 88,
    });
  }
  // the end card carries the spoken words on screen, so beat 18 has no caption (keeps the safe zone clean)

  grain(ctx, 0.07, frame);
}

export function makeCanvas() {
  loadFonts();
  const canvas = createCanvas(W, H);
  return { canvas, ctx: canvas.getContext('2d') };
}

// ------------------------------------------------------------------- CLI ----
if (process.argv[1] && process.argv[1].endsWith('render.mjs')) {
  const cmd = process.argv[2] || 'still';
  const tl = loadTimeline();
  const outDir = path.join(ROOT, 'build', 'stills');
  fs.mkdirSync(outDir, { recursive: true });
  const { canvas, ctx } = makeCanvas();

  if (cmd === 'still') {
    const list = (process.argv[3] || '1,4,7,12,16').split(',').map(Number);
    for (const n of list) {
      const b = tl.beats[n - 1];
      const tLocal = b.dur * 0.9;
      ctx.clearRect(0, 0, W, H);
      renderFrame(ctx, b, tLocal, Math.round(b.start * FPS) + Math.round(tLocal * FPS), b.start + tLocal);
      const f = path.join(outDir, `beat-${String(n).padStart(2, '0')}.jpg`);
      fs.writeFileSync(f, canvas.toBuffer('image/jpeg', 0.92));
      console.log('wrote', f);
    }
  }

  if (cmd === 'sheet') {
    const cols = 6, rows = Math.ceil(tl.beats.length / cols);
    const cw = 340, ch = Math.round((cw * H) / W);
    const sheet = createCanvas(cols * (cw + 10) + 10, rows * (ch + 10) + 10);
    const s = sheet.getContext('2d');
    s.fillStyle = '#101010';
    s.fillRect(0, 0, sheet.width, sheet.height);
    tl.beats.forEach((b, i) => {
      const tLocal = b.dur * 0.9;
      ctx.clearRect(0, 0, W, H);
      renderFrame(ctx, b, tLocal, i * 7, b.start + tLocal);
      const x = 10 + (i % cols) * (cw + 10);
      const y = 10 + Math.floor(i / cols) * (ch + 10);
      s.drawImage(canvas, x, y, cw, ch);
      s.fillStyle = 'rgba(0,0,0,0.75)';
      s.fillRect(x, y, cw, 26);
      s.fillStyle = '#ffd24a';
      s.font = '16px InterSemi';
      s.fillText(`${b.start.toFixed(1)}s ${b.label}  #${b.n}`, x + 8, y + 18);
      s.strokeStyle = '#ffd24a';
      s.lineWidth = 3;
      s.strokeRect(x, y, cw, ch);
    });
    const f = path.join(ROOT, 'build', 'sheet', 'sheet_preview.jpg');
    fs.mkdirSync(path.dirname(f), { recursive: true });
    fs.writeFileSync(f, sheet.toBuffer('image/jpeg', 0.9));
    console.log('wrote', f, sheet.width, sheet.height);
  }
}
