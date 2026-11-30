// Typography system: word-by-word captions, location plates, big numbers, stamps, end card.
import { W, H, clamp, lerp, rgba, roundRect, poly, popScale, easeOut, overshoot } from './core.mjs';
import { flatFlag } from './figures.mjs';

export const GOLD = '#f2b01e';
export const WHITE = '#fdfaf0';
export const INK = '#0a0d12';

export const F = {
  display: 'Anton',
  cond: 'Bebas',
  oswald: 'Oswald',
  oswaldBold: 'OswaldBold',
  inter: 'InterSemi',
  interBold: 'InterExtra',
};

function strokeText(ctx, text, x, y, fill, lw = 14, stroke = 'rgba(0,0,0,0.92)') {
  ctx.lineJoin = 'round';
  ctx.miterLimit = 2;
  ctx.lineWidth = lw;
  ctx.strokeStyle = stroke;
  ctx.strokeText(text, x, y);
  ctx.fillStyle = fill;
  ctx.fillText(text, x, y);
}

// ---------------------------------------------------------------- captions ---
/**
 * Word-by-word caption. `times` = array of seconds (local beat time) per word.
 */
export function caption(ctx, { text, highlight = [], times, t, y = 1320, size = 88, maxWidth = 900, uppercase = true, align = 'center', start = 0 }) {
  const words = text.split(/\s+/).filter(Boolean);
  const hi = new Set(highlight.map((h) => h.toLowerCase().replace(/[^a-z0-9']/g, '')));
  ctx.save();
  ctx.font = `${size}px ${F.display}`;
  ctx.textBaseline = 'alphabetic';

  const space = ctx.measureText(' ').width * 1.02;
  const lines = [];
  let cur = [];
  let curW = 0;
  words.forEach((w, i) => {
    const ww = ctx.measureText(uppercase ? w.toUpperCase() : w).width;
    if (curW + ww > maxWidth && cur.length) {
      lines.push({ words: cur, width: curW });
      cur = [];
      curW = 0;
    }
    cur.push({ w, i, ww });
    curW += ww + space;
  });
  if (cur.length) lines.push({ words: cur, width: curW });

  const lineH = size * 1.0;
  const totalH = lines.length * lineH;
  let yy = y - totalH / 2 + size * 0.86;

  lines.forEach((line) => {
    let x = align === 'center' ? W / 2 - (line.width - space) / 2 : 64;
    for (const tok of line.words) {
      const wt = times?.[tok.i] ?? 0;
      const appear = clamp((t - wt) / 0.14);
      if (appear > 0) {
        const key = tok.w.toLowerCase().replace(/[^a-z0-9']/g, '');
        const isHi = hi.has(key);
        const sc = 1 + (1 - popScale(appear)) * 0.55;
        const a = clamp(appear * 2.2);
        ctx.save();
        ctx.globalAlpha = a;
        ctx.translate(x + tok.ww / 2, yy - size * 0.32);
        ctx.scale(sc, sc);
        ctx.translate(-(x + tok.ww / 2), -(yy - size * 0.32));
        const label = uppercase ? tok.w.toUpperCase() : tok.w;
        strokeText(ctx, label, x, yy, isHi ? GOLD : WHITE, size * 0.17);
        ctx.restore();
      }
      x += tok.ww + space;
    }
    yy += lineH;
  });
  ctx.restore();
}

// ------------------------------------------------------------------- plate ---
export function plate(ctx, { l1, l2, t, x = 62, y = 168 }) {
  if (!l1) return;
  const inA = clamp((t - 0.24) / 0.14);
  if (inA <= 0) return;

  ctx.save();
  ctx.font = `600 34px ${F.oswaldBold}`;
  const w1 = ctx.measureText(l1).width;
  ctx.font = `500 26px ${F.oswald}`;
  const w2 = l2 ? ctx.measureText(l2).width : 0;
  const pw = Math.max(w1, w2) + 54;
  const ph = l2 ? 106 : 70;

  ctx.globalAlpha = inA;
  ctx.translate(0, (1 - easeOut(inA)) * -16);
  // panel
  ctx.fillStyle = 'rgba(9,13,20,0.82)';
  roundRect(ctx, x, y, pw, ph, 4);
  ctx.fill();
  ctx.strokeStyle = 'rgba(255,255,255,0.12)';
  ctx.lineWidth = 2;
  ctx.stroke();
  // gold bar
  ctx.fillStyle = GOLD;
  ctx.fillRect(x, y, 7, ph);

  const chars = (s, frac) => s.slice(0, Math.floor(s.length * clamp(frac)));
  const t1 = clamp((t - 0.26) / 0.6);
  const t2 = clamp((t - 0.62) / 0.5);
  ctx.textBaseline = 'middle';
  ctx.font = `600 34px ${F.oswaldBold}`;
  ctx.fillStyle = '#ffffff';
  ctx.fillText(chars(l1, t1).toUpperCase(), x + 26, y + 36);
  if (l2 && t2 > 0) {
    ctx.font = `500 26px ${F.oswald}`;
    ctx.fillStyle = GOLD;
    ctx.fillText(chars(l2, t2).toUpperCase(), x + 26, y + 76);
  }
  ctx.restore();
}

// -------------------------------------------------------------- big number ---
export function bigNumber(ctx, { text, sub, t, y = 620, size = 250, start = 0 }) {
  const p = clamp((t - start) / 0.30);
  if (p <= 0) return;
  const sc = popScale(p);
  ctx.save();
  ctx.translate(W / 2, y);
  ctx.scale(sc, sc);
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.font = `${size}px ${F.display}`;
  // subtle drop shadow
  ctx.save();
  ctx.globalAlpha = 0.35 * clamp(p * 2);
  ctx.fillStyle = '#000';
  ctx.fillText(text, 8, 12);
  ctx.restore();
  strokeText(ctx, text, 0, 0, GOLD, size * 0.075);

  if (sub) {
    const sp = clamp((t - start - 0.22) / 0.3);
    if (sp > 0) {
      ctx.globalAlpha = sp;
      ctx.font = `600 44px ${F.oswaldBold}`;
      const sy = size * 0.52 + 26;
      strokeText(ctx, sub.toUpperCase(), 0, sy, WHITE, 9);
    }
  }
  ctx.restore();
}

// ------------------------------------------------------------------- stamp ---
export function stamp(ctx, { text, t, x = W / 2, y = 1180, rot = -0.14, size = 74, start = 0 }) {
  const p = clamp((t - start) / 0.22);
  if (p <= 0) return;
  const sc = lerp(2.5, 1, easeOut(p)) * (1 + 0.03 * Math.sin(clamp(t - start) * 30) * (1 - p) * 4);
  ctx.save();
  ctx.translate(x, y);
  ctx.scale(sc, sc);
  ctx.rotate(rot);
  ctx.globalAlpha = clamp(p * 3);
  ctx.font = `${size}px ${F.display}`;
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  const tw = ctx.measureText(text).width;
  const pw = tw + size * 0.9;
  const ph = size * 1.55;
  ctx.fillStyle = 'rgba(247,243,232,0.9)';
  roundRect(ctx, -pw / 2, -ph / 2, pw, ph, 8);
  ctx.fill();
  ctx.strokeStyle = '#c0231f';
  ctx.lineWidth = 8;
  ctx.stroke();
  ctx.strokeStyle = 'rgba(192,35,31,0.5)';
  ctx.lineWidth = 3;
  roundRect(ctx, -pw / 2 + 14, -ph / 2 + 14, pw - 28, ph - 28, 4);
  ctx.stroke();
  ctx.fillStyle = '#c0231f';
  ctx.fillText(text.toUpperCase(), 0, 2);
  ctx.restore();
}

// --------------------------------------------------------------- templates ---
export function seriesTitle(ctx, { t = 0, small = "EVERY COUNTRY'S", big = 'CRAZIEST', big2 = 'SOLDIER', y = 250, alpha = 1 }) {
  ctx.save();
  ctx.globalAlpha = alpha;
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.font = `600 46px ${F.oswaldBold}`;
  strokeText(ctx, small.toUpperCase(), W / 2, y, WHITE, 9);
  ctx.font = `112px ${F.display}`;
  strokeText(ctx, big.toUpperCase(), W / 2, y + 92, GOLD, 17);
  strokeText(ctx, big2.toUpperCase(), W / 2, y + 198, GOLD, 17);
  ctx.restore();
}

export function partLabel(ctx, { t = 0, x = 860, y = 172 }) {
  ctx.save();
  ctx.globalAlpha = clamp(t / 0.3);
  ctx.font = `600 44px ${F.oswaldBold}`;
  ctx.textAlign = 'center';
  ctx.fillStyle = GOLD;
  ctx.fillText('PART 1', x, y);
  ctx.fillRect(x - 62, y + 16, 124, 5);
  ctx.restore();
}

export function endCard(ctx, { t = 0, headline = ['WHICH', 'COUNTRY', 'NEXT?'], sub = 'COMMENT BELOW', cta = 'FOLLOW FOR PART 2', flags = ['ph', 'jp', 'de', 'it'] }) {
  ctx.save();
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';

  // top wordmark
  ctx.globalAlpha = clamp(t / 0.5);
  ctx.font = `600 26px ${F.oswaldBold}`;
  ctx.fillStyle = 'rgba(253,250,240,0.55)';
  ctx.fillText("EVERY COUNTRY'S CRAZIEST SOLDIER", W / 2, 268);

  // headline
  const y0 = 560;
  headline.forEach((line, i) => {
    const p = clamp((t - 0.15 - i * 0.18) / 0.35);
    if (p <= 0) return;
    const sc = popScale(p);
    ctx.save();
    ctx.globalAlpha = clamp(p * 2);
    ctx.translate(W / 2, y0 + i * 150);
    ctx.scale(sc, sc);
    ctx.font = `150px ${F.display}`;
    strokeText(ctx, line, 0, 0, i === headline.length - 1 ? GOLD : WHITE, 20);
    ctx.restore();
  });

  // sub lines
  const p2 = clamp((t - 1.1) / 0.4);
  if (p2 > 0) {
    ctx.globalAlpha = p2;
    ctx.font = `600 56px ${F.oswaldBold}`;
    strokeText(ctx, sub, W / 2, 1060, WHITE, 11);
    ctx.fillStyle = GOLD;
    ctx.font = `600 52px ${F.oswaldBold}`;
    ctx.fillText(cta, W / 2, 1160);
  }

  // flags row
  const p3 = clamp((t - 1.5) / 0.5);
  if (p3 > 0) {
    ctx.globalAlpha = p3;
    const fw = 96, fh = 62, gap = 35;
    const totalW = flags.length * fw + (flags.length - 1) * gap;
    let fx = W / 2 - totalW / 2;
    flags.forEach((k) => {
      ctx.save();
      ctx.shadowColor = 'rgba(0,0,0,0.6)';
      ctx.shadowBlur = 18;
      flatFlag(ctx, k, fx, 1352, fw, fh);
      ctx.restore();
      ctx.strokeStyle = 'rgba(255,255,255,0.35)';
      ctx.lineWidth = 2;
      ctx.strokeRect(fx, 1352, fw, fh);
      fx += fw + gap;
    });
    ctx.globalAlpha = p3 * 0.75;
    ctx.font = `500 26px ${F.oswald}`;
    ctx.fillStyle = WHITE;
    ctx.fillText('JOSE CALUGAS  1907–1998', W / 2, 1470);
    ctx.fillText('MEDAL OF HONOR · PHILIPPINE SCOUTS', W / 2, 1508);
  }
  ctx.restore();
}

export function flash(ctx, a) {
  if (a <= 0) return;
  ctx.save();
  ctx.globalAlpha = clamp(a);
  ctx.fillStyle = '#fffaf0';
  ctx.fillRect(0, 0, W, H);
  ctx.restore();
}

export function letterboxHint(ctx, a = 0.9) {
  ctx.save();
  ctx.globalAlpha = a;
  ctx.fillStyle = '#000';
  ctx.fillRect(0, 0, W, 8);
  ctx.restore();
}

// Words -> per-word start times proportionally across a segment duration.
export function wordTimes(text, dur, start = 0, padEnd = 0.12) {
  const words = text.split(/\s+/).filter(Boolean);
  const weights = words.map((w) => Math.max(2.2, w.replace(/[^a-zA-Z0-9']/g, '').length) + (/[.,!?]$/.test(w) ? 2.6 : 0));
  const total = weights.reduce((a, b) => a + b, 0);
  const usable = Math.max(0.3, dur - padEnd);
  let acc = 0;
  return weights.map((w) => {
    const at = start + (acc / total) * usable;
    acc += w;
    return at;
  });
}
