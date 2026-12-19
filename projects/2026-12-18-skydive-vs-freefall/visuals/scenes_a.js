'use strict';
// scenes_a.js - Act 1: the jealousy (S01-S12). Times come from anim.A()/HIT()/LS(); nothing is hand-typed in seconds.
const L = require('./lib'), P = require('./props'), N = require('./anim');
const { C, E, clamp, lerp, remap, rng, noise1, paper, pieceRect, pieceCircle, piecePoly, pieceStar, txt, tag, tape } = L;
const { A, AE, HIT, LS, LE, bean, handheld, kick, camKF, paperBG, hills } = N;
const D2R = Math.PI / 180;
function cloud(R, x, y, s, col = C.white) { for (const [dx, dy, r] of [[-60, 10, 46], [-10, -22, 62], [50, -4, 52], [100, 18, 38], [20, 28, 56]]) pieceCircle(R, x + dx * s, y + dy * s, r * s, col, { shadow: .6, seed: 4, grainA: .1 }); }
function room(R, wall, o = {}) {
  paperBG(R, wall);
  R.layer(.55, () => { if (o.window !== false) { pieceRect(R, 880, 640, 300, 360, C.blueL, { r: 10, seed: 3 }); cloud(R, 880, 700, .6); pieceRect(R, 880, 640, 14, 360, C.cream, { r: 2, shadow: .4 }); pieceRect(R, 880, 640, 300, 14, C.cream, { r: 2, shadow: .4 }); } });
  R.layer(.8, () => { pieceRect(R, 540, 1900, 3200, 760, o.floor || C.wood, { r: 0, amp: 3, seed: 2 }); const ctx = R.ctx; ctx.strokeStyle = 'rgba(80,45,20,.22)'; ctx.lineWidth = 4; for (let i = -6; i < 14; i++) { ctx.beginPath(); ctx.moveTo(i * 220 - 400, 1560); ctx.lineTo(i * 330 - 900, 2300); ctx.stroke(); } pieceRect(R, 540, 1556, 3200, 34, L.darken(o.floor || C.wood, .2), { r: 0, amp: 1.5, shadow: .6 }); });
}
function rays(R, x, y, t, col = 'rgba(255,214,90,.55)') { const ctx = R.ctx; ctx.save(); ctx.translate(x, y); ctx.rotate(t * .25); ctx.fillStyle = col; for (let i = 0; i < 14; i++) { ctx.rotate(6.2832 / 14); ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(-46, -560); ctx.lineTo(46, -560); ctx.closePath(); ctx.fill(); } ctx.restore(); }
function parachute(R, x, y, r, bx, by) { const cols = [C.white, C.blue, C.white, C.coral, C.white, C.blue], n = cols.length; const ends = []; for (let i = 0; i < n; i++) { const a0 = Math.PI + i * Math.PI / n, a1 = Math.PI + (i + 1) * Math.PI / n, pts = [[0, 0], [Math.cos(a0) * r, Math.sin(a0) * r * .85], [Math.cos((a0 + a1) / 2) * r * 1.03, Math.sin((a0 + a1) / 2) * r * .88], [Math.cos(a1) * r, Math.sin(a1) * r * .85]]; piecePoly(R, x, y, pts, cols[i], { amp: 1.2, key: 'chute' + r + i, shadow: 1, seed: i + 2 }); ends.push([x + Math.cos(a0) * r, y + Math.sin(a0) * r * .85]); } ends.push([x + r, y]); const ctx = R.ctx; ctx.save(); ctx.strokeStyle = 'rgba(35,27,46,.7)'; ctx.lineWidth = 4; for (const e of ends) { ctx.beginPath(); ctx.moveTo(e[0], e[1] + 4); ctx.lineTo(bx, by); ctx.stroke(); } ctx.restore(); }
function cam1(R, o) { return o; }
const polaroidFlight = (R, t0, from, to, o) => { const u = clamp((R.t - t0) / .30); if (R.t < t0) return null; const k = E.out3(u), x = lerp(from[0], to[0], k), y = lerp(from[1], to[1], k) - Math.sin(u * Math.PI) * 190, rot = lerp(-.9, o.rot, k), sc = lerp(.55, 1, E.out2(u)); P.polaroid(R, x, y, 230, { rot, sc, tint: o.tint, accent: o.accent, flash: o.flash }); return u; };

module.exports = function (S) {
  // ---------- S01 hook: "OpenAI just shipped a feature I don't have."
  const tDont = A('l01', "don't", -2), tFeat = A('l01', 'feature');
  S.push({ id: 'S01', at: 0, cut: 'hard', capY: 1090,
    banners: [{ t0: LS('l01') + 1.5, t1: LE('l02') - .1, text: 'Launched Dec 14, 2026', src: 'OpenAI', bg: C.yellow }],
    events: [[0.0, 'impact', -3], [tDont, 'tick', -8], [tFeat, 'riser', -12]],
    cam: tl => { const u = E.io2(clamp(tl / 3)), k = kick(tl, tDont, 1, 7, 22); return { x: lerp(540, 600, u) - 30 * Math.abs(k), y: lerp(960, 930, u), z: lerp(1, 1.07, u) + .09 * Math.abs(k), rot: 0 }; },
    draw(R, tl) {
      room(R, '#F2E2BC'); R.layer(1, () => {
        rays(R, 770, 940, R.t); const bob = Math.sin(R.t * 3) * 10;
        P.box3(R, 770, 940 + bob, 330, 270, C.blue, '', { seed: 4 }); pieceRect(R, 770, 940 + bob, 56, 270, C.yellow, { r: 4, seed: 6 }); pieceRect(R, 770, 940 + bob - 24, 330, 52, C.blueD, { r: 8, seed: 3, shadow: .4 });
        pieceCircle(R, 745, 810 + bob, 36, C.yellow, { seed: 5, sx: 1.3, sy: .8, rot: -.4 }); pieceCircle(R, 800, 810 + bob, 36, C.yellow, { seed: 6, sx: 1.3, sy: .8, rot: .4 });
        pieceStar(R, 890, 810 + bob, 70, C.coral, { n: 12, inner: .74, rot: .3, seed: 3 }); txt(R, 'NEW', 890, 702 + bob, { size: 40, fill: '#fff', rot: .3 });
        tag(R, 'OPENAI', 770, 990 + bob, { size: 46, bg: C.white, rot: -.04, boil: true });
        const ha = { x: 0, y: 0 };
        const b = bean(R, { x: 290, y: 1790, sc: 1.3, look: { x: .9, y: -.5 }, armR: { a: 128 + 6 * Math.sin(R.t * 6), b: -12 }, armL: { a: 26, b: 14 }, emo: 'jealous', mute: false });
      });
      // hook title, already slammed at frame 0
      P.bigStamp(R, 'THEY HAVE IT.', 540, 500, { hit: -1, size: 92, rot: -.05 }); P.bigStamp(R, "I DON'T.", 560, 618, { hit: -.9, size: 104, rot: .04, bg: C.ink });
    } });

  // ---------- S02 "And I am not okay." (extreme close-up, shaking, a little rain cloud)
  const tNot = A('l02', 'not', -2), tOk = A('l02', 'okay');
  S.push({ id: 'S02', line: 'l02', cut: 'hard', capY: 1180,
    events: [[tNot, 'impact', -4], [tOk, 'sad', -6]],
    cam: tl => { const k = kick(tl, tNot - N.LS('l02') + .12, 1, 9, 30); return { x: 330 + 8 * k, y: 1440 + 6 * k, z: lerp(1.75, 2.0, E.io2(clamp(tl / 1.6))) + .12 * Math.abs(k), rot: .03 * k }; },
    draw(R, tl) {
      room(R, '#EBD9B0'); R.layer(1, () => {
        const rainA = E.out3(clamp((R.t - tOk) / .25)); if (rainA > 0) { const cx = 330, cy = 1060 + (1 - rainA) * -60; cloud(R, cx, cy, 1.2, C.greyL); const ctx = R.ctx; ctx.fillStyle = '#7EC8F5'; for (let i = 0; i < 9; i++) { const ph = (R.t * 1.6 + i * .37) % 1; ctx.globalAlpha = rainA * (1 - ph); ctx.beginPath(); ctx.ellipse(cx - 100 + i * 25 + (i % 2) * 9, cy + 60 + ph * 260, 5, 12, 0, 0, 6.2832); ctx.fill(); } ctx.globalAlpha = 1; }
        bean(R, { x: 330, y: 1790, sc: 1.3, look: { x: .6 * Math.sin(R.t * 9), y: .3 }, armL: { a: 30, b: 10 }, armR: { a: 20, b: 10 } });
      });
    } });

  // ---------- S03 "It's called Skydive."  (parachute + letters, crane down)
  const w3 = A('l03', 'Skydive'), w3e = AE('l03', 'Skydive');
  S.push({ id: 'S03', line: 'l03', cut: 'whip', capY: 800,
    banners: [{ t0: LS('l03') + .05, t1: LE('l03') + .1, text: 'ChatGPT for Mac', src: 'OpenAI · Dec 14', bg: C.white }],
    events: [[LS('l03') - .1, 'whoosh', -6], ...'SKYDIVE'.split('').map((c, i) => [w3 + i * (w3e - w3) / 8 - .03, 'pop', -9])],
    cam: tl => ({ x: 540, y: lerp(760, 960, E.out3(clamp(tl / 1.3))), z: lerp(1.12, 1, E.out2(clamp(tl / 1.3))), rot: lerp(-.05, 0, E.out2(clamp(tl / 1.3))) }),
    draw(R, tl) {
      paperBG(R, C.blue); hills(R, [{ y: 1500, col: C.blueD, amp: 60, seed: 3, depth: .5 }, { y: 1680, col: '#1d2f9c', amp: 40, seed: 5, depth: .8 }]);
      R.layer(.35, () => { cloud(R, 150, 400, 1.3, '#BFCBFF'); cloud(R, 900, 780, 1.1, '#BFCBFF'); cloud(R, 400, 1250, 1.0, '#BFCBFF'); });
      R.layer(1, () => {
        const word = 'SKYDIVE', n = word.length, ctx = R.ctx; let tw = 0; const FS = 150; const ws = [...word].map(c => L.measure(R, c, FS) + 8); tw = ws.reduce((a, b) => a + b, 0); let x = 540 - tw / 2;
        [...word].forEach((c, i) => { const t0 = w3 + i * (w3e - w3) / 8 - .03, u = clamp((R.t - t0) / .22); if (u > 0) { const k = E.back(u, 2.6), dy = (1 - E.out3(u)) * -520; tag(R, c, x + ws[i] / 2, 590 + dy + Math.sin(R.t * 3 + i) * 5, { size: FS, bg: i % 2 ? C.white : C.yellow, rot: ((i * 37) % 7 - 3) * .03 * (1 - u * .5), sc: lerp(.6, 1, k), padX: 20, padY: 6, seed: i + 3 }); } x += ws[i]; });
        const px = 540 + Math.sin(R.t * 1.8) * 40, py = 1230; parachute(R, px, py - 230, 220, px, py + 20);
        bean(R, { x: px, y: py + 270, sc: .62, look: { x: 0, y: -.8 }, acc: { goggles: true }, armL: { a: 150, b: 0 }, armR: { a: 150, b: 0 }, lean: Math.sin(R.t * 1.8) * 5, emo: 'awe' });
      });
    } });

  // ---------- S04 "I take screenshots. One. At. A. Time."
  const shots = [['l04', 'screenshots'], ['l04', 'One'], ['l04', 'At'], ['l04', 'A'], ['l04', 'Time']].map(([l, w]) => A(l, w, -2));
  S.push({ id: 'S04', line: 'l04', cut: 'hard', capY: 1060,
    banners: [{ t0: LS('l04') + .1, t1: LE('l04') + .05, text: "Claude's way: screenshots", src: 'Anthropic docs', bg: C.white }],
    events: shots.map(t => [t, 'shutter', -4]).concat([[shots[4] + .25, 'sad', -6]]),
    cam: tl => { const h = handheld(R_t(tl), 1.6); return { x: 540 + h.x, y: 960 + h.y, z: lerp(1.02, 1.12, E.io2(clamp(tl / 2.5))), rot: h.rot }; },
    draw(R, tl) {
      room(R, '#EADBB6', { window: false }); R.layer(1, () => {
        pieceRect(R, 560, 1640, 1500, 110, C.woodD, { r: 12, seed: 7 }); pieceRect(R, 560, 1615, 1500, 40, C.wood, { r: 6, seed: 8, shadow: .4 });
        const stackX = 800, stackY = 1500; let last = 0;
        shots.forEach((t0, i) => { const u = polaroidFlight(R, t0, [390, 1420], [stackX + (i % 2 ? 20 : -12), stackY - i * 15], { rot: (i % 3 - 1) * .12, tint: [C.blueL, C.mintL, C.yellow][i % 3], accent: [C.blue, C.coral, C.green][i % 3], flash: R.t - t0 < .06 ? .8 : 0 }); });
        const sad = E.io2(clamp((R.t - shots[4]) / .5)), b = bean(R, { x: 330, y: 1790 + sad * 8, sc: 1.2, squash: 1 - .1 * sad, lean: -6 * sad, look: { x: .2, y: .1 }, armR: { a: 95, b: 28 }, armL: { a: 30, b: 10 }, emo: 'smug_sad' });
        pieceRect(R, b.R[0] + 28, b.R[1] - 8, 108, 74, C.ink, { r: 12, seed: 3 }); pieceCircle(R, b.R[0] + 30, b.R[1] - 8, 26, C.greyL, { seed: 4, shadow: .3 }); pieceCircle(R, b.R[0] + 30, b.R[1] - 8, 12, C.blue, { shadow: 0 });
        for (let i = 0; i < 5; i++) { const t0 = shots[i]; if (R.t > t0 && R.t < t0 + .12) { R.ctx.fillStyle = `rgba(255,255,255,${.42 * (1 - (R.t - t0) / .12)})`; R.ctx.fillRect(-300, -300, 2000, 3000); } }
      });
    } });

  // ---------- S05 "Skydive watches your screen as live video."  (dolly along a film strip, LIVE tag, watching eye)
  const tWatch = A('l05', 'watches', -2), tLive = A('l05', 'live', -2), tVideo = A('l05', 'video', -2);
  S.push({ id: 'S05', line: 'l05', cut: 'whip', capY: 1110,
    banners: [{ t0: LS('l05') + .1, t1: LE('l05') + .1, text: 'One live feed of your whole screen', src: 'OpenAI', bg: C.white }],
    events: [[LS('l05') - .1, 'whoosh', -6], [tWatch, 'pop', -6], [tLive, 'impact', -5], [tVideo, 'swoosh', -8]],
    cam: tl => ({ x: lerp(300, 820, E.io2(clamp(tl / 2.6))), y: 930, z: 1.04, rot: lerp(-.04, .04, E.io2(clamp(tl / 2.6))) }),
    draw(R, tl) {
      paperBG(R, C.blueD); R.layer(.5, () => { for (let i = 0; i < 7; i++) pieceCircle(R, 100 + i * 330, 520 + (i % 3) * 300, 150 + (i % 2) * 40, i % 2 ? '#2d47d6' : '#3550e6', { shadow: .4, seed: i }); });
      R.layer(1, () => {
        const speed = R.t < tVideo ? 120 : 650; P.film(R, 560, 1130, 2600, 220, R.t - LS('l05'), { rot: -.07, speed });
        const winY = 780; P.macWin(R, 600, winY, 640, 430, { accent: C.blue, hi: 2, rows: 6, title: 'YOUR SCREEN' });
        const eu = E.back(clamp((R.t - tWatch) / .25)); if (eu > 0) { const ex = 280, ey = 600; R.ctx.save(); R.ctx.translate(ex, ey); R.ctx.scale(eu, eu); pieceCircle(R, 0, 0, 92, C.white, { seed: 4, sx: 1.25, sy: .9 }); R.ctx.fillStyle = C.ink; const px = Math.sin(R.t * 3) * 30, py = Math.cos(R.t * 2) * 12; R.ctx.beginPath(); R.ctx.arc(px + 16, py, 40, 0, 6.2832); R.ctx.fill(); R.ctx.fillStyle = '#fff'; R.ctx.beginPath(); R.ctx.arc(px + 4, py - 14, 11, 0, 6.2832); R.ctx.fill(); R.ctx.restore(); }
        const lu = E.back(clamp((R.t - tLive) / .2), 2.4); if (lu > 0) P.liveTag(R, 880, 560, { sc: lu * 1.15 });
        P.cursor(R, 600 + Math.sin(R.t * 2.4) * 120, winY - 10 + Math.cos(R.t * 3.1) * 70, { sc: .9 });
        const cx = N.TL ? 0 : 0; const lag = (t) => lerp(300, 820, E.io2(clamp((t - LS('l05') + .12) / 2.6)));
        bean(R, { x: lag(R.t - .15) - 60, y: 1790, sc: 1.2, acc: { goggles: true }, look: { x: .8, y: -.5 }, armR: { a: 100, b: 20 }, armL: { a: 24, b: 10 }, vx: (lag(R.t) - lag(R.t - .04)) / .04, emo: 'awe' });
      });
    } });
  function R_t(tl) { return tl; }

  // ---------- S06 "You talk. It clicks."
  const tTalk = A('l06', 'talk', -2), tClicks = A('l06', 'clicks', -2);
  S.push({ id: 'S06', line: 'l06', cut: 'hard', capY: 1140,
    events: [[tTalk, 'pop', -6], [tClicks, 'click', -3]],
    cam: tl => { const k = kick(tl, tClicks - LS('l06') + .12, 1, 10, 30); return { x: 540, y: 960, z: lerp(1.0, 1.1, E.out2(clamp(tl / 1.2))) + .04 * Math.abs(k), rot: 0 }; },
    draw(R, tl) {
      paperBG(R, C.yellow); R.layer(.5, () => { for (let i = 0; i < 6; i++) pieceCircle(R, 140 + i * 200, 300 + (i % 3) * 420, 70 + (i % 2) * 24, '#FFD96A', { shadow: .3, seed: i }); });
      R.layer(1, () => {
        const clickU = clamp((R.t - tClicks) / .5), cu = E.io3(clamp((R.t - (tClicks - .4)) / .4)); P.macWin(R, 650, 800, 600, 420, { accent: C.blue, hi: R.t > tClicks ? 2 : -1, rows: 5, title: 'NOTES' });
        const bu = E.back(clamp((R.t - tTalk) / .2)); if (bu > 0) P.bubble(R, 330, 620, 400, 100, 'open my notes', { sc: bu, tail: -.4, size: 42, rot: -.04 });
        P.cursor(R, lerp(1000, 640, cu), lerp(1200, 820, cu), { click: R.t > tClicks ? clickU : undefined, press: R.t > tClicks && R.t < tClicks + .1 ? 1 : 0 });
        const talking = R.t > tTalk - .05 && R.t < tClicks; bean(R, { x: 300, y: 1790, sc: 1.25, look: { x: .7, y: -.3 }, armR: { a: talking ? 100 + 20 * Math.sin(R.t * 14) : 40, b: 10 }, armL: { a: 22, b: 8 }, emo: 'awe' });
      });
    } });

  // ---------- S07 "OpenAI says it's over ten times faster."  (race + 10x slam)
  const tTen = A('l07', 'ten', -2);
  S.push({ id: 'S07', line: 'l07', cut: 'whip', capY: 1150,
    banners: [{ t0: LS('l07') + .4, t1: LE('l07') + .1, text: '17x faster reaction time', src: 'OpenAI · Default tier', bg: C.white }],
    events: [[LS('l07') - .1, 'whoosh', -6], [tTen, 'impact', -2], [tTen + .02, 'riser', -10]],
    cam: tl => { const k = kick(tl, tTen - LS('l07') + .12, 1, 8, 26); return { x: 540 + 22 * k, y: 960 + 14 * k, z: lerp(1.0, 1.08, E.out2(clamp(tl / 2.4))) + .06 * Math.abs(k), rot: .02 * k }; },
    draw(R, tl) {
      paperBG(R, C.blue); R.layer(.6, () => { P.speedLines(R, 540, 880, { col: 'rgba(255,255,255,.28)', r0: 420 }); });
      R.layer(1, () => {
        const u = clamp((R.t - tTen) / 1.2), rx = lerp(160, 1400, E.in3(clamp((R.t - tTen + .1) / .7)));
        pieceRect(R, 540, 1000, 1400, 160, '#2740C9', { r: 0, seed: 3, shadow: .6 }); pieceRect(R, 540, 700, 1400, 160, '#2740C9', { r: 0, seed: 4, shadow: .6 });
        const sn = lerp(160, 360, E.lin(clamp((R.t - LS('l07')) / 2.6))); R.ctx.save(); R.ctx.translate(sn, 1000); piecePoly(R, 0, 10, [[-70, 40], [60, 40], [60, -20], [10, -70], [-40, -40], [-70, -10]], C.greyL, { key: 'snail', seed: 3 }); pieceCircle(R, 10, -10, 44, C.kraft, { seed: 5 }); R.ctx.restore(); tag(R, 'SCREENSHOTS', sn + 20, 930, { size: 34, bg: C.white, rot: -.03, font: 'Brico' });
        R.ctx.save(); R.ctx.translate(rx, 700); piecePoly(R, 0, 0, [[-90, 0], [40, -46], [110, 0], [40, 46]], C.coral, { key: 'rocket', seed: 2 }); piecePoly(R, -118, 0, [[0, 0], [-60 - 30 * Math.sin(R.t * 40), -18], [-60 - 20 * Math.cos(R.t * 33), 18]], C.yellow, { key: 'flame' + (Math.floor(R.t * 30) % 3), amp: .6, shadow: 0 }); R.ctx.restore(); tag(R, 'LIVE VIDEO', rx - 10, 620, { size: 34, bg: C.yellow, rot: .03, font: 'Brico' });
        const big = P.bigStamp(R, '10x', 540, 860, { hit: tTen, size: 330, rot: -.06, bg: C.yellow, fg: C.ink });
        bean(R, { x: 840, y: 1790, sc: 1.2, look: { x: -.7, y: -.5 }, armL: { a: 120, b: 10 }, armR: { a: 28, b: 8 }, emo: 'awe' });
      });
    } });

  // ---------- S08 "Their own test: eleven minutes, down to two."
  const tEl = A('l08', 'eleven', -2), tTwo = A('l08', 'two', -2);
  S.push({ id: 'S08', line: 'l08', cut: 'hard', capY: 1130,
    banners: [{ t0: LS('l08') + .1, t1: LE('l08') + .1, text: "OpenAI's own test", src: 'Via TheStreet', bg: C.white }],
    events: [[tEl, 'tick', -4], [tTwo, 'ding', -3]],
    cam: tl => ({ x: 540, y: 960, z: lerp(1.0, 1.08, E.io2(clamp(tl / 2.6))), rot: 0 }),
    draw(R, tl) {
      paperBG(R, '#F6E7B8'); R.layer(.5, () => { for (let i = 0; i < 5; i++) pieceCircle(R, 100 + i * 250, 450 + (i % 2) * 520, 120, '#F0DCA0', { shadow: .3, seed: i + 3 }); });
      R.layer(1, () => {
        const a = E.io3(clamp((R.t - tEl) / (tTwo - tEl - .1))), b = E.out3(clamp((R.t - tTwo) / .6));
        P.stopwatch(R, 330, 770, 190, { sec: 11 * a, total: 12, col: C.grey, label: R.t < tEl ? '' : `${String(Math.floor(11 * a)).padStart(2, '0')}:00`, sc: 1 - .06 * b });
        txt(R, 'BEFORE', 330, 1010, { size: 40, font: 'Brico', fill: C.grey });
        P.stopwatch(R, 760, 770, 165, { sec: 2 * b, total: 12, col: C.blue, label: R.t < tTwo ? '' : `0${Math.min(2, Math.floor(2 * b + .01))}:00`, sc: 1 + .1 * Math.sin(b * 3.14) });
        txt(R, 'SKYDIVE', 760, 1010, { size: 40, font: 'Brico', fill: C.blue });
        if (R.t > tTwo + .15) { R.ctx.save(); R.ctx.strokeStyle = C.red; R.ctx.lineWidth = 16; R.ctx.lineCap = 'round'; const u = E.out3(clamp((R.t - tTwo - .15) / .18)); R.ctx.beginPath(); R.ctx.moveTo(180, 620); R.ctx.lineTo(lerp(180, 480, u), lerp(620, 930, u)); R.ctx.stroke(); R.ctx.restore(); }
        P.sparkleBurst(R, tTwo, 760, 770, { r: 220 });
        bean(R, { x: 540, y: 1800, sc: 1.15, look: { x: 0, y: -.4 }, armR: { a: 60, b: 20 }, armL: { a: 60, b: 20 }, emo: 'awe' });
      });
    } });
};
