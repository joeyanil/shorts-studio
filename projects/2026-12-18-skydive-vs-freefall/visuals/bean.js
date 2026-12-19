'use strict';
// bean.js - "Bean", an ORIGINAL paper-cut narrator (mint-green bean, big white eyes, leaf sprout). Built only from our own paper shapes.
const L = require('./lib');
const { C, E, lerp, clamp, rng, noise1, paper, pieceCircle, pieceRect, piecePoly, pieceStar, roughCircle, roughPoly, roughRect, toPath, jitter, cached } = L;

// ---- emotion table. lid: eyelid cover 0..1 | lidAng: >0 angry slant, <0 sad slant | brow: px up(-)/down(+) | browAng: >0 angry | browSkew: raises the right brow
// pup: pupil size | mw: mouth width | mc: mouth curve (+smile, -frown) | ms: mouth skew (smirk) | tint: envy green | blush | spark | sweat | tear | shake | steam | vein
const EMO = {
  neutral:   { lid: .00, lidAng: 0,   brow: 0,   browAng: 0,    browSkew: 0,   pup: 1.0, mw: 1.0, mc: .25,  ms: 0,   tint: 0,  blush: 0,  spark: 0, sweat: 0, tear: 0, shake: 0,   steam: 0, vein: 0 },
  jealous:   { lid: .34, lidAng: .30, brow: 6,   browAng: .38,  browSkew: 0,   pup: .72, mw: .9,  mc: -.10, ms: .0,  tint: .9, blush: 0,  spark: 0, sweat: 0, tear: 0, shake: 1.6, steam: 1, vein: 1 },
  shaken:    { lid: .00, lidAng: -.1, brow: -16, browAng: -.25, browSkew: 0,   pup: .55, mw: .8,  mc: -.45, ms: 0,   tint: .35,blush: 0,  spark: 0, sweat: 1, tear: .4,shake: 2.6, steam: 0, vein: 0 },
  awe:       { lid: .00, lidAng: 0,   brow: -20, browAng: -.10, browSkew: 0,   pup: 1.25,mw: .9,  mc: .20,  ms: 0,   tint: 0,  blush: .5, spark: 1, sweat: 0, tear: 0, shake: 0,   steam: 0, vein: 0 },
  smug_sad:  { lid: .22, lidAng: 0,   brow: 0,   browAng: .05,  browSkew: -16, pup: .9,  mw: .95, mc: .45,  ms: .55, tint: 0,  blush: 0,  spark: 0, sweat: 1, tear: 0, shake: 0,   steam: 0, vein: 0 },
  impressed: { lid: .00, lidAng: 0,   brow: -16, browAng: -.15, browSkew: 0,   pup: 1.3, mw: 1.1, mc: .85,  ms: 0,   tint: 0,  blush: 1,  spark: 1, sweat: 0, tear: 0, shake: 0,   steam: 0, vein: 0 },
  deadpan:   { lid: .46, lidAng: 0,   brow: 4,   browAng: 0,    browSkew: 0,   pup: .85, mw: .85, mc: 0,    ms: 0,   tint: 0,  blush: 0,  spark: 0, sweat: 0, tear: 0, shake: 0,   steam: 0, vein: 0 },
  gasp:      { lid: .00, lidAng: 0,   brow: -26, browAng: -.20, browSkew: 0,   pup: .6,  mw: .7,  mc: 0,    ms: 0,   tint: 0,  blush: 0,  spark: 0, sweat: 1, tear: 0, shake: .8,  steam: 0, vein: 0 },
  betrayed:  { lid: .00, lidAng: -.18,brow: -10, browAng: -.45, browSkew: 0,   pup: .45, mw: .8,  mc: -.65, ms: 0,   tint: .15,blush: 0,  spark: 0, sweat: 1, tear: 1, shake: 1.0, steam: 0, vein: 0 },
  pleading:  { lid: .00, lidAng: -.12,brow: -12, browAng: -.50, browSkew: 0,   pup: 1.45,mw: .85, mc: -.30, ms: 0,   tint: 0,  blush: .4, spark: 1, sweat: 0, tear: 1, shake: .5,  steam: 0, vein: 0 },
};
const KEYS = Object.keys(EMO.neutral);
function emoBlend(a, b, u) { const o = {}; for (const k of KEYS) o[k] = lerp(a[k], b[k], u); return o; }

// ---- speech -> mouth. words: [{w,start,end}] ; returns {open 0..1, shape 'A'|'O'|'E'}
const VOW = { a: ['A', 1], e: ['E', .7], i: ['E', .6], o: ['O', 1], u: ['O', .8], y: ['E', .6] };
function syl(w) { const g = w.toLowerCase().replace(/[^a-z]/g, '').match(/[aeiouy]+/g); return Math.max(1, g ? g.length : 1); }
function speechAt(t, words, idxCache) {
  // binary search the word containing t
  let lo = 0, hi = words.length - 1, hit = -1;
  while (lo <= hi) { const m = (lo + hi) >> 1, w = words[m]; if (t < w.start) hi = m - 1; else if (t > w.end) lo = m + 1; else { hit = m; break; } }
  if (hit < 0) return { open: 0, shape: 'A' };
  const w = words[hit], u = (t - w.start) / Math.max(.05, w.end - w.start), n = syl(w.w), ph = u * n * Math.PI;
  const vm = (w.w.toLowerCase().match(/[aeiouy]/) || ['a'])[0], v = VOW[vm];
  const env = Math.pow(Math.abs(Math.sin(ph)), .75) * Math.min(1, u * 8, (1 - u) * 6 + .15);
  return { open: clamp(env * v[1] * (/[.!?]$/.test(w.w) ? .85 : 1)), shape: v[0] };
}

// ---- body geometry (cached once)
function eggPts() { const p = []; for (let i = 0; i < 64; i++) { const th = i / 64 * 6.2832, ex = Math.cos(th), ey = Math.sin(th); p.push([128 * Math.sign(ex) * Math.pow(Math.abs(ex), .9) * (1 + .10 * ey), -205 + 196 * Math.sign(ey) * Math.pow(Math.abs(ey), ey > 0 ? .62 : 1)]); } return p; }
const bodyPath = () => cached('beanBody', () => toPath(jitter(eggPts(), 1.6, 11)));
const leafPts = [[0, 0], [26, -30], [66, -42], [86, -20], [60, 6], [24, 8]];

// ---- draw. s: {x,y,sc,flip,squash,lean, look:{x,y}, e: emotion params (already blended), mouth:{open,shape}, armL:{a,b}, armR:{a,b}, t, blink, acc:{goggles}, vx, bob}
function drawBean(R, s) {
  const ctx = R.ctx, e = s.e || EMO.neutral, t = s.t === undefined ? R.t : s.t, sc = s.sc || 1, flip = s.flip || 1, sq = s.squash || 1;
  const rr = rng(Math.floor(t * 30 / 2) * 13 + 5);
  const shk = e.shake ? [(rr() - .5) * 2 * e.shake, (rr() - .5) * 2 * e.shake * .6] : [0, 0];
  const lean = (s.lean || 0) + (e.shake ? (rr() - .5) * e.shake * .8 : 0);
  const tr = (lx, ly) => { // local -> world (for hands / props)
    const a = lean * Math.PI / 180, kx = flip * sc / Math.sqrt(sq), ky = sc * sq, x = lx * kx, y = ly * ky;
    return [s.x + shk[0] + x * Math.cos(a) - y * Math.sin(a), s.y + shk[1] + x * Math.sin(a) + y * Math.cos(a)];
  };
  ctx.save(); ctx.translate(s.x + shk[0], s.y + shk[1]); ctx.rotate(lean * Math.PI / 180); ctx.scale(flip * sc / Math.sqrt(sq), sc * sq);
  const pal = s.pal || {}, body = pal.body ? (e.tint ? L.mix(pal.body, '#B6D84A', e.tint * .7) : pal.body) : mixMint(e.tint), bodyD = pal.bodyD ? (e.tint ? L.mix(pal.bodyD, '#7FA32A', e.tint * .7) : pal.bodyD) : mixMintD(e.tint);
  const breathe = 1 + .012 * Math.sin(t * 5.4); ctx.scale(1 / breathe, breathe);
  // feet
  const hop = s.bob || 0;
  pieceCircle(R, -58, -6, 40, (s.pal&&s.pal.bodyD)||C.mintD, { sx: 1, sy: .55, seed: 3, shadow: .7 }); pieceCircle(R, 58, -6, 40, (s.pal&&s.pal.bodyD)||C.mintD, { sx: 1, sy: .55, seed: 4, shadow: .7 });
  // back arm (viewer's right arm drawn behind body when raised high)
  const hands = {};
  const arm = (side, a, back) => {
    const sh = [side * 112, -172], ang = (a.a || 0) * Math.PI / 180, br = (a.b || 0) * Math.PI / 180; const dx = side;
    const u = [dx * Math.sin(ang), Math.cos(ang)], l2 = ang + br * dx * -1, u2 = [dx * Math.sin(l2), Math.cos(l2)];
    const el = [sh[0] + u[0] * 78, sh[1] + u[1] * 78], hd = [el[0] + u2[0] * 70, el[1] + u2[1] * 70];
    if (back) return { hd };
    const seg = (p, q, w, col) => { const len = Math.hypot(q[0] - p[0], q[1] - p[1]), rot = Math.atan2(q[1] - p[1], q[0] - p[0]); ctx.save(); ctx.translate((p[0] + q[0]) / 2, (p[1] + q[1]) / 2); ctx.rotate(rot); paper(R, roughRect(len + 22, w, w / 2, 1.2, 21), col, { shadow: .8 }); ctx.restore(); };
    seg(sh, el, 34, bodyD); seg(el, hd, 32, bodyD); pieceCircle(R, hd[0], hd[1], 25, body, { seed: 8, shadow: .8 });
    return { hd };
  };
  // paper body, side-shade piece, belly
  paper(R, bodyPath(), body, { shadow: 1.1 });
  ctx.save(); ctx.clip(bodyPath()); ctx.translate(112, -120); paper(R, roughCircle(150, 2, 5), bodyD, { shadow: 0, edge: true }); ctx.restore();
  pieceCircle(R, -4, -92, 88, C.cream, { sx: .95, sy: .78, seed: 6, shadow: .5 });
  // blush
  if (e.blush > .02) { ctx.save(); ctx.globalAlpha = .75 * e.blush; pieceCircle(R, -98, -236, 24, C.pink, { shadow: 0, grain: false, edge: false, sy: .7 }); pieceCircle(R, 98, -236, 24, C.pink, { shadow: 0, grain: false, edge: false, sy: .7 }); ctx.restore(); }
  // eyes
  const lk = s.look || { x: 0, y: 0 }, blink = clamp(s.blink === undefined ? blinkAt(t) : s.blink), lidAmt = clamp(Math.max(e.lid, blink));
  for (const sd of [-1, 1]) {
    const ex = sd * 54, ey = -292;
    pieceCircle(R, ex, ey, 47, C.white, { seed: 30 + sd, shadow: .5, amp: 1 });
    ctx.save(); ctx.beginPath(); ctx.arc(ex, ey, 46, 0, 6.2832); ctx.clip();
    const pr = 21 * e.pup, px = ex + lk.x * 15, py = ey + lk.y * 14;
    ctx.fillStyle = C.ink; ctx.beginPath(); ctx.arc(px, py, pr, 0, 6.2832); ctx.fill();
    ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.arc(px - pr * .32, py - pr * .34, Math.max(3, pr * .27), 0, 6.2832); ctx.fill();
    if (e.spark > .05) { ctx.fillStyle = '#fff'; ctx.globalAlpha = e.spark; const sp = 1 + .12 * Math.sin(t * 14 + sd); ctx.save(); ctx.translate(px + pr * .35, py + pr * .35); ctx.scale(sp, sp); ctx.beginPath(); ctx.arc(0, 0, pr * .2, 0, 6.2832); ctx.fill(); ctx.restore(); }
    // eyelid (mint paper) slanted for angry/sad
    if (lidAmt > .01 || Math.abs(e.lidAng) > .01) {
      const y0 = ey - 48 + lidAmt * 96, slant = Math.tan(e.lidAng) * 60, yIn = y0 + slant, yOut = y0 - slant;
      const yL = sd === -1 ? yOut : yIn, yR = sd === -1 ? yIn : yOut;
      ctx.fillStyle = body; ctx.beginPath(); ctx.moveTo(ex - 60, ey - 62); ctx.lineTo(ex + 60, ey - 62); ctx.lineTo(ex + 60, yR); ctx.lineTo(ex - 60, yL); ctx.closePath(); ctx.fill();
      ctx.strokeStyle = bodyD; ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(ex - 60, yL); ctx.lineTo(ex + 60, yR); ctx.stroke();
    }
    ctx.restore();
    // brow
    const by = -356 + e.brow + (sd === 1 ? e.browSkew : 0), ba = e.browAng * (sd === -1 ? 1 : -1);
    ctx.save(); ctx.translate(ex, by); ctx.rotate(ba); paper(R, roughRect(62, 11, 5, .8, 40 + sd), C.ink, { shadow: .4, grain: false, edge: false }); ctx.restore();
  }
  // goggles
  if (s.acc && s.acc.goggles) { for (const sd of [-1, 1]) { ctx.save(); ctx.translate(sd * 54, -292); ctx.lineWidth = 13; ctx.strokeStyle = C.kraftD; ctx.beginPath(); ctx.arc(0, 0, 56, 0, 6.2832); ctx.stroke(); ctx.fillStyle = 'rgba(143,162,255,.28)'; ctx.fill(); ctx.restore(); } ctx.fillStyle = C.kraftD; ctx.fillRect(-12, -300, 24, 14); ctx.fillRect(-190, -312, 76, 16); ctx.fillRect(114, -312, 76, 16); }
  // mouth
  mouth(R, s.mouth || { open: 0, shape: 'A' }, e);
  // envy vein, sweat, tears, steam, sparkles
  if (e.vein > .1) { ctx.save(); ctx.translate(96, -372); ctx.rotate(.3); ctx.strokeStyle = C.red; ctx.lineWidth = 9; ctx.lineCap = 'round'; const g = 1 + .15 * Math.sin(t * 18); ctx.scale(g, g); for (const o of [-1, 1]) { ctx.beginPath(); ctx.moveTo(-14, -14 * o); ctx.quadraticCurveTo(0, 0, -14, 14 * o); ctx.moveTo(14, -14 * o); ctx.quadraticCurveTo(0, 0, 14, 14 * o); } ctx.stroke(); ctx.restore(); }
  if (e.sweat > .1) for (let i = 0; i < 2; i++) { const ph = ((t * .9 + i * .5) % 1), x0 = i ? -112 : 118, y0 = -352 + ph * 90; ctx.save(); ctx.globalAlpha = (1 - ph) * e.sweat; ctx.translate(x0, y0); piecePoly(R, 0, 0, [[0, -20], [13, 6], [9, 18], [-9, 18], [-13, 6]], '#7EC8F5', { shadow: .3, amp: .6, key: 'drop' }); ctx.restore(); }
  if (e.tear > .1) for (const sd of [-1, 1]) { const ph = ((t * 1.1 + (sd > 0 ? .4 : 0)) % 1); ctx.save(); ctx.globalAlpha = e.tear * (1 - ph * .7); ctx.translate(sd * 70, -262 + ph * 70); piecePoly(R, 0, 0, [[0, -18], [11, 4], [8, 15], [-8, 15], [-11, 4]], '#7EC8F5', { shadow: 0, amp: .5, key: 'drop' }); ctx.restore(); }
  if (e.steam > .1) for (let i = 0; i < 3; i++) { const ph = ((t * .8 + i / 3) % 1); ctx.save(); ctx.globalAlpha = (1 - ph) * .85 * e.steam; ctx.translate((i - 1) * 46 + Math.sin(t * 4 + i) * 6, -410 - ph * 90); pieceCircle(R, 0, 0, 14 + ph * 22, '#FFFFFF', { shadow: 0, grain: false, edge: false }); ctx.restore(); }
  if (e.spark > .1) for (let i = 0; i < 4; i++) { const ph = (t * .9 + i * .27) % 1, a = i * 1.7 + 1, r0 = 190 + 30 * Math.sin(i * 2); ctx.save(); ctx.globalAlpha = Math.sin(ph * Math.PI) * e.spark; ctx.translate(Math.cos(a) * r0, -290 + Math.sin(a) * r0 * .75); ctx.rotate(ph * 2); const k = .4 + Math.sin(ph * Math.PI) * .8; ctx.scale(k, k); pieceStar(R, 0, 0, 26, C.yellow, { shadow: 0, inner: .38, n: 4, amp: .6 }); ctx.restore(); }
  // arms (front)
  hands.L = arm(-1, s.armL || { a: 14, b: 8 }).hd; hands.R = arm(1, s.armR || { a: 14, b: 8 }).hd;
  // leaf sprout with spring lag
  const lag = clamp(-(s.vx || 0) * .045, -30, 30), sw = 9 * Math.sin(t * 2.3) + lag + (s.leaf || 0);
  ctx.save(); ctx.translate(0, -388); ctx.rotate(sw * Math.PI / 180); ctx.strokeStyle = C.mintD; ctx.lineWidth = 9; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(0, 8); ctx.quadraticCurveTo(-6, -26, 4, -52); ctx.stroke();
  ctx.translate(4, -52); piecePoly(R, 0, 0, leafPts, C.green, { rot: -.5, seed: 9, shadow: .6, key: 'leafA', sc: .8 }); piecePoly(R, 0, 0, leafPts.map(p => [-p[0], p[1]]), C.green, { rot: .5, seed: 10, shadow: .6, key: 'leafB', sc: .65 }); ctx.restore();
  ctx.restore();
  return { L: tr(hands.L[0], hands.L[1]), R: tr(hands.R[0], hands.R[1]), head: tr(0, -300), top: tr(0, -440), mouth: tr(0, -222), tr };
}
function mixMint(t) { return t ? L.mix(C.mint, '#B6D84A', t * .7) : C.mint; }
function mixMintD(t) { return t ? L.mix(C.mintD, '#7FA32A', t * .7) : C.mintD; }
function blinkAt(t) { const per = 3.1, ph = (t + 0.7) % per; return ph < .13 ? Math.sin(ph / .13 * Math.PI) : 0; }
function mouth(R, m, e) {
  const ctx = R.ctx, o = clamp(m.open), shape = m.shape, mw = e.mw, my = -214; ctx.save(); ctx.translate(0, my);
  const w = (shape === 'O' ? 34 : shape === 'E' ? 74 : 56) * mw, h = o * (shape === 'O' ? 52 : shape === 'E' ? 26 : 50);
  const sm = e.mc * 26, sk = e.ms * 16;
  if (o < .08) { ctx.strokeStyle = C.plum; ctx.lineWidth = 9; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(-62 * mw, -sk * .5 - 0); ctx.quadraticCurveTo(0, sm * 1.1, 62 * mw, sk * .5 - 8 * Math.sign(e.ms || 0)); ctx.stroke(); }
  else {
    const p = new L.Path2D(); p.moveTo(-w, -sk * .4); p.quadraticCurveTo(0, sm * .6 - h * .15, w, sk * .4); p.quadraticCurveTo(0, h * 1.5 + sm * .6, -w, -sk * .4); p.closePath();
    ctx.fillStyle = C.plum; ctx.fill(p); ctx.save(); ctx.clip(p); ctx.fillStyle = C.pink; ctx.beginPath(); ctx.ellipse(0, h * 1.0 + 4, w * .62, h * .5, 0, 0, 6.2832); ctx.fill(); ctx.restore();
    if (e.mc > .4 && o > .3) { ctx.save(); ctx.clip(p); ctx.fillStyle = C.white; ctx.fillRect(-w * .7, -sk * .4 - 2, w * 1.4, 11); ctx.restore(); }
  }
  ctx.restore();
}
module.exports = { drawBean, EMO, emoBlend, speechAt, blinkAt };
