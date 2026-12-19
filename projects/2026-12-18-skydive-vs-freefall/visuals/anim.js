'use strict';
// anim.js - timing (single source of truth = audio/voice/timeline.json), camera helpers, emotion/speech state, captions, banners.
const fs = require('fs'), path = require('path');
const L = require('./lib'), B = require('./bean');
const { W, H, FPS, C, E, clamp, lerp, remap, rng, hstr, noise1, tag, tape, txt, measure, paper, roughRect } = L;

const ROOT = path.join(__dirname, '..');
const tlFile = fs.existsSync(path.join(ROOT, 'audio/voice/timeline.refined.json')) ? 'timeline.refined.json' : 'timeline.json';
const TL = JSON.parse(fs.readFileSync(path.join(ROOT, 'audio/voice', tlFile), 'utf8'));
const LINES = Object.fromEntries(TL.lines.map(l => [l.id, l]));
const norm = s => s.toLowerCase().replace(/[^a-z0-9'\-]/g, '');
// A('l07','ten') -> seconds at which that word starts. 'a@2' = second occurrence. fr = frame offset (negative = earlier).
function A(id, word, fr = 0) {
  const ws = TL.words.filter(w => w.line === id); if (!ws.length) throw new Error('no words for line ' + id);
  let i;
  if (typeof word === 'number') i = word; else { let [w, n] = String(word).split('@'); n = n ? +n : 1; let c = 0; i = ws.findIndex(x => norm(x.w) === norm(w) && ++c === n); }
  if (i < 0 || !ws[i]) throw new Error(`word "${word}" not found in ${id}: ${ws.map(w => w.w).join(' ')}`);
  return ws[i].start + fr / FPS;
}
const AE = (id, word, fr = 0) => { const ws = TL.words.filter(w => w.line === id); const i = typeof word === 'number' ? word : ws.findIndex(x => norm(x.w) === norm(word)); if (i < 0) throw new Error('word? ' + word); return ws[i].end + fr / FPS; };
const HIT = (id, word) => A(id, word, -2);              // visual hits land 2 frames BEFORE the spoken word
const LS = id => LINES[id].start, LE = id => LINES[id].end;

// ---- emotion timeline: each voice line carries an emotion; blend 0.2 s, anticipate 0.12 s before the line
const EMOSEG = TL.lines.map((l, i) => ({ t: Math.max(0, l.start - .12), emo: l.emo }));
function emoAt(t, override) {
  if (override) return B.EMO[override];
  let k = 0; for (let i = 0; i < EMOSEG.length; i++) if (t >= EMOSEG[i].t) k = i;
  const cur = EMOSEG[k], prev = EMOSEG[Math.max(0, k - 1)], u = E.io2(clamp((t - cur.t) / .2));
  return B.emoBlend(B.EMO[prev.emo], B.EMO[cur.emo], u);
}
const SPEECH_OFF = 0.0;
// drawBean wrapper: emotion + mouth + blink come from the timeline automatically
function bean(R, o) {
  const e = o.e || (o.emoMix ? B.emoBlend(B.EMO[o.emoMix[0]], B.EMO[o.emoMix[1]], o.emoMix[2]) : emoAt(R.t, o.emo));
  const mouth = o.mute ? { open: 0, shape: 'A' } : B.speechAt(R.t + SPEECH_OFF, TL.words);
  if (o.mouthForce) { mouth.open = o.mouthForce.open; mouth.shape = o.mouthForce.shape || mouth.shape; }
  return B.drawBean(R, Object.assign({ t: R.t, look: { x: 0, y: .1 } }, o, { e, mouth }));
}

// ---- camera helpers
function handheld(t, amp = 1, seed = 1) { return { x: noise1(t * 1.3, seed) * 3 * amp + noise1(t * 3.1, seed + 3) * 1.2 * amp, y: noise1(t * 1.1, seed + 9) * 3 * amp + noise1(t * 2.7, seed + 5) * 1.2 * amp, rot: noise1(t * .8, seed + 13) * .0026 * amp }; }
function kick(t, t0, amp, decay = 6, freq = 28) { const d = t - t0; return d < 0 ? 0 : amp * Math.exp(-decay * d) * Math.cos(d * freq); }
const camKF = (keys, ease = E.io3) => { const f = L.kf(keys, ease); return t => f(t); };

// ---- captions (one torn tag per word, pages of 1-3 words, popping on the word's onset)
function buildPages() {
  const pages = []; let cur = [];
  const flush = () => { if (cur.length) pages.push(cur); cur = []; };
  for (const l of TL.lines) {
    const ws = TL.words.filter(w => w.line === l.id);
    for (const w of ws) {
      cur.push(w);
      const hard = /[.!?:]$/.test(w.w), soft = /,$/.test(w.w);
      if (hard || (soft && cur.length >= 2) || cur.length >= 3) flush();
    }
    flush();
  }
  return pages.map((p, i) => ({ words: p, start: p[0].start, end: p[p.length - 1].end, idx: i }));
}
const PAGES = buildPages();
for (let i = 0; i < PAGES.length; i++) { const p = PAGES[i], nx = PAGES[i + 1]; p.show = p.start - .02; p.hide = Math.min(nx ? nx.start - .02 : 1e9, p.end + .30); }
const _lay = new Map();
function layoutPage(R, page) {
  if (_lay.has(page.idx)) return _lay.get(page.idx);
  let size = 92, gap = 18, texts = page.words.map(w => w.w.replace(/[“”]/g, '').toUpperCase());
  const widths = s => texts.map(t => measure(R, t, s) + s * .84);
  while (size > 56 && widths(size).reduce((a, b) => a + b, 0) + gap * (texts.length - 1) > 740) size -= 4;
  let rows = [texts.map((t, i) => i)], ws = widths(size);
  if (ws.reduce((a, b) => a + b, 0) + gap * (texts.length - 1) > 740) { const m = Math.ceil(texts.length / 2); rows = [[...Array(m).keys()], [...Array(texts.length - m).keys()].map(i => i + m)]; }
  const pos = []; const rowH = size * 1.42;
  rows.forEach((r, ri) => { const tw = r.reduce((a, i) => a + ws[i], 0) + gap * (r.length - 1); let x = 504 - tw / 2; r.forEach(i => { pos[i] = { x: x + ws[i] / 2, y: (ri - (rows.length - 1) / 2) * rowH }; x += ws[i] + gap; }); });
  const out = { size, pos, texts }; _lay.set(page.idx, out); return out;
}
function drawCaptions(R, y0 = 1090) {
  const t = R.t; const page = PAGES.find(p => t >= p.show && t < p.hide); if (!page) return;
  const lay = layoutPage(R, page), stressed = new Set(); for (const l of TL.lines) for (const s of l.stress) stressed.add(l.id + ':' + norm(s));
  page.words.forEach((w, i) => {
    if (t < w.start - .02) return;
    const age = t - (w.start - .02), act = t >= w.start - .02 && t < w.end + .02, pop = E.back(clamp(age / .13)) , sc = lerp(.55, 1, pop) * (act ? 1.04 : 1);
    const rot = ((hstr(w.w + page.idx) % 9) - 4) * .0125, key = stressed.has(w.line + ':' + norm(w.w));
    const p = lay.pos[i];
    const info = tag(R, lay.texts[i], p.x, y0 + p.y - 8 * (1 - Math.min(1, age / .1)), { size: lay.size, rot, sc, bg: act ? C.yellow : C.white, fg: key && !act ? C.coralD : C.ink, boil: true, seed: hstr(w.w) & 255 });
    R.boxes.push({ kind: 'caption', x: p.x - info.w / 2 * sc, y: y0 + p.y - info.h / 2 * sc, w: info.w * sc, h: info.h * sc });
  });
}

// ---- banners: taped kraft tags with a hard fact (3-7 words, ALL CAPS)
function drawBanner(R, bn, y = 352) {
  const t = R.t; if (t < bn.t0 || t > bn.t1 + .14) return;
  const inn = E.back(clamp((t - bn.t0) / .22), 2.2), out = clamp((t - bn.t1) / .14), sc = lerp(.4, 1, inn) * (1 - out * .3), alpha = 1 - out;
  let size = 56, s = bn.text.toUpperCase(); while (size > 36 && measure(R, s, size) + size * .9 > 790) size -= 3;
  const ctx = R.ctx; ctx.save(); ctx.globalAlpha = alpha; const yy = y - (1 - inn) * 70;
  const info = tag(R, s, 540, yy, { size, rot: (bn.rot === undefined ? -.018 : bn.rot), sc, bg: bn.bg || C.yellow, fg: bn.fg || C.ink, boil: true, seed: 77 });
  tape(R, 540 - info.w * .36 * sc, yy - info.h * .5 * sc, -.5, 96, 34); tape(R, 540 + info.w * .36 * sc, yy - info.h * .5 * sc, .45, 96, 34);
  if (bn.src) { txt(R, bn.src.toUpperCase(), 540, yy + info.h * .5 * sc + 30, { size: 26, font: 'Rubik', fill: 'rgba(35,27,46,.78)' }); }
  ctx.restore();
  R.boxes.push({ kind: 'banner', x: 540 - info.w / 2 * sc, y: yy - info.h / 2 * sc, w: info.w * sc, h: info.h * sc });
}

// ---- backgrounds
function paperBG(R, color, o = {}) {
  const ctx = R.ctx; ctx.fillStyle = color; ctx.fillRect(0, 0, W, H);
  ctx.save(); ctx.globalAlpha = o.grain || .22; ctx.globalCompositeOperation = 'overlay'; ctx.fillStyle = R.pattern(); ctx.fillRect(0, 0, W, H); ctx.restore();
  const g = ctx.createRadialGradient(W * .25, H * .12, 40, W * .5, H * .5, H * .85); g.addColorStop(0, 'rgba(255,255,255,.20)'); g.addColorStop(1, 'rgba(0,0,0,.16)'); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
}
// big torn strips in the world to give depth and parallax: list of {y, col, amp, seed, depth}
function hills(R, list, x0 = -900, x1 = 2000) {
  for (const h of list) R.layer(h.depth === undefined ? .6 : h.depth, () => { const pts = [[x0, h.y + 2000]]; const r = rng(h.seed || 1); for (let x = x0; x <= x1; x += 60) pts.push([x, h.y + Math.sin(x * (h.fq || .004) + (h.ph || 0)) * (h.amp || 30) + (r() - .5) * 8]); pts.push([x1, h.y + 2000]); paper(R, L.roughPoly(pts, 2.4, h.seed || 1, 'hill' + h.y + h.seed + h.amp), h.col, { shadow: h.shadow === undefined ? 1.2 : h.shadow, grainA: .2 }); });
}
function vignette(R) { const ctx = R.ctx, g = ctx.createRadialGradient(W / 2, H / 2, H * .35, W / 2, H / 2, H * .75); g.addColorStop(0, 'rgba(20,10,30,0)'); g.addColorStop(1, 'rgba(20,10,30,.26)'); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H); }

module.exports = { TL, LINES, A, AE, HIT, LS, LE, emoAt, bean, handheld, kick, camKF, PAGES, drawCaptions, drawBanner, paperBG, hills, vignette, SPEECH_OFF };
