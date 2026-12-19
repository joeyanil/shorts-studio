'use strict';
// props.js - paper props. Every prop is drawn at (x,y) = its centre, in world units, and takes progress values (0..1) from the scene.
const L = require('./lib');
const { C, E, clamp, lerp, remap, rng, hstr, paper, pieceRect, pieceCircle, piecePoly, pieceStar, roughRect, roughPoly, roughCircle, txt, tag, tape, measure, Path2D, starPts } = L;
const IMG = {};            // preloaded real images (set by render.js)

function macWin(R, x, y, w, h, o = {}) {
  const ctx = R.ctx; ctx.save(); ctx.translate(x, y); if (o.rot) ctx.rotate(o.rot); if (o.sc) ctx.scale(o.sc, o.sc);
  paper(R, roughRect(w, h, 22, 1.6, o.seed || 5), o.body || C.white, { shadow: o.shadow === undefined ? 1.2 : o.shadow });
  paper(R, roughRect(w, 56, 22, 1.2, (o.seed || 5) + 1), o.bar || C.greyL, { shadow: 0, edge: false, grain: false });
  [[C.red, -w / 2 + 36], [C.yellow, -w / 2 + 70], [C.green, -w / 2 + 104]].forEach(([c, px], i) => pieceCircle(R, px, -h / 2 + 28, 11, c, { shadow: .3, amp: .5, seed: i }));
  if (o.title) txt(R, o.title, 0, -h / 2 + 30, { size: 26, font: 'Brico', fill: C.ink });
  const sbw = o.sidebar === false ? 0 : w * .28, cx0 = -w / 2 + sbw, rr = rng(o.seed || 9);
  if (sbw) { ctx.fillStyle = 'rgba(214,210,196,.55)'; ctx.fillRect(-w / 2 + 6, -h / 2 + 62, sbw - 6, h - 68); for (let i = 0; i < 5; i++) { ctx.fillStyle = i === 0 ? (o.accent || C.blue) : 'rgba(35,27,46,.22)'; ctx.beginPath(); ctx.roundRect(-w / 2 + 22, -h / 2 + 84 + i * 40, sbw - 40, 16, 8); ctx.fill(); } }
  const rows = o.rows || 6, rh = (h - 100) / rows;
  for (let i = 0; i < rows; i++) { const hi = o.hi === i, yy = -h / 2 + 70 + i * rh + rh / 2; ctx.fillStyle = hi ? (o.accent || C.blue) : 'rgba(35,27,46,.13)'; ctx.globalAlpha = hi ? .95 : 1; ctx.beginPath(); ctx.roundRect(cx0 + 18, yy - rh * .3, (w - sbw - 36) * (hi ? 1 : .55 + rr() * .4), rh * .6, 8); ctx.fill(); ctx.globalAlpha = 1; }
  if (o.content) o.content(ctx);
  ctx.restore();
}
function cursor(R, x, y, o = {}) {
  const ctx = R.ctx, k = o.sc || 1; ctx.save(); ctx.translate(x, y); ctx.rotate(o.rot || -.1); ctx.scale(k * (1 - (o.press || 0) * .12), k * (1 - (o.press || 0) * .12));
  if (o.click !== undefined && o.click > 0 && o.click < 1) { ctx.save(); ctx.globalAlpha = 1 - o.click; ctx.strokeStyle = o.ring || C.coral; ctx.lineWidth = 9 * (1 - o.click) + 2; ctx.beginPath(); ctx.arc(0, 0, 20 + o.click * 90, 0, 6.2832); ctx.stroke(); ctx.restore(); }
  piecePoly(R, 0, 0, [[0, 0], [0, 74], [19, 57], [32, 88], [47, 82], [34, 52], [60, 52]], o.col || C.ink, { amp: .6, key: 'cursor', shadow: .9 }); ctx.restore();
}
function bubble(R, x, y, w, h, s, o = {}) {
  const ctx = R.ctx; ctx.save(); ctx.translate(x, y); if (o.rot) ctx.rotate(o.rot); if (o.sc) ctx.scale(o.sc, o.sc);
  const tx = (o.tail || 0) * w * .35; piecePoly(R, tx, h / 2 - 4, [[-26, 0], [26, 0], [(o.tail || 0) * 30, 56]], o.bg || C.white, { amp: .5, key: 'tail' + (o.tail || 0), shadow: .8 });
  paper(R, roughRect(w, h, h * .4, 2, o.seed || 4), o.bg || C.white, { shadow: .9 });
  txt(R, s, 0, 2, { size: o.size || 40, font: o.font || 'Brico', fill: o.fg || C.ink }); ctx.restore();
}
function polaroid(R, x, y, w, o = {}) {
  const ctx = R.ctx, h = w * 1.18, ih = w * .72; ctx.save(); ctx.translate(x, y); ctx.rotate(o.rot || 0); if (o.sc) ctx.scale(o.sc, o.sc);
  paper(R, roughRect(w, h, 8, 1.4, o.seed || 3), C.white, { shadow: 1 });
  ctx.save(); ctx.translate(0, -h / 2 + ih / 2 + w * .06); ctx.fillStyle = o.tint || C.blueL; ctx.fillRect(-w * .44, -ih / 2, w * .88, ih);
  ctx.fillStyle = 'rgba(255,255,255,.85)'; ctx.fillRect(-w * .40, -ih / 2 + 10, w * .80, 14); ctx.fillStyle = 'rgba(35,27,46,.25)'; for (let i = 0; i < 3; i++) ctx.fillRect(-w * .38, -ih / 2 + 40 + i * 24, w * (.5 - i * .1), 12);
  ctx.fillStyle = o.accent || C.blue; ctx.beginPath(); ctx.roundRect(w * .12, ih * .08, w * .26, ih * .22, 8); ctx.fill();
  if (o.flash) { ctx.fillStyle = `rgba(255,255,255,${o.flash})`; ctx.fillRect(-w * .44, -ih / 2, w * .88, ih); } ctx.restore();
  if (o.label) txt(R, o.label, 0, h / 2 - w * .1, { size: w * .13, font: 'Marker', fill: C.ink });
  ctx.restore();
}
function film(R, x, y, len, h, t, o = {}) {
  const ctx = R.ctx; ctx.save(); ctx.translate(x, y); ctx.rotate(o.rot || 0);
  paper(R, roughRect(len, h, 10, 1.5, 2), C.ink, { shadow: 1.1, grainA: .1 });
  const fw = h * .86, step = fw + 22, off = ((t * (o.speed || 300)) % step);
  ctx.save(); ctx.beginPath(); ctx.rect(-len / 2 + 4, -h / 2, len - 8, h); ctx.clip();
  for (let i = -1; i < len / step + 2; i++) { const fx = -len / 2 + i * step - off + fw / 2 + 20; const hue = (i + Math.floor(t * (o.speed || 300) / step)) % 3; ctx.save(); ctx.translate(fx, 0); ctx.fillStyle = [C.blueL, C.mintL, C.yellow][((hue % 3) + 3) % 3]; ctx.beginPath(); ctx.roundRect(-fw / 2, -h / 2 + 30, fw, h - 60, 8); ctx.fill(); ctx.fillStyle = 'rgba(255,255,255,.8)'; ctx.fillRect(-fw * .4, -h / 2 + 44, fw * .8, 10); ctx.fillStyle = 'rgba(35,27,46,.3)'; ctx.fillRect(-fw * .4, -h / 2 + 66, fw * .5, 9); ctx.fillStyle = C.blue; ctx.beginPath(); ctx.arc(fw * .22, h * .12, 14, 0, 6.2832); ctx.fill(); ctx.restore(); }
  ctx.fillStyle = C.cream; for (let i = -1; i < len / 36 + 2; i++) { const hx = -len / 2 + i * 36 - ((t * (o.speed || 300)) % 36); ctx.beginPath(); ctx.roundRect(hx, -h / 2 + 8, 16, 14, 3); ctx.fill(); ctx.beginPath(); ctx.roundRect(hx, h / 2 - 22, 16, 14, 3); ctx.fill(); }
  ctx.restore(); ctx.restore();
}
function liveTag(R, x, y, o = {}) { const ctx = R.ctx, bl = (Math.floor(R.t * 2.2) % 2) ? 1 : .35; ctx.save(); ctx.translate(x, y); ctx.rotate(o.rot || -.05); ctx.scale(o.sc || 1, o.sc || 1); paper(R, roughRect(210, 82, 22, 2, 8), C.red, { shadow: 1 }); ctx.globalAlpha = bl; ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.arc(-58, 0, 15, 0, 6.2832); ctx.fill(); ctx.globalAlpha = 1; txt(R, 'LIVE', 22, 3, { size: 50, fill: '#fff' }); ctx.restore(); }
function stopwatch(R, x, y, r, o = {}) {
  const ctx = R.ctx, col = o.col || C.blue, u = clamp(o.sec / o.total); ctx.save(); ctx.translate(x, y); if (o.sc) ctx.scale(o.sc, o.sc); if (o.rot) ctx.rotate(o.rot);
  pieceRect(R, 0, -r - 18, 40, 34, C.greyL, { r: 8, seed: 2 }); pieceCircle(R, 0, 0, r + 22, col, { seed: 4, shadow: 1.1 }); pieceCircle(R, 0, 0, r, C.white, { seed: 5, shadow: 0 });
  ctx.fillStyle = col; ctx.globalAlpha = .28; ctx.beginPath(); ctx.moveTo(0, 0); ctx.arc(0, 0, r - 8, -Math.PI / 2, -Math.PI / 2 + u * 6.2832); ctx.closePath(); ctx.fill(); ctx.globalAlpha = 1;
  ctx.strokeStyle = C.ink; for (let i = 0; i < 60; i++) { const a = i / 60 * 6.2832, big = i % 5 === 0; ctx.lineWidth = big ? 6 : 3; ctx.beginPath(); ctx.moveTo(Math.cos(a) * (r - 10), Math.sin(a) * (r - 10)); ctx.lineTo(Math.cos(a) * (r - (big ? 34 : 22)), Math.sin(a) * (r - (big ? 34 : 22))); ctx.stroke(); }
  const a = -Math.PI / 2 + u * 6.2832; ctx.lineCap = 'round'; ctx.strokeStyle = C.red; ctx.lineWidth = 10; ctx.beginPath(); ctx.moveTo(-Math.cos(a) * 26, -Math.sin(a) * 26); ctx.lineTo(Math.cos(a) * (r - 40), Math.sin(a) * (r - 40)); ctx.stroke(); pieceCircle(R, 0, 0, 14, C.ink, { shadow: .3, amp: .3 });
  if (o.label) txt(R, o.label, 0, r * .46, { size: r * .34, fill: C.ink }); ctx.restore();
}
function priceTag(R, x, y, o = {}) {
  const ctx = R.ctx, sw = o.swing || 0; ctx.save(); ctx.translate(x, y - 330); ctx.rotate(sw); ctx.strokeStyle = C.ink; ctx.lineWidth = 6; ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(0, 330 - 150); ctx.stroke(); ctx.translate(0, 330);
  if (o.sc) ctx.scale(o.sc, o.sc);
  piecePoly(R, 0, 0, [[-150, -140], [-40, -170], [40, -170], [150, -140], [170, 150], [-170, 150]], o.bg || C.yellow, { amp: 2.4, key: 'pricetag', shadow: 1.3, seed: 7 }); pieceCircle(R, 0, -128, 20, C.cream, { shadow: 0, seed: 2 });
  txt(R, o.main || '$100', 0, 18, { size: o.size || 128, fill: C.ink }); txt(R, o.sub || '/ MONTH', 0, 112, { size: 44, fill: C.ink, font: 'Brico' }); ctx.restore();
}
function weekGrid(R, x, y, o = {}) {
  const ctx = R.ctx, cell = 22, gap = 4, cols = 7, rows = 24, w = cols * (cell + gap), h = rows * (cell + gap); ctx.save(); ctx.translate(x, y); if (o.sc) ctx.scale(o.sc, o.sc); if (o.rot) ctx.rotate(o.rot);
  paper(R, roughRect(w + 60, h + 120, 16, 2, 3), C.white, { shadow: 1.1 });
  ['M', 'T', 'W', 'T', 'F', 'S', 'S'].forEach((d, i) => txt(R, d, -w / 2 + i * (cell + gap) + cell / 2, -h / 2 - 28, { size: 26, font: 'Brico', fill: C.grey }));
  let n = 0; const fill = o.filled || 0;
  for (let c = 0; c < cols; c++) for (let r = 0; r < rows; r++) { const on = c === 0 && r < fill; n++; ctx.fillStyle = on ? (o.col || C.coral) : 'rgba(35,27,46,.14)'; const cx = -w / 2 + c * (cell + gap), cy = -h / 2 + r * (cell + gap); ctx.beginPath(); ctx.roundRect(cx, cy, cell, cell, 4); ctx.fill(); if (on) { ctx.strokeStyle = 'rgba(255,255,255,.7)'; ctx.lineWidth = 2; ctx.stroke(); } }
  txt(R, o.label || '168 HOURS', 0, h / 2 + 44, { size: 34, fill: C.ink }); ctx.restore(); return { w, h };
}
function laptop(R, x, y, w, o = {}) {
  const ctx = R.ctx, h = w * .62; ctx.save(); ctx.translate(x, y); if (o.rot) ctx.rotate(o.rot); if (o.sc) ctx.scale(o.sc, o.sc);
  piecePoly(R, 0, h / 2 + 18, [[-w * .62, 0], [w * .62, 0], [w * .54, 30], [-w * .54, 30]], C.greyL, { amp: 1.4, key: 'lapbase' + w, shadow: 1.1 }); paper(R, roughRect(w, h, 20, 1.8, 6), C.ink, { shadow: 1.1 });
  ctx.save(); ctx.fillStyle = o.screen || C.navy2; ctx.beginPath(); ctx.roundRect(-w / 2 + 16, -h / 2 + 16, w - 32, h - 32, 8); ctx.fill(); if (o.content) { ctx.beginPath(); ctx.rect(-w / 2 + 16, -h / 2 + 16, w - 32, h - 32); ctx.clip(); ctx.translate(-w / 2 + 16, -h / 2 + 16); o.content(ctx, w - 32, h - 32); } ctx.restore(); ctx.restore(); return { w, h };
}
function repoCard(R, img, x, y, w, o = {}) {
  const ctx = R.ctx, ar = img.height / img.width, h = w * ar; ctx.save(); ctx.translate(x, y); ctx.rotate(o.rot || 0); if (o.sc) ctx.scale(o.sc, o.sc);
  paper(R, roughRect(w + 36, h + 36, 14, 1.6, o.seed || 8), C.white, { shadow: 1.2 }); ctx.save(); ctx.beginPath(); ctx.rect(-w / 2, -h / 2, w, h); ctx.clip(); ctx.drawImage(img, -w / 2, -h / 2, w, h); ctx.restore();
  tape(R, -w * .42, -h / 2 - 12, -.5, 120, 42); tape(R, w * .42, -h / 2 - 12, .5, 120, 42);
  if (o.circle) { const c = o.circle, p = clamp(c.p); ctx.strokeStyle = c.col || C.red; ctx.lineWidth = 13; ctx.lineCap = 'round'; ctx.beginPath(); ctx.ellipse(c.x * w, c.y * h, c.rx * w, c.ry * h, -.08, -2.2, -2.2 + p * 6.9); ctx.stroke(); }
  ctx.restore(); return { w, h };
}
function keycap(R, x, y, label, o = {}) { const ctx = R.ctx, p = clamp(o.press || 0), s = o.size || 150; ctx.save(); ctx.translate(x, y + p * 18); if (o.rot) ctx.rotate(o.rot); piecePoly(R, 0, 14 - p * 10, [[-s / 2, -s / 2], [s / 2, -s / 2], [s / 2 + 8, s / 2 + 10], [-s / 2 - 8, s / 2 + 10]], C.greyL, { amp: 1, key: 'keybase' + s, shadow: 1 - p * .6 }); paper(R, roughRect(s, s, 22, 1.4, 5), C.white, { shadow: 1 - p * .7 }); txt(R, label, 0, 4, { size: s * .36, fill: C.ink }); if (o.ring) { ctx.strokeStyle = C.coral; ctx.globalAlpha = 1 - o.ring; ctx.lineWidth = 10; ctx.beginPath(); ctx.arc(0, 0, s * .6 + o.ring * 90, 0, 6.2832); ctx.stroke(); } ctx.restore(); }
function keyShape(R, x, y, label, col, o = {}) {
  const ctx = R.ctx; ctx.save(); ctx.translate(x, y); ctx.rotate(o.rot || 0); if (o.sc) ctx.scale(o.sc, o.sc);
  piecePoly(R, 70, 0, [[0, -10], [150, -10], [150, 34], [124, 34], [124, 10], [96, 10], [96, 34], [70, 34], [70, 10], [0, 10]], C.greyL, { amp: 1, key: 'keyshaft', shadow: 1 }); pieceCircle(R, 0, 0, 66, col, { seed: 6, shadow: 1.1 }); pieceCircle(R, 0, 0, 22, o.holeCol || C.cream, { shadow: 0 });
  tag(R, label, 70, 100, { size: 40, bg: C.white, rot: -.03 }); ctx.restore();
}
function toggle(R, x, y, on, o = {}) { const ctx = R.ctx; ctx.save(); ctx.translate(x, y); if (o.sc) ctx.scale(o.sc, o.sc); const u = E.out3(clamp(on)); paper(R, roughRect(210, 100, 50, 1.4, 2), L.mix(C.grey, o.col || C.green, u), { shadow: 1 }); pieceCircle(R, lerp(-52, 52, u), 0, 40, C.white, { seed: 3, shadow: 1 }); ctx.restore(); }
function searchBar(R, x, y, w, s, o = {}) { const ctx = R.ctx; ctx.save(); ctx.translate(x, y); if (o.sc) ctx.scale(o.sc, o.sc); paper(R, roughRect(w, 120, 60, 1.6, 5), C.white, { shadow: 1.2 }); ctx.strokeStyle = C.ink; ctx.lineWidth = 9; ctx.lineCap = 'round'; ctx.beginPath(); ctx.arc(-w / 2 + 70, -4, 21, 0, 6.2832); ctx.moveTo(-w / 2 + 86, 12); ctx.lineTo(-w / 2 + 108, 34); ctx.stroke(); ctx.font = L.font(o.size || 46, 'Brico'); ctx.fillStyle = C.ink; ctx.textAlign = 'left'; ctx.textBaseline = 'middle'; ctx.fillText(s, -w / 2 + 140, 3); if (o.caret && Math.floor(R.t * 2.4) % 2 === 0) { const cw = ctx.measureText(s).width; ctx.fillRect(-w / 2 + 144 + cw, -26, 5, 54); } ctx.restore(); }
function plugCable(R, x0, y0, x1, y1, o = {}) { const ctx = R.ctx; ctx.save(); ctx.lineCap = 'round'; ctx.strokeStyle = 'rgba(28,18,30,.22)'; ctx.lineWidth = 22; ctx.beginPath(); ctx.moveTo(x0 + 8, y0 + 12); ctx.bezierCurveTo(x0 + 8, y0 + 12 + (o.sag || 220), x1 + 8, y1 + 12 + (o.sag || 220), x1 + 8, y1 + 12); ctx.stroke(); ctx.strokeStyle = o.col || C.ink; ctx.lineWidth = 20; ctx.beginPath(); ctx.moveTo(x0, y0); ctx.bezierCurveTo(x0, y0 + (o.sag || 220), x1, y1 + (o.sag || 220), x1, y1); ctx.stroke(); ctx.restore(); }
function confetti(R, t0, x, y, o = {}) { const ctx = R.ctx, tt = R.t - t0; if (tt < 0 || tt > (o.life || 1.6)) return; const n = o.n || 40, r = rng(o.seed || 3); for (let i = 0; i < n; i++) { const a = -Math.PI / 2 + (r() - .5) * (o.spread || 2.6), v = (o.v || 700) * (.35 + r() * .8), gx = Math.cos(a) * v * tt, gy = Math.sin(a) * v * tt + 900 * tt * tt * .5, c = [C.coral, C.yellow, C.blue, C.mint, C.pink][i % 5], k = 14 + r() * 16; ctx.save(); ctx.globalAlpha = 1 - E.in2(tt / (o.life || 1.6)); ctx.translate(x + gx, y + gy); ctx.rotate(r() * 6 + tt * (3 + r() * 8)); ctx.fillStyle = c; if (i % 3 === 0) { pieceStar(R, 0, 0, k * .8, c, { shadow: .3, amp: .4, inner: .5 }); } else { ctx.fillRect(-k / 2, -k / 4, k, k / 2); } ctx.restore(); } }
function speedLines(R, cx, cy, o = {}) { const ctx = R.ctx, n = o.n || 22, r = rng(Math.floor(R.t * 15) + 7); ctx.save(); ctx.strokeStyle = o.col || 'rgba(255,255,255,.75)'; ctx.lineCap = 'round'; for (let i = 0; i < n; i++) { const a = i / n * 6.2832 + r() * .1, r0 = (o.r0 || 280) + r() * 60, r1 = r0 + 160 + r() * 220; ctx.lineWidth = 5 + r() * 8; ctx.beginPath(); ctx.moveTo(cx + Math.cos(a) * r0, cy + Math.sin(a) * r0); ctx.lineTo(cx + Math.cos(a) * r1, cy + Math.sin(a) * r1); ctx.stroke(); } ctx.restore(); }
function sparkleBurst(R, t0, x, y, o = {}) { const tt = R.t - t0; if (tt < 0 || tt > .9) return; const ctx = R.ctx, n = o.n || 8; for (let i = 0; i < n; i++) { const a = i / n * 6.2832, d = 40 + E.out3(tt / .9) * (o.r || 170); ctx.save(); ctx.globalAlpha = 1 - tt / .9; ctx.translate(x + Math.cos(a) * d, y + Math.sin(a) * d); ctx.rotate(tt * 3); pieceStar(R, 0, 0, 24 * (1 - tt / .9 * .5), o.col || C.yellow, { shadow: .2, n: 4, inner: .38, amp: .4 }); ctx.restore(); } }
function calendarPage(R, x, y, w, big, small, o = {}) { const ctx = R.ctx; ctx.save(); ctx.translate(x, y); ctx.rotate(o.rot || 0); if (o.sc) ctx.scale(o.sc, o.sc); paper(R, roughRect(w, w * 1.1, 14, 1.6, 4), C.white, { shadow: 1.1 }); ctx.save(); ctx.beginPath(); ctx.rect(-w / 2, -w * .55, w, w * .26); ctx.clip(); paper(R, roughRect(w, w * 1.1, 14, 1.6, 4), o.head || C.red, { shadow: 0, edge: false }); ctx.restore(); txt(R, small, 0, -w * .42, { size: w * .13, fill: '#fff', font: 'Brico' }); txt(R, big, 0, w * .1, { size: w * .52, fill: C.ink }); ctx.restore(); }
function moon(R, x, y, r) { pieceCircle(R, x, y, r, C.cream, { seed: 2, shadow: .8 }); pieceCircle(R, x - r * .3, y - r * .2, r * .2, C.cream2, { shadow: 0, grain: false }); pieceCircle(R, x + r * .3, y + r * .25, r * .28, C.cream2, { shadow: 0, grain: false }); }
function stars(R, n, seed, x0, x1, y0, y1) { const r = rng(seed), ctx = R.ctx; for (let i = 0; i < n; i++) { const x = lerp(x0, x1, r()), y = lerp(y0, y1, r()), s = 4 + r() * 8, tw = .5 + .5 * Math.sin(R.t * 3 + i * 1.7); ctx.fillStyle = `rgba(255,253,246,${.35 + .6 * tw})`; ctx.beginPath(); ctx.arc(x, y, s * (.6 + .4 * tw), 0, 6.2832); ctx.fill(); } }
function counterBoard(R, x, y, w, value, label, o = {}) { const ctx = R.ctx; ctx.save(); ctx.translate(x, y); ctx.rotate(o.rot || 0); if (o.sc) ctx.scale(o.sc, o.sc); paper(R, roughRect(w, 250, 26, 2, o.seed || 3), o.bg || C.white, { shadow: 1.2 }); txt(R, value, 0, -20, { size: o.size || 116, fill: o.fg || C.ink }); txt(R, label, 0, 82, { size: 36, font: 'Brico', fill: C.grey }); if (o.icon) o.icon(ctx); ctx.restore(); }
function box3(R, x, y, w, h, col, label, o = {}) { const ctx = R.ctx; ctx.save(); ctx.translate(x, y); if (o.rot) ctx.rotate(o.rot); if (o.sc) ctx.scale(o.sc, o.sc); paper(R, roughRect(w, h, 18, 2, o.seed || 3), col, { shadow: 1.2 }); if (label) txt(R, label, 0, 0, { size: o.size || 60, fill: o.fg || '#fff' }); ctx.restore(); }
function bigStamp(R, s, x, y, o = {}) { // slams in: starts huge and transparent, lands with a squash
  const hit = o.hit, tt = R.t - hit; if (tt < -.001) return null; const k = E.out5(clamp(tt / .12)), sc = lerp(2.6, 1, k) * (1 + .06 * Math.exp(-tt * 22) * Math.cos(tt * 40)), al = clamp(tt / .05);
  const ctx = R.ctx; ctx.save(); ctx.globalAlpha = al; ctx.translate(x, y); ctx.rotate(o.rot === undefined ? -.07 : o.rot); ctx.scale(sc, sc);
  const info = tag(R, s, 0, 0, { size: o.size || 120, bg: o.bg || C.red, fg: o.fg || '#fff', boil: true, seed: 12, r: 14, padX: (o.size || 120) * .34 }); ctx.restore(); return info; }
module.exports = { IMG, macWin, cursor, bubble, polaroid, film, liveTag, stopwatch, priceTag, weekGrid, laptop, repoCard, keycap, keyShape, toggle, searchBar, plugCable, confetti, speedLines, sparkleBurst, calendarPage, moon, stars, counterBoard, box3, bigStamp };
