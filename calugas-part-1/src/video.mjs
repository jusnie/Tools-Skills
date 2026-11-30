// Renders the whole timeline to H.264 and muxes the narration track.
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { W, H, FPS } from './lib/core.mjs';
import { makeCanvas, renderFrame, loadTimeline, loadPlates } from './render.mjs';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
await loadPlates();
const FF = process.env.FFMPEG || '/tmp/venv/lib/python3.11/site-packages/imageio_ffmpeg/binaries/ffmpeg-linux-x86_64-v9.0.2';

const args = process.argv.slice(2);
const range = args.find((a) => a.startsWith('--beats='));
const outName = args.find((a) => a.startsWith('--out='))?.split('=')[1] || 'build/video_silent.mp4';
const quality = args.find((a) => a.startsWith('--crf='))?.split('=')[1] || '19';

const timeline = loadTimeline();
let beats = timeline.beats;
if (range) {
  const list = range.split('=')[1].split(',').map(Number);
  beats = beats.filter((b) => list.includes(b.n));
}
const total = beats.reduce((a, b) => a + b.dur, 0);
const startAt = range ? beats[0].start : 0;

const outPath = path.join(ROOT, outName);
fs.mkdirSync(path.dirname(outPath), { recursive: true });

const ff = spawn(FF, [
  '-hide_banner', '-loglevel', 'error', '-y',
  '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', `${W}x${H}`, '-r', String(FPS), '-i', '-',
  '-c:v', 'libx264', '-preset', 'medium', '-crf', String(quality),
  '-pix_fmt', 'yuv420p', '-movflags', '+faststart', '-g', '60', outPath,
], { stdio: ['pipe', 'inherit', 'inherit'] });

const { canvas, ctx } = makeCanvas();
const frames = Math.round(total * FPS);
let idx = 0;

function writeFrame(buf) {
  return new Promise((resolve) => {
    if (ff.stdin.write(buf)) resolve();
    else ff.stdin.once('drain', resolve);
  });
}

const t0 = Date.now();
for (let f = 0; f < frames; f++) {
  const gt = startAt + f / FPS;
  let beat = beats[0];
  for (const b of beats) if (gt >= b.start && gt < b.start + b.dur) { beat = b; break; }
  const local = Math.min(beat.dur, Math.max(0, gt - beat.start));
  ctx.save();
  ctx.clearRect(0, 0, W, H);
  renderFrame(ctx, beat, local, f, gt);
  ctx.restore();
  await writeFrame(Buffer.from(canvas.data()));
  if (f % 90 === 0) {
    const el = (Date.now() - t0) / 1000;
    console.log(`frame ${f}/${frames}  ${(el / (f + 1) * 1000).toFixed(0)}ms/f  eta ${((frames - f) * el / (f + 1)).toFixed(0)}s`);
  }
}
ff.stdin.end();
await new Promise((res, rej) => ff.on('close', (c) => (c === 0 ? res() : rej(new Error('ffmpeg ' + c)))));
console.log('video done:', outPath, `${(Date.now() - t0) / 1000}s`);
