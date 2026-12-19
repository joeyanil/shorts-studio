'use strict';
// lib.js - paper-cut drawing toolkit. Everything is deterministic: same time in, same picture out.
const path = require('path');
const { createCanvas, GlobalFonts, Path2D } = require('@napi-rs/canvas');
const FD = path.join(__dirname, 'node_modules/@fontsource');
GlobalFonts.registerFromPath(`${FD}/alfa-slab-one/files/alfa-slab-one-latin-400-normal.woff`, 'Slab');
GlobalFonts.registerFromPath(`${FD}/bricolage-grotesque/files/bricolage-grotesque-latin-800-normal.woff`, 'Brico');
GlobalFonts.registerFromPath(`${FD}/caveat-brush/files/caveat-brush-latin-400-normal.woff`, 'Marker');
GlobalFonts.registerFromPath(`${FD}/rubik/files/rubik-latin-700-normal.woff`, 'Rubik');

const W = 1080, H = 1920, FPS = 30;
const C = { cream: '#F4EBD6', cream2: '#EADFC4', ink: '#231B2E', mint: '#7ED9B8', mintD: '#4DB892', mintL: '#A9EBD2',
  blue: '#3C5BFF', blueD: '#2740C9', blueL: '#8FA2FF', navy: '#161A3F', navy2: '#232866', coral: '#FF5B3D', coralD: '#D83F22',
  yellow: '#FFC93C', yellowD: '#E3A91B', kraft: '#C9A36B', kraftD: '#A9834C', white: '#FFFDF6', red: '#E5392B',
  plum: '#4A2340', green: '#5BBE5A', pink: '#FF9EB5', grey: '#8B8FA3', greyL: '#D6D2C4', wood: '#B98B58', woodD: '#9C7040' };

// ---------- math ----------
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const lerp = (a, b, t) => a + (b - a) * t;
const remap = (t, a, b) => clamp((t - a) / (b - a));
const E = {
  lin: t => t, in2: t => t * t, out2: t => 1 - (1 - t) * (1 - t), io2: t => (t < .5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2),
  in3: t => t * t * t, out3: t => 1 - Math.pow(1 - t, 3), io3: t => (t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2),
  out5: t => 1 - Math.pow(1 - t, 5),
  back: (t, s = 1.70158) => 1 + (s + 1) * Math.pow(t - 1, 3) + s * Math.pow(t - 1, 2),         // ease-out-back (overshoot)
  elastic: t => (t === 0 || t === 1) ? t : Math.pow(2, -9 * t) * Math.sin((t * 10 - .75) * (2 * Math.PI / 3)) + 1,
  bounce: t => { const n = 7.5625, d = 2.75; if (t < 1 / d) return n * t * t; if (t < 2 / d) return n * (t -= 1.5 / d) * t + .75; if (t < 2.5 / d) return n * (t -= 2.25 / d) * t + .9375; return n * (t -= 2.625 / d) * t + .984375; },
};
// critically-underdamped spring step response, 0 -> 1 (for pops and settles)
const spring = (t, f = 3.2, z = 0.35) => t <= 0 ? 0 : 1 - Math.exp(-z * f * 6 * t) * Math.cos(f * 6.283 * t * Math.sqrt(1 - z * z));
function rng(seed) { let a = seed >>> 0; return () => { a = (a + 0x6D2B79F5) >>> 0; let t = a; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
function hstr(s) { let h = 2166136261; for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); } return h >>> 0; }
// smooth 1-D value noise (deterministic)
function noise1(x, seed = 1) { const i = Math.floor(x), f = x - i; const r = n => { let t = (n * 374761393 + seed * 668265263) >>> 0; t = Math.imul(t ^ (t >>> 13), 1274126177); return ((t ^ (t >>> 16)) >>> 0) / 4294967296; }; const u = f * f * (3 - 2 * f); return lerp(r(i), r(i + 1), u) * 2 - 1; }
// keyframes: kf([[t, v],...], easeFn) -> function(t); v can be a number or an object of numbers
function kf(keys, ease = E.io3) {
  return t => {
    if (t <= keys[0][0]) return keys[0][1];
    for (let i = 0; i < keys.length - 1; i++) {
      const [t0, a] = keys[i], [t1, b] = keys[i + 1];
      if (t <= t1) { const u = ease((t - t0) / (t1 - t0)); if (typeof a === 'number') return lerp(a, b, u); const o = {}; for (const k in a) o[k] = lerp(a[k], b[k], u); return o; }
    }
    return keys[keys.length - 1][1];
  };
}
function mix(c1, c2, t) { const p = c => [1, 3, 5].map(i => parseInt(c.slice(i, i + 2), 16)); const a = p(c1), b = p(c2); return '#' + a.map((v, i) => Math.round(lerp(v, b[i], t)).toString(16).padStart(2, '0')).join(''); }
const lighten = (c, t) => mix(c, '#FFFFFF', t), darken = (c, t) => mix(c, '#1a1020', t);

// ---------- paper texture ----------
let _tex = null;
function paperTexture() {
  if (_tex) return _tex;
  const S = 384, c = createCanvas(S, S), x = c.getContext('2d'), r = rng(7);
  x.fillStyle = 'rgba(128,128,128,1)'; x.fillRect(0, 0, S, S);
  const id = x.getImageData(0, 0, S, S), d = id.data;
  for (let i = 0; i < d.length; i += 4) { const v = 128 + (r() - .5) * 46; d[i] = d[i + 1] = d[i + 2] = v; d[i + 3] = 255; }
  x.putImageData(id, 0, 0);
  x.globalAlpha = .16; x.lineWidth = 1;
  for (let i = 0; i < 260; i++) { const px = r() * S, py = r() * S, a = r() * 6.283, l = 8 + r() * 26; x.strokeStyle = r() < .5 ? '#fff' : '#000'; x.beginPath(); x.moveTo(px, py); x.lineTo(px + Math.cos(a) * l, py + Math.sin(a) * l); x.stroke(); }
  return (_tex = c);
}

// ---------- rough (hand-cut) shapes, cached ----------
const _cache = new Map();
function cached(key, fn) { let v = _cache.get(key); if (!v) { v = fn(); _cache.set(key, v); } return v; }
function sampleEdges(pts, step) { const out = []; for (let i = 0; i < pts.length; i++) { const a = pts[i], b = pts[(i + 1) % pts.length], n = Math.max(1, Math.round(Math.hypot(b[0] - a[0], b[1] - a[1]) / step)); for (let k = 0; k < n; k++) out.push([lerp(a[0], b[0], k / n), lerp(a[1], b[1], k / n)]); } return out; }
function jitter(pts, amp, seed) {
  const r = rng(seed), p1 = r() * 9, p2 = r() * 9, n = pts.length;
  return pts.map((p, i) => { const prev = pts[(i + n - 1) % n], next = pts[(i + 1) % n]; let nx = next[1] - prev[1], ny = -(next[0] - prev[0]); const l = Math.hypot(nx, ny) || 1; nx /= l; ny /= l; const o = (Math.sin(i * .55 + p1) * .6 + Math.sin(i * 1.7 + p2) * .25 + (r() - .5) * .5) * amp; return [p[0] + nx * o, p[1] + ny * o]; });
}
function toPath(pts) { const p = new Path2D(); pts.forEach((q, i) => i ? p.lineTo(q[0], q[1]) : p.moveTo(q[0], q[1])); p.closePath(); return p; }
function rrPts(w, h, r) { const pts = [], hw = w / 2, hh = h / 2; r = Math.min(r, hw, hh); const arc = (cx, cy, a0) => { for (let k = 0; k <= 5; k++) { const a = a0 + k * Math.PI / 10; pts.push([cx + Math.cos(a) * r, cy + Math.sin(a) * r]); } }; arc(hw - r, hh - r, 0); arc(-hw + r, hh - r, Math.PI / 2); arc(-hw + r, -hh + r, Math.PI); arc(hw - r, -hh + r, Math.PI * 1.5); return pts; }
// Path2D of a rounded rectangle centred on (0,0) with a slightly wobbly hand-cut edge
function roughRect(w, h, r = 10, amp = 2, seed = 1) { return cached(`rr${w | 0}x${h | 0}r${r}a${amp}s${seed}`, () => toPath(jitter(sampleEdges(rrPts(w, h, r), 14), amp, seed))); }
function roughPoly(pts, amp = 2, seed = 1, key) { return cached(`rp${key || pts.join()}a${amp}s${seed}`, () => toPath(jitter(sampleEdges(pts, 14), amp, seed))); }
function roughCircle(r, amp = 1.6, seed = 1, rx = r, ry = r) { return cached(`rc${r | 0}${rx | 0}${ry | 0}a${amp}s${seed}`, () => { const n = Math.max(24, Math.round(r / 4)), pts = []; for (let i = 0; i < n; i++) { const a = i / n * 6.2832; pts.push([Math.cos(a) * rx, Math.sin(a) * ry]); } return toPath(jitter(pts, amp, seed)); }); }
function starPts(R0, R1, n = 5, rot = -Math.PI / 2) { const p = []; for (let i = 0; i < n * 2; i++) { const a = rot + i * Math.PI / n, r = i % 2 ? R1 : R0; p.push([Math.cos(a) * r, Math.sin(a) * r]); } return p; }

// ---------- frame context ----------
class Frame {
  constructor(ctx, scale, f) { this.ctx = ctx; this.s = scale; this.f = f; this.t = f / FPS; this.boxes = []; this.texts = []; this.pat = null; this.cam = { x: 540, y: 960, z: 1, rot: 0 }; }
  pattern() { if (!this.pat) this.pat = this.ctx.createPattern(paperTexture(), 'repeat'); return this.pat; }
  // run fn in a layer that moves with depth d (0 = fixed to screen, 1 = world)
  layer(d, fn) {
    const c = this.cam, ctx = this.ctx; ctx.save();
    ctx.translate(W / 2, H / 2); ctx.rotate(c.rot * d); const z = 1 + (c.z - 1) * d; ctx.scale(z, z); ctx.translate(-(W / 2 + (c.x - W / 2) * d), -(H / 2 + (c.y - H / 2) * d));
    fn(); ctx.restore();
  }
}

// paper(): fill a Path2D like a cut piece of paper: stacked drop shadow, flat colour, grain, lit edge.
function paper(R, p, fill, o = {}) {
  const ctx = R.ctx, sh = o.shadow === undefined ? 1 : o.shadow;
  if (sh) { ctx.save(); ctx.fillStyle = `rgba(28,18,30,${.16 * sh})`; ctx.translate(10 * sh, 15 * sh); ctx.fill(p); ctx.restore(); ctx.save(); ctx.fillStyle = `rgba(28,18,30,${.26 * sh})`; ctx.translate(4 * sh, 6 * sh); ctx.fill(p); ctx.restore(); }
  ctx.fillStyle = fill; ctx.fill(p);
  if (o.grain !== false) { ctx.save(); ctx.globalAlpha = o.grainA || .17; ctx.globalCompositeOperation = 'overlay'; ctx.fillStyle = R.pattern(); ctx.fill(p); ctx.restore(); }
  if (o.edge !== false) { ctx.save(); ctx.clip(p); ctx.lineWidth = 5; ctx.strokeStyle = 'rgba(255,255,255,.38)'; ctx.translate(2, 2); ctx.stroke(p); ctx.translate(-4, -4); ctx.strokeStyle = 'rgba(0,0,0,.10)'; ctx.stroke(p); ctx.restore(); }
}
function pieceRect(R, x, y, w, h, fill, o = {}) { const ctx = R.ctx; ctx.save(); ctx.translate(x, y); if (o.rot) ctx.rotate(o.rot); if (o.sc) ctx.scale(o.sc, o.sc); paper(R, roughRect(w, h, o.r === undefined ? 12 : o.r, o.amp === undefined ? 2.2 : o.amp, o.seed || 1), fill, o); ctx.restore(); }
function pieceCircle(R, x, y, r, fill, o = {}) { const ctx = R.ctx; ctx.save(); ctx.translate(x, y); if (o.rot) ctx.rotate(o.rot); paper(R, roughCircle(r, o.amp === undefined ? 1.6 : o.amp, o.seed || 1, r * (o.sx || 1), r * (o.sy || 1)), fill, o); ctx.restore(); }
function piecePoly(R, x, y, pts, fill, o = {}) { const ctx = R.ctx; ctx.save(); ctx.translate(x, y); if (o.rot) ctx.rotate(o.rot); if (o.sc) ctx.scale(o.sc, o.sc); paper(R, roughPoly(pts, o.amp === undefined ? 1.8 : o.amp, o.seed || 1, o.key), fill, o); ctx.restore(); }
function pieceStar(R, x, y, r0, fill, o = {}) { piecePoly(R, x, y, starPts(r0, r0 * (o.inner || .46), o.n || 5), fill, Object.assign({ key: `star${r0}${o.inner}${o.n}` }, o)); }

// ---------- text ----------
function font(sz, fam = 'Slab') { return `${Math.round(sz)}px "${fam}"`; }
function txt(R, s, x, y, o = {}) {
  const ctx = R.ctx; ctx.save(); ctx.font = font(o.size || 60, o.font || 'Slab'); ctx.textAlign = o.align || 'center'; ctx.textBaseline = o.base || 'middle';
  if (o.rot) { ctx.translate(x, y); ctx.rotate(o.rot); x = 0; y = 0; }
  if (o.stroke) { ctx.lineJoin = 'round'; ctx.lineWidth = o.strokeW || 8; ctx.strokeStyle = o.stroke; ctx.strokeText(s, x, y); }
  ctx.fillStyle = o.fill || C.ink; ctx.fillText(s, x, y); ctx.restore();
}
function measure(R, s, size, fam = 'Slab') { const ctx = R.ctx; ctx.save(); ctx.font = font(size, fam); const w = ctx.measureText(s).width; ctx.restore(); return w; }
// torn paper tag with text on it (the caption / banner / stamp look). Returns {w,h}
function tag(R, s, x, y, o = {}) {
  const size = o.size || 60, fam = o.font || 'Slab', w = measure(R, s, size, fam), padX = o.padX === undefined ? size * .42 : o.padX, padY = o.padY === undefined ? size * .26 : o.padY;
  const bw = w + padX * 2, bh = size * 1.05 + padY * 2, ctx = R.ctx; ctx.save(); ctx.translate(x, y); if (o.rot) ctx.rotate(o.rot); if (o.sc && o.sc !== 1) ctx.scale(o.sc, o.sc);
  const jx = o.boil ? Math.floor(R.f / 2) : 0, rr = rng(jx * 7 + 3);
  if (o.boil) ctx.translate((rr() - .5) * 3, (rr() - .5) * 3);
  paper(R, roughRect(bw, bh, o.r === undefined ? size * .14 : o.r, o.amp === undefined ? 2.4 : o.amp, o.seed || (hstr(s) & 255)), o.bg || C.white, { shadow: o.shadow === undefined ? 1 : o.shadow });
  txt(R, s, 0, size * .03, { size, fill: o.fg || C.ink, font: fam });
  ctx.restore(); return { w: bw, h: bh };
}
function tape(R, x, y, rot = 0, w = 120, h = 42, col = 'rgba(244,222,160,.85)') { const ctx = R.ctx; ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.fillStyle = 'rgba(0,0,0,.10)'; ctx.fillRect(-w / 2 + 3, -h / 2 + 5, w, h); ctx.fillStyle = col; const p = new Path2D(); p.moveTo(-w / 2, -h / 2); for (let i = 0; i <= 4; i++) p.lineTo(-w / 2 + (i % 2 ? 6 : 0), -h / 2 + i * h / 4); p.lineTo(w / 2, h / 2); for (let i = 4; i >= 0; i--) p.lineTo(w / 2 - (i % 2 ? 0 : 6), -h / 2 + i * h / 4); p.closePath(); ctx.fill(p); ctx.restore(); }

module.exports = { W, H, FPS, C, clamp, lerp, remap, E, spring, rng, hstr, noise1, kf, mix, lighten, darken, paper, pieceRect, pieceCircle, piecePoly, pieceStar, roughRect, roughPoly, roughCircle, starPts, toPath, Frame, txt, tag, tape, measure, font, createCanvas, Path2D, jitter, sampleEdges, cached };
