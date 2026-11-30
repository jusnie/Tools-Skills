// Narration timing: split takes on silences, measure them, build the timeline and the voice track.
import { execFileSync, spawnSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { wordTimes } from './lib/type.mjs';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const FF = process.env.FFMPEG || '/tmp/venv/lib/python3.11/site-packages/imageio_ffmpeg/binaries/ffmpeg-linux-x86_64-v9.0.2';
const VOICE = path.join(ROOT, 'audio', 'voice');
const WORK = path.join(ROOT, 'build', 'audio');

export function ffmpeg(args, opts = {}) {
  return execFileSync(FF, ['-hide_banner', '-loglevel', 'error', ...args], { encoding: 'utf8', maxBuffer: 1 << 26, ...opts });
}

function ffmpegErr(args) {
  const r = spawnSync(FF, ['-hide_banner', ...args], { encoding: 'utf8', maxBuffer: 1 << 26 });
  return `${r.stdout || ''}${r.stderr || ''}`;
}

export function wavDuration(file) {
  const buf = fs.readFileSync(file);
  // find 'data' chunk
  let off = 12;
  while (off + 8 <= buf.length) {
    const id = buf.toString('ascii', off, off + 4);
    const size = buf.readUInt32LE(off + 4);
    if (id === 'data') {
      const fmtOff = 12;
      const channels = buf.readUInt16LE(fmtOff + 10);
      const rate = buf.readUInt32LE(fmtOff + 12);
      const bits = buf.readUInt16LE(fmtOff + 22);
      return size / (channels * (bits / 8) * rate);
    }
    off += 8 + size + (size % 2);
  }
  return 0;
}

function toWav(src, dst, sr = 48000) {
  ffmpeg(['-y', '-i', src, '-ac', '1', '-ar', String(sr), dst]);
  return dst;
}

function detectSilences(wav, noise = -38, dur = 0.12) {
  const out = ffmpegErr(['-i', wav, '-af', `silencedetect=noise=${noise}dB:d=${dur}`, '-f', 'null', '-']);
  const starts = [...out.matchAll(/silence_start: ([\d.]+)/g)].map((m) => parseFloat(m[1]));
  const ends = [...out.matchAll(/silence_end: ([\d.]+)/g)].map((m) => parseFloat(m[1]));
  const gaps = [];
  for (let i = 0; i < starts.length; i++) if (ends[i] != null) gaps.push({ start: starts[i], end: ends[i], mid: (starts[i] + ends[i]) / 2, len: ends[i] - starts[i] });
  return gaps;
}

const BEATS = JSON.parse(fs.readFileSync(path.join(ROOT, 'data', 'beats.json'), 'utf8')).beats;

// nine takes, each covering two beats
const TAKES = [
  { id: 'c1', beats: [1, 2], text: "He wasn't a gunner. He was the cook. Part one. The Philippines." },
  { id: 'c2', beats: [3, 4], text: 'Bataan. January, nineteen forty-two. Jose Calugas joined the Philippine Scouts at twenty-three.' },
  { id: 'c3', beats: [5, 6], text: 'The Japanese pushed. Allies fell back. A battery was shelled. Every gunner, down.' },
  { id: 'c4', beats: [7, 8], text: 'Calugas was cooking dinner. Then the guns went silent.' },
  { id: 'c5', beats: [9, 10], text: 'He rallied sixteen volunteers. Half a mile. Through the barrage.' },
  { id: 'c6', beats: [11, 12], text: "Some turned back. He didn't. He fixed the gun. Fired back for hours." },
  { id: 'c7', beats: [13, 14], text: 'Then he went back to cooking. Captured, he buried his medal order.' },
  { id: 'c8', beats: [15, 16], text: 'He faked shivers, then escaped to fight on. Medal of Honor. April thirtieth, nineteen forty-five.' },
  { id: 'c9', beats: [17, 18], text: 'The only Filipino recipient of the war. For fifty years. Which country next? Comment below. Follow for Part two.' },
];

export { TAKES };

function splitTake(take) {
  const src = path.join(VOICE, `${take.id}.mp3`);
  if (!fs.existsSync(src)) throw new Error(`missing take ${src}`);
  const wav = toWav(src, path.join(WORK, `${take.id}.wav`));
  const total = wavDuration(wav);
  // expected boundary: share of the characters spoken by the first beat
  const [b1, b2] = take.beats.map((n) => BEATS[n - 1]);
  const share = b1.speech.length / (b1.speech.length + b2.speech.length);
  const expected = total * share;
  // word/phrase gaps: snap the split into a real pause so the cut sounds natural
  const gaps = detectSilences(wav, -25, 0.03).filter((g) => g.mid > total * 0.15 && g.mid < total * 0.92);
  let boundary = expected;
  if (gaps.length) {
    const scored = gaps
      .map((g) => ({ ...g, score: Math.abs(g.mid - expected) - Math.min(0.35, g.len) * 1.2 }))
      .sort((a, b) => a.score - b.score);
    if (Math.abs(scored[0].mid - expected) < 0.75) boundary = scored[0].mid;
  }
  const out = [];
  for (const [i, beat] of take.beats.entries()) {
    const from = i === 0 ? 0 : boundary + 0.04;
    const to = i === 0 ? boundary - 0.04 : total;
    const dst = path.join(WORK, `beat-${String(beat).padStart(2, '0')}.wav`);
    ffmpeg([
      '-y', '-i', wav,
      '-af', `atrim=start=${from.toFixed(3)}:end=${to.toFixed(3)},asetpts=PTS-STARTPTS,afade=t=in:st=0:d=0.012,areverse,afade=t=in:st=0:d=0.03,areverse`,
      dst,
    ]);
    out.push({ beat, file: dst, dur: wavDuration(dst) });
  }
  return { take: take.id, total, boundary, expected, gaps: gaps.slice(0, 3), segments: out };
}

function buildTimeline(splitResults) {
  const segments = splitResults.flatMap((r) => r.segments);
  const byBeat = new Map(segments.map((s) => [s.beat, s]));
  const pad = { 1: 0.5, 2: 0.4, 3: 0.45, 4: 0.45, 5: 0.4, 6: 0.4, 7: 0.4, 8: 0.55, 9: 0.45, 10: 0.45, 11: 0.4, 12: 0.4, 13: 0.4, 14: 0.45, 15: 0.45, 16: 0.55, 17: 0.6, 18: 0.7 };
  let t = 0.12;
  const beats = BEATS.map((b) => {
    const seg = byBeat.get(b.n);
    const dur = Math.max(1.9, seg.dur + (pad[b.n] ?? 0.45));
    const o = {
      ...b,
      start: +t.toFixed(3),
      dur: +dur.toFixed(3),
      voiceDur: +seg.dur.toFixed(3),
      voiceFile: path.relative(ROOT, seg.file),
      // captions run across the spoken portion, with a short tail
      wordTimes: null,
    };
    t += dur;
    return o;
  });
  // word timings, relative to each beat
  for (const b of beats) b.wordTimes = wordTimes(b.caption, b.voiceDur, 0.02, 0.05);
  return { total: +t.toFixed(3), beats };
}

function buildTrack(timeline) {
  const inputs = [];
  const filters = [];
  const labels = [];
  timeline.beats.forEach((b, i) => {
    inputs.push('-i', path.join(ROOT, b.voiceFile));
    const ms = Math.round(b.start * 1000);
    filters.push(`[${i}:a]aresample=48000,adelay=${ms}|${ms}[a${i}]`);
    labels.push(`[a${i}]`);
  });
  const filter = `${filters.join(';')};${labels.join('')}amix=inputs=${labels.length}:normalize=0:dropout_transition=0[mix];[mix]loudnorm=I=-14:TP=-1.5:LRA=9,alimiter=limit=0.95[out]`;
  const out = path.join(ROOT, 'build', 'voice_track.wav');
  ffmpeg(['-y', ...inputs, '-filter_complex', filter, '-map', '[out]', '-ac', '2', '-ar', '48000', out]);
  return out;
}

if (process.argv[1] && process.argv[1].endsWith('audio.mjs')) {
  fs.mkdirSync(WORK, { recursive: true });
  const cmd = process.argv[2] || 'split';
  if (cmd === 'split') {
    const results = TAKES.map((tk) => {
      try {
        const r = splitTake(tk);
        console.log(`${tk.id}: total ${r.total.toFixed(2)}s  boundary ${r.boundary.toFixed(2)}s (expected ${r.expected.toFixed(2)})  gaps ${r.gaps.map((g) => g.mid.toFixed(2)).join(',')}`);
        r.segments.forEach((s) => console.log(`   beat ${s.beat}: ${s.dur.toFixed(2)}s`));
        return r;
      } catch (e) {
        console.error(tk.id, e.message);
        return { take: tk.id, segments: [] };
      }
    });
    fs.writeFileSync(path.join(WORK, 'splits.json'), JSON.stringify(results, null, 2));
    const timeline = buildTimeline(results.filter((r) => r.segments.length));
    fs.writeFileSync(path.join(ROOT, 'data', 'timeline.json'), JSON.stringify(timeline, null, 2));
    console.log(`\ntimeline: ${timeline.total.toFixed(2)}s, ${timeline.beats.length} beats`);
    timeline.beats.forEach((b) => console.log(`  #${String(b.n).padStart(2)} ${b.start.toFixed(2)}s +${b.dur.toFixed(2)} ${b.label}`));
  }
  if (cmd === 'track') {
    const timeline = JSON.parse(fs.readFileSync(path.join(ROOT, 'data', 'timeline.json'), 'utf8'));
    const out = buildTrack(timeline);
    console.log('voice track:', out, wavDuration(out).toFixed(2) + 's');
  }
}
