/* Headless smoke test: boots index.html in jsdom and checks what a browser
   would need, without one. Catches runtime errors, dead selectors and broken
   asset paths in the scene, the desktop folders and the works grid.

   npm i jsdom && node tools/smoke.mjs */

import { JSDOM } from 'jsdom';
import { readFileSync, existsSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const html = readFileSync(`${root}/index.html`, 'utf8');

const dom = new JSDOM(html, { url: 'http://localhost/', pretendToBeVisual: true, runScripts: 'outside-only' });
const { window } = dom;
const doc = window.document;

const problems = [];

window.matchMedia = (query) => ({
  matches: false,
  media: query,
  addEventListener() {},
  removeEventListener() {},
  addListener() {},
  removeListener() {},
});

// jsdom has no layout, so give every SVG shape a box: enough for the pointer maths
window.SVGElement.prototype.getBBox = function getBBox() {
  const w = Number(this.getAttribute('width')) || 11;
  const h = Number(this.getAttribute('height')) || 7;
  return { x: 76, y: 56, width: w, height: h };
};
window.Element.prototype.getBoundingClientRect = function getBoundingClientRect() {
  return { x: 0, y: 0, top: 0, left: 0, width: 1280, height: 800, right: 1280, bottom: 800 };
};

/* ---------- markup ---------- */

const need = [
  ['#scene', 'the room'],
  ['#cursor', 'the pointer'],
  ['#clock-h', 'the hour'],
  ['#clock-m', 'the minute'],
  ['#hint', 'the enter hint'],
  ['#hint-walk', 'the walk hint'],
  ['#hint-mail', 'the mailbox hint'],
  ['#w-hills', 'the hills layer'],
  ['#w-field', 'the ground layer'],
  ['#mailbox', 'the mailbox'],
  ['#mail', 'the letters panel'],
  ['#mail-close', 'the close button'],
  ['#works', 'the works section'],
  ['#about', 'the about section'],
  ['#contact', 'the contact section'],
];

for (const [selector, label] of need) {
  if (!doc.querySelector(selector)) problems.push(`missing ${label} (${selector})`);
}

const box = doc.getElementById('mailbox');
if (box && box.getAttribute('role') !== 'button') problems.push('the mailbox is not a button');
if (box && !box.getAttribute('aria-label')) problems.push('the mailbox has no label');

const letters = [...doc.querySelectorAll('.letter')];
if (letters.length < 3) problems.push(`expected three letters, found ${letters.length}`);
letters.forEach((a) => {
  const target = (a.getAttribute('href') || '').replace('#', '');
  if (!target) problems.push('a letter has no destination');
  else if (!doc.getElementById(target)) problems.push(`letter points at #${target}, which does not exist`);
});

/* the room has to be sized by the stylesheet, not by its own width/height attrs:
   this is the bug that leaves a 208x176 drawing in the corner of a dark page */
const scene = doc.querySelector('svg.scene');
if (!scene) problems.push('the room is missing class="scene", so nothing sizes it');

const css = readFileSync(`${root}/styles.css`, 'utf8');
for (const selector of ['.scene', '.hero', '.sticky', '.works', '.card', '.thumb', '.panel', '.hint']) {
  if (!css.includes(selector)) problems.push(`styles.css has no rule for ${selector}`);
}
const declared = new Set([...css.matchAll(/(--[a-z-]+)\s*:/g)].map((m) => m[1]));
for (const [, name] of css.matchAll(/var\((--[a-z-]+)/g)) {
  if (!declared.has(name)) problems.push(`styles.css uses ${name} but never defines it`);
}

const cards = doc.querySelectorAll('.card');
if (cards.length < 4) problems.push(`expected four works cards, found ${cards.length}`);

/* ---------- every local asset the page points at ---------- */

const refs = new Set();
const collect = (attr) => {
  doc.querySelectorAll(`[${attr}]`).forEach((el) => {
    const v = el.getAttribute(attr);
    if (v && !/^(https?:|mailto:|#|data:)/.test(v)) refs.add(v);
  });
};
collect('src');
collect('href');

for (const ref of refs) {
  // cache-busting query strings are not part of the file name
  const clean = ref.split('?')[0];
  if (!existsSync(resolve(root, clean))) problems.push(`missing asset: ${ref}`);
}
if (refs.size < 4) problems.push(`only ${refs.size} local assets referenced, expected the scene set`);

/* ---------- ids stay unique ---------- */

const seen = new Set();
doc.querySelectorAll('[id]').forEach((el) => {
  if (seen.has(el.id)) problems.push(`duplicate id: ${el.id}`);
  seen.add(el.id);
});

/* ---------- the script ---------- */

const errors = [];
window.addEventListener('error', (event) => errors.push(String(event.error || event.message)));
window.addEventListener('unhandledrejection', (event) => errors.push(String(event.reason)));

try {
  window.eval(readFileSync(`${root}/main.js`, 'utf8'));
} catch (error) {
  errors.push(String(error));
}

// a scroll and a resize should not throw after the first paint
try {
  window.dispatchEvent(new window.Event('scroll'));
  window.dispatchEvent(new window.Event('resize'));
  window.requestAnimationFrame(() => {});
} catch (error) {
  errors.push(String(error));
}

for (const error of errors) problems.push(`runtime: ${error}`);

/* ---------- report ---------- */

console.log(`assets checked: ${refs.size}`);
console.log(`letters: ${letters.length} · cards: ${cards.length}`);
console.log(`scripts: ${errors.length ? 'errors' : 'no runtime errors'}`);
console.log('');

if (problems.length) {
  for (const p of problems) console.log('FAIL', p);
  process.exit(1);
}

console.log('PASS');
process.exit(0);
