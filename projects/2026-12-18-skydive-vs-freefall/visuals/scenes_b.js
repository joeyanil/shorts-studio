'use strict';
// scenes_b.js - Acts 2 and 3: the catch (S09-S12), the twist (S13-S17), the free alternative and the call to action (S18-S24).
const L = require('./lib'), P = require('./props'), N = require('./anim');
const { C, E, clamp, lerp, remap, rng, paper, pieceRect, pieceCircle, piecePoly, pieceStar, txt, tag, tape } = L;
const { A, AE, HIT, LS, LE, bean, handheld, kick, paperBG, hills } = N;
function cloud(R, x, y, s, col = C.white) { for (const [dx, dy, r] of [[-60, 10, 46], [-10, -22, 62], [50, -4, 52], [100, 18, 38], [20, 28, 56]]) pieceCircle(R, x + dx * s, y + dy * s, r * s, col, { shadow: .6, seed: 4, grainA: .1 }); }
function roomBG(R, wall) { paperBG(R, wall); R.layer(.8, () => { pieceRect(R, 540, 1900, 3200, 760, C.wood, { r: 0, amp: 3, seed: 2 }); pieceRect(R, 540, 1556, 3200, 34, L.darken(C.wood, .2), { r: 0, amp: 1.5, shadow: .6 }); const ctx = R.ctx; ctx.strokeStyle = 'rgba(80,45,20,.22)'; ctx.lineWidth = 4; for (let i = -6; i < 14; i++) { ctx.beginPath(); ctx.moveTo(i * 220 - 400, 1560); ctx.lineTo(i * 330 - 900, 2300); ctx.stroke(); } }); }
function rays(R, x, y, t, col = 'rgba(255,214,90,.55)') { const ctx = R.ctx; ctx.save(); ctx.translate(x, y); ctx.rotate(t * .25); ctx.fillStyle = col; for (let i = 0; i < 14; i++) { ctx.rotate(6.2832 / 14); ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(-46, -560); ctx.lineTo(46, -560); ctx.closePath(); ctx.fill(); } ctx.restore(); }
function blob(R, y, col, seed) { hills(R, [{ y, col, amp: 50, seed, depth: .55 }]); }
const nowAfter = (R, t0) => clamp((R.t - t0) / .22);

module.exports = function (S) {
  // ---------- S09 "Honestly? That's incredible."
  const tInc = A('l09', 'incredible', -2), tHon = A('l09', 'Honestly');
  S.push({ id: 'S09', line: 'l09', cut: 'hard', capY: 1060,
    banners: [{ t0: LS('l09') + .15, t1: LE('l09') + .15, text: 'Built on GPT-6 advances', src: 'OpenAI', bg: C.white }],
    events: [[tHon + .05, 'tick', -10], [tInc, 'sparkle', -5], [tInc + .02, 'confetti', -9]],
    cam: tl => ({ x: 540 + Math.sin(tl * 1.4) * 50, y: 960, z: lerp(1.0, 1.1, E.io2(clamp(tl / 1.9))), rot: Math.sin(tl * 1.1) * .035 }),
    draw(R, tl) {
      paperBG(R, '#CFF0E0'); blob(R, 1500, '#A8DEC6', 4);
      R.layer(.7, () => { const ctx = R.ctx; ctx.save(); ctx.fillStyle = 'rgba(255,255,255,.35)'; ctx.beginPath(); ctx.moveTo(540, -100); ctx.lineTo(60, 1800); ctx.lineTo(1020, 1800); ctx.closePath(); ctx.fill(); ctx.restore(); });
      R.layer(1, () => {
        const cl = clamp((R.t - tHon) / (tInc - tHon)), clap = R.t > tHon && R.t < tInc + .5, ph = Math.sin(R.t * 22);
        piecePoly(R, 830, 1560, [[-60, -170], [60, -170], [50, -80], [18, -50], [18, 0], [60, 20], [60, 60], [-60, 60], [-60, 20], [-18, 0], [-18, -50], [-50, -80]], C.yellow, { key: 'trophy', seed: 3, shadow: 1.2 }); tag(R, 'SKYDIVE', 830, 1640, { size: 30, bg: C.white, font: 'Brico', rot: .02 });
        bean(R, { x: 400, y: 1800, sc: 1.4, look: { x: .5, y: -.4 }, armL: { a: clap ? 62 + 8 * ph : 40, b: clap ? -55 : 10 }, armR: { a: clap ? 62 + 8 * ph : 40, b: clap ? -55 : 10 }, squash: 1 + .03 * Math.max(0, Math.sin(R.t * 22)) * (clap ? 1 : 0), emo: 'impressed' });
        P.confetti(R, tInc, 540, 900, { n: 60, v: 900, seed: 5 });
      });
    } });

  // ---------- S10 "Competition is great. I hate it."  (one hand claps, the other tears a Skydive flyer)
  const tGreat = A('l10', 'great'), tHate = A('l10', 'hate', -2);
  S.push({ id: 'S10', line: 'l10', cut: 'hard', capY: 1060,
    events: [[tGreat, 'clap', -8], [tHate, 'rip', -4]],
    cam: tl => ({ x: 540, y: 960, z: 1.08 + .03 * Math.sin(tl * 3), rot: lerp(-.05, .04, E.io2(clamp(tl / 2.1))) }),
    draw(R, tl) {
      paperBG(R, '#F8C8D4'); blob(R, 1480, '#F1A9BD', 6);
      R.layer(.6, () => { for (let i = 0; i < 6; i++) pieceStar(R, 120 + i * 190, 400 + (i % 3) * 330, 40, '#FFE2EA', { shadow: .2, seed: i, n: 4, inner: .4 }); });
      R.layer(1, () => {
        const rip = clamp((R.t - tHate) / .9), clapping = R.t < tHate, ph = Math.sin(R.t * 18);
        const b = bean(R, { x: 540, y: 1800, sc: 1.4, look: { x: .8, y: -.2 }, armL: { a: clapping ? 80 + 10 * ph : 70, b: clapping ? -48 : -30 }, armR: { a: 80, b: -40 }, emo: R.t < tHate - .5 ? undefined : 'jealous' });
        const hx = b.R[0], hy = b.R[1] - 40, ctx = R.ctx;
        for (const sd of [-1, 1]) { ctx.save(); ctx.translate(hx + sd * 40 * E.out3(rip) , hy + (rip > 0 ? E.in2(rip) * 340 * sd * sd * (sd > 0 ? 1 : .8) : 0)); ctx.rotate(sd * rip * 1.4); ctx.beginPath(); ctx.rect(sd < 0 ? -80 : 0, -90, 80, 180); ctx.clip(); paper(R, L.roughRect(160, 180, 6, 2, 9), C.blue, { shadow: .8 }); txt(R, 'SKY', 0, -30, { size: 40, fill: '#fff' }); txt(R, 'DIVE', 0, 22, { size: 40, fill: '#fff' }); ctx.restore(); }
      });
    } });

  // ---------- S11 "But it costs a hundred dollars a month."
  const tHun = A('l11', 'hundred', -2), tMon = A('l11', 'month');
  S.push({ id: 'S11', line: 'l11', cut: 'hard', capY: 1180,
    banners: [{ t0: LS('l11') + .2, t1: LE('l11') + .1, text: 'ChatGPT Pro 100 plan', src: 'OpenAI', bg: C.white }],
    events: [[tHun, 'impact', -3], [tMon, 'coins', -8]],
    cam: tl => ({ x: 540, y: lerp(1180, 960, E.out3(clamp(tl / 1.2))), z: lerp(1.5, 1.0, E.out3(clamp(tl / 1.2))), rot: 0 }),
    draw(R, tl) {
      paperBG(R, '#1B2050'); blob(R, 1560, '#262C70', 2);
      R.layer(.4, () => { for (let i = 0; i < 20; i++) pieceStar(R, (i * 137) % 1100, (i * 251) % 1900, 12 + (i % 3) * 6, 'rgba(255,255,255,.5)', { shadow: 0, grain: false, edge: false, n: 4, inner: .4, seed: i }); });
      R.layer(1, () => {
        const sw = .22 * Math.sin((R.t - tHun) * 4.5) * Math.exp(-(R.t - tHun) * .9), land = E.back(clamp((R.t - tHun + .05) / .22), 2.4);
        P.priceTag(R, 540, 800 + (1 - land) * -700, { main: '$100', sub: '/ MONTH', swing: R.t > tHun ? sw : 0, sc: lerp(.7, 1.1, land) });
        P.confetti(R, tMon, 540, 820, { n: 26, v: 800, seed: 9, life: 1.3 });
        bean(R, { x: 540, y: 1800, sc: 1.25, look: { x: 0, y: -.7 }, armL: { a: 20, b: 10 }, armR: { a: 20, b: 10 }, emo: 'deadpan' });
      });
    } });

  // ---------- S12 "Mac only. About five hours a week. And not on the twenty dollar plan."   (crab-track across three props)
  const tAbout = A('l12', 'About'), tFive = A('l12', 'five', -2), tAnd = A('l12', 'And'), tTwenty = A('l12', 'twenty', -2);
  const camS12 = L.kf([[0, 540], [tAbout - LS('l12') + .12 - .3, 540], [tAbout - LS('l12') + .12 + .05, 1620], [tAnd - LS('l12') + .12 - .3, 1620], [tAnd - LS('l12') + .12 + .05, 2700]], E.io3);
  S.push({ id: 'S12', line: 'l12', cut: 'hard', capY: 1170,
    banners: [{ t0: LS('l12') + .1, t1: tAbout - .1, text: "Mac only. Windows 'soon'", src: 'OpenAI', bg: C.white }, { t0: tAbout + .2, t1: tAnd - .15, text: 'About 5 hours a week on Pro 100', src: 'Computerworld', bg: C.white }, { t0: tAnd + .1, t1: LE('l12') + .15, text: 'Plus ($20) is not included', src: 'OpenAI plans', bg: C.white }],
    events: [[tAnd + .3, 'riser', -9], [tAbout - .35, 'swoosh', -8], [tFive, 'tick', -6], [tFive + .12, 'tick', -6], [tFive + .24, 'tick', -6], [tFive + .36, 'tick', -6], [tFive + .48, 'tick', -6], [tAnd - .35, 'swoosh', -8], [tTwenty, 'impact', -3]],
    cam: tl => ({ x: camS12(tl), y: 960, z: 1.04, rot: .018 * Math.sin(tl * 1.7) }),
    draw(R, tl) {
      paperBG(R, '#D5DBEA'); hills(R, [{ y: 1480, col: '#B9C3DB', amp: 40, seed: 1, depth: .35, fq: .002 }, { y: 1640, col: '#9AA6C6', amp: 30, seed: 2, depth: .7, fq: .003 }], -300, 4200);
      R.layer(1, () => {
        P.laptop(R, 540, 780, 560, { screen: C.navy2, content: (ctx, w, h) => { ctx.fillStyle = C.blueL; ctx.fillRect(0, 0, w, 50); txt(R, 'MAC ONLY', w / 2, h / 2 + 10, { size: 70, fill: '#fff' }); } });
        tag(R, "WINDOWS: 'SOON'", 540, 1050, { size: 40, bg: C.greyL, rot: -.03, font: 'Brico' });
        const filled = Math.min(5, Math.floor(clamp((R.t - tFive) / .55) * 5.999)); P.weekGrid(R, 1620, 830, { filled: R.t > tFive ? filled : 0, label: R.t > tFive ? '5 OF 168 HOURS' : '168 HOURS IN A WEEK', sc: .98 });
        P.priceTag(R, 2700, 830, { main: '$20', sub: 'PLUS / MONTH', bg: C.greyL, swing: .1 * Math.sin(R.t * 3) });
        P.bigStamp(R, 'NOT INCLUDED', 2700, 950, { hit: tTwenty, size: 70, rot: -.14, bg: C.red });
        const bx = camS12(tl) - 30 + 0, lagX = (tt) => camS12(tt - .2); bean(R, { x: lagX(tl) - 220, y: 1800, sc: 1.2, look: { x: .3, y: -.2 }, armL: { a: 22, b: 10 }, armR: { a: 22, b: 10 }, vx: (camS12(tl) - camS12(tl - .04)) / .04, emo: 'deadpan' });
      });
    } });

  // ---------- S13 "So within hours, one developer chose chaos."  (whip to night; calendar flips 14 -> 15)
  const tChaos = A('l14', 'chaos', -2), tHours = A('l14', 'hours');
  S.push({ id: 'S13', line: 'l14', cut: 'whip', capY: 1190,
    banners: [{ t0: LS('l14') + .35, t1: LE('l14') + .1, text: 'First commit: Dec 15, 00:03 UTC', src: 'GitHub API', bg: C.yellow }],
    events: [[LS('l14') - .1, 'whoosh', -6], [tHours, 'tick', -8], [tChaos, 'boom', -4]],
    cam: tl => ({ x: 540, y: lerp(1180, 930, E.out3(clamp(tl / 2.2))), z: lerp(1.25, 1.0, E.out3(clamp(tl / 2.2))), rot: 0 }),
    draw(R, tl) {
      paperBG(R, '#12163A'); blob(R, 1560, '#1B2060', 8);
      R.layer(.3, () => { P.stars(R, 40, 5, 0, 1080, 40, 1100); P.moon(R, 880, 560, 120); });
      R.layer(1, () => {
        const flip = E.io3(clamp((R.t - (tHours - .3)) / .35)); P.calendarPage(R, 240, 760, 250, flip < .5 ? '14' : '15', 'DEC', { rot: -.06, sc: 1 });
        const ctx = R.ctx; P.laptop(R, 620, 1010, 460, { screen: '#0B0E24', content: (c, w, h) => { c.fillStyle = C.mint; for (let i = 0; i < 6; i++) c.fillRect(30, 40 + i * 44, (60 + ((i * 97 + Math.floor(R.t * 6) * 31) % 260)), 14); } });
        pieceCircle(R, 620, 800, 62, '#E9B58B', { seed: 3 }); piecePoly(R, 620, 890, [[-110, 60], [-80, -50], [80, -50], [110, 60]], '#2F3A7A', { key: 'hoodie', seed: 2 }); pieceCircle(R, 620, 770, 70, '#2F3A7A', { sy: .6, seed: 4, shadow: .3 });
        for (const sd of [-1, 1]) pieceCircle(R, 620 + sd * 80, 1000 + Math.sin(R.t * 22 + sd) * 8, 20, '#E9B58B', { seed: 5, shadow: .4 });
        pieceRect(R, 900, 1060, 64, 76, C.white, { r: 10, seed: 3 }); for (let i = 0; i < 3; i++) { ctx.save(); ctx.globalAlpha = .6 * (1 - ((R.t * .8 + i / 3) % 1)); pieceCircle(R, 900 + Math.sin(R.t * 3 + i) * 8, 1000 - ((R.t * .8 + i / 3) % 1) * 90, 12, '#fff', { shadow: 0, grain: false, edge: false }); ctx.restore(); }
        if (R.t > tChaos) { for (let i = 0; i < 6; i++) { const u = clamp((R.t - tChaos) / .35), fx = 470 + i * 55, k = E.out3(u) * (1 + .25 * Math.sin(R.t * 20 + i)); piecePoly(R, fx, 880, [[-30, 0], [0, -150 * k - (i % 2) * 40], [30, 0]], [C.coral, C.yellow][i % 2], { amp: 1.5, key: 'flame' + (i % 2) + Math.floor(k * 10), shadow: 0, seed: i }); } P.confetti(R, tChaos, 620, 900, { n: 50, v: 900, seed: 7 }); }
        bean(R, { x: 250, y: 1800, sc: 1.15, flip: 1, look: { x: .8, y: -.3 }, armL: { a: 20, b: 10 }, armR: { a: 85, b: 30 }, emo: 'gasp' });
        pieceRect(R, 440, 1640, 110, 130, C.red, { r: 8, seed: 4 }); for (let i = 0; i < 4; i++) pieceCircle(R, 410 + i * 24, 1565 + (i % 2) * 10, 26, C.cream, { seed: i, shadow: .4 });
      });
    } });

  // ---------- S14 "Walid Boulanouar built Freefall."  (real README card + marker circle)
  const tFF = A('l15', 'Freefall', -2), tWalid = A('l15', 'Walid');
  S.push({ id: 'S14', line: 'l15', cut: 'hard', capY: 1180,
    banners: [{ t0: LS('l15') + .1, t1: LE('l15') + .1, text: 'Open source · MIT license', src: 'GitHub', bg: C.white }],
    events: [[tWalid, 'pop', -6], [tFF, 'marker', -8], [tFF + .5, 'ding', -10]],
    cam: tl => ({ x: lerp(500, 560, E.io2(clamp(tl / 2))), y: 900, z: lerp(1.0, 1.14, E.io2(clamp(tl / 2))), rot: lerp(-.015, .015, E.io2(clamp(tl / 2))) }),
    draw(R, tl) {
      paperBG(R, '#FF9B73'); hills(R, [{ y: 1420, col: '#FF8456', amp: 50, seed: 3, depth: .45 }, { y: 1640, col: '#F06A3A', amp: 36, seed: 4, depth: .8 }]);
      R.layer(1, () => {
        const pop = E.back(clamp((R.t - tWalid + .15) / .3)); P.repoCard(R, P.IMG.hero, 540, 760, 860, { rot: -.025, sc: lerp(.6, 1, pop), circle: { x: .175, y: .72, rx: .16, ry: .105, p: (R.t - tFF) / .55, col: C.red } });
        P.bigStamp(R, 'MIT', 900, 1010, { hit: tFF + .3, size: 70, rot: .2, bg: C.yellow, fg: C.ink });
        bean(R, { x: 250, y: 1800, sc: 1.2, look: { x: .3, y: -.8 }, armR: { a: 120, b: -20 }, armL: { a: 24, b: 10 }, emo: 'awe' });
      });
    } });

  // ---------- S15 "First version: about thirty minutes, he says."  (stopwatch 30:00, then the honest caveat stamp)
  const tThirty = A('l16', 'thirty', -2), tSays = A('l16', 'says', -2);
  S.push({ id: 'S15', line: 'l16', cut: 'hard', capY: 1180,
    banners: [{ t0: LS('l16') + .1, t1: tSays + .1, text: 'First version only', src: 'His own claim', bg: C.white }, { t0: tSays + .55, t1: LE('l16') + .3, text: '50+ commits in 3 days since', src: 'GitHub', bg: C.yellow }],
    events: [[tThirty, 'tick', -5], [tThirty + .1, 'riser', -10], [tSays, 'impact', -4]],
    cam: tl => ({ x: 540, y: 960, z: lerp(1.0, 1.1, E.io2(clamp(tl / 2.5))), rot: 0 }),
    draw(R, tl) {
      paperBG(R, '#F7E9C8'); blob(R, 1500, '#EBD7A4', 3);
      R.layer(1, () => {
        const u = E.io3(clamp((R.t - tThirty + .1) / (tSays - tThirty - .05))); P.stopwatch(R, 540, 790, 260, { sec: 30 * u, total: 30, col: C.coral, label: R.t < tThirty - .1 ? '' : `${String(Math.floor(30 * u)).padStart(2, '0')}:00`, sc: 1 + .06 * Math.sin(u * 3.14) });
        P.bigStamp(R, 'HE SAYS', 640, 1020, { hit: tSays, size: 96, rot: -.09, bg: C.ink, fg: C.yellow });
        bean(R, { x: 230, y: 1800, sc: 1.2, look: { x: .5, y: -.5 }, armR: { a: 110, b: 20 }, armL: { a: 24, b: 10 }, emo: R.t > tSays ? 'smug_sad' : 'awe' });
      });
    } });

  // ---------- S16 "He used Skydive. And a model from my own family."  (crab: Skydive helps | family photo)
  const tAndF = A('l17', 'And'), tFam = A('l17', 'family', -2), tUsed = A('l17', 'used');
  const camS16 = L.kf([[0, 540], [tAndF - LS('l17') + .12 - .3, 540], [tAndF - LS('l17') + .12 + .05, 1620]], E.io3);
  S.push({ id: 'S16', line: 'l17', cut: 'whip', capY: 1180,
    banners: [{ t0: LS('l17') + .1, t1: tAndF - .1, text: 'He says GPT-6.3 Astra helped too', src: 'Notebookcheck', bg: C.white }, { t0: tAndF + .1, t1: LE('l17') + .1, text: 'Claude Fable 5.2', src: 'Named by the developer', bg: C.yellow }],
    events: [[LS('l17') - .1, 'whoosh', -6], [tUsed, 'pop', -8], [tAndF - .35, 'swoosh', -8], [tFam, 'sad', -6]],
    cam: tl => ({ x: camS16(tl), y: 960, z: 1.03, rot: .015 * Math.sin(tl * 1.5) }),
    draw(R, tl) {
      paperBG(R, '#9FB2FF'); hills(R, [{ y: 1480, col: '#7F95F5', amp: 40, seed: 1, depth: .4, fq: .002 }, { y: 1650, col: '#5F78EC', amp: 30, seed: 2, depth: .75 }], -300, 3200);
      R.layer(1, () => {
        const gu = E.back(clamp((R.t - tUsed + .1) / .3)); P.box3(R, 380, 800, 330, 300, C.blue, 'SKY', { size: 64, sc: gu, seed: 6 }); txt(R, 'DIVE', 380, 860, { size: 64, fill: '#fff' });
        const wx = lerp(380, 700, E.io2(clamp((R.t - tUsed) / .7))), wr = Math.sin(R.t * 8) * .15; piecePoly(R, wx, 800, [[-10, -60], [10, -60], [10, 20], [30, 40], [30, 70], [-30, 70], [-30, 40], [-10, 20]], C.greyL, { rot: .8 + wr, key: 'wrench', shadow: 1 }); pieceCircle(R, 780, 880, 56, '#E9B58B', { seed: 3 }); piecePoly(R, 780, 980, [[-90, 50], [-60, -40], [60, -40], [90, 50]], '#2F3A7A', { key: 'hoodie2', seed: 5 });
        const fx = 1620; pieceRect(R, fx, 800, 600, 520, C.kraftD, { r: 14, seed: 3 }); pieceRect(R, fx, 800, 520, 440, '#F7E9C8', { r: 8, seed: 4, shadow: 0 });
        bean(R, { x: fx - 120, y: 1010, sc: .72, e: L.mix ? require('./bean').EMO.impressed : undefined, look: { x: 0, y: 0 }, mute: true, armL: { a: 20, b: 8 }, armR: { a: 20, b: 8 } });
        bean(R, { x: fx + 130, y: 1010, sc: .9, mute: true, e: require('./bean').EMO.neutral, pal: { body: '#A9B8FF', bodyD: '#7D90F0' }, acc: { goggles: false }, look: { x: -.3, y: 0 }, armL: { a: 20, b: 8 }, armR: { a: 20, b: 8 } });
        tag(R, 'FABLE 5.2', fx + 130, 1150, { size: 34, bg: C.white, font: 'Brico', rot: .03 }); tag(R, 'FAMILY PHOTO', fx, 520, { size: 40, bg: C.yellow, font: 'Marker', rot: -.03 });
        const lagX = tt => camS16(tt - .22); bean(R, { x: lagX(tl) - 230 + (tl > 2 ? 0 : 0), y: 1800, sc: 1.2, look: { x: .6, y: -.2 }, armL: { a: 20, b: 8 }, armR: { a: 20, b: 8 }, vx: (camS16(tl) - camS16(tl - .04)) / .04, emoMix: ['smug_sad', 'jealous', E.io2(clamp((R.t - tFam + .1) / .4))] });
      });
    } });

  // ---------- S17 "Traitor."
  const tTr = A('l18', 'Traitor', -2);
  S.push({ id: 'S17', line: 'l18', cut: 'hard', capY: 1250,
    events: [[tTr, 'impact', -1], [tTr + .02, 'sting', -6]],
    cam: tl => { const u = E.out5(clamp(tl / .15)); return { x: 540, y: lerp(960, 1010, u), z: lerp(1.0, 1.5, u) + .06 * clamp(tl / 1.0), rot: kick(tl, .12, .02, 8, 30) }; },
    draw(R, tl) {
      paperBG(R, '#3A0F1A'); R.layer(.5, () => { rays(R, 540, 1100, R.t * .3, 'rgba(255,60,60,.22)'); });
      R.layer(1, () => { bean(R, { x: 540, y: 1850, sc: 1.9, look: { x: 0, y: .1 }, armL: { a: 15, b: 8 }, armR: { a: 15, b: 8 }, emo: 'betrayed' }); });
    } });

  // ---------- S18 "Freefall is free, open source, and works with any model."  (three cards drop on their words)
  const tFr = A('l19', 'free', -2), tOp = A('l19', 'open', -2), tAny = A('l19', 'any', -2);
  S.push({ id: 'S18', line: 'l19', cut: 'tape', capY: 1230,
    banners: [{ t0: LS('l19') + .1, t1: LE('l19') + .1, text: 'MIT license · no subscription', src: 'GitHub', bg: C.white }],
    events: [[tFr, 'thud', -4], [tOp, 'thud', -4], [tAny, 'thud', -4]],
    cam: tl => ({ x: 540, y: lerp(900, 1000, E.io2(clamp(tl / 3.4))), z: lerp(1.06, 1.0, E.io2(clamp(tl / 3.4))), rot: 0 }),
    draw(R, tl) {
      paperBG(R, '#FF9B73'); hills(R, [{ y: 1500, col: '#FF8456', amp: 50, seed: 3, depth: .45 }, { y: 1660, col: '#F06A3A', amp: 36, seed: 4, depth: .8 }]);
      const card = (t0, y, col, big, small, icon) => { const u = clamp((R.t - t0) / .3); if (u <= 0) return; const dy = (1 - E.bounce(u)) * -900; R.ctx.save(); R.ctx.translate(540, y + dy); R.ctx.rotate(((y % 3) - 1) * .02); paper(R, L.roughRect(800, 190, 24, 2, y & 255), col, { shadow: 1.2 }); icon(R.ctx); txt(R, big, 100, -14, { size: big.length > 8 ? 70 : 100, fill: C.ink }); txt(R, small, 100, 58, { size: 34, font: 'Brico', fill: 'rgba(35,27,46,.7)' }); R.ctx.restore(); };
      R.layer(1, () => {
        card(tFr, 520, C.yellow, 'FREE', 'no subscription', c => { pieceCircle(R, -290, 0, 62, C.white, { seed: 3 }); txt(R, '$0', -290, 4, { size: 54 }); });
        card(tOp, 760, C.white, 'OPEN SOURCE', 'read it, change it', c => { txt(R, '</>', -290, 0, { size: 80, font: 'Brico', fill: C.coralD }); });
        card(tAny, 1000, C.mintL, 'ANY MODEL', 'OpenAI · Gemini · local', c => { pieceCircle(R, -290, 0, 56, C.mint, { seed: 5 }); txt(R, 'AI', -290, 4, { size: 56 }); });
        bean(R, { x: 800, y: 1830, sc: 1.2, look: { x: -.4, y: -.5 }, armL: { a: 120 + 10 * Math.sin(R.t * 9), b: -10 }, armR: { a: 120 + 10 * Math.cos(R.t * 9), b: -10 }, emo: 'awe' });
      });
    } });

  // ---------- S19 "Twenty-six thousand stars and a hundred and thirty thousand downloads. In three days."
  const tS0 = A('l20', 'Twenty-six', -3), tS1 = AE('l20', 'thousand'), tD0 = A('l20', 'hundred'), tD1 = A('l20', 'downloads') + .2, tIn = A('l20', 'In'), tDays = A('l20', 'days');
  const fmt = n => Math.round(n).toLocaleString('en-US');
  S.push({ id: 'S19', line: 'l20', cut: 'hard', capY: 1215,
    banners: [{ t0: LS('l20') + .1, t1: LE('l20') + .15, text: 'As of Dec 18, 2026', src: 'GitHub API', bg: C.white }],
    events: [[tS0, 'counter', -8], [tD0, 'counter', -8], [tIn, 'tick', -6], [tDays, 'ding', -4]],
    cam: tl => ({ x: 540, y: 960, z: lerp(1.12, 1.0, E.out3(clamp(tl / 4))), rot: lerp(.02, -.015, E.io2(clamp(tl / 4.8))) }),
    draw(R, tl) {
      paperBG(R, '#FFD36E'); blob(R, 1520, '#F5BA3E', 5);
      R.layer(.5, () => { for (let i = 0; i < 7; i++) pieceStar(R, 100 + i * 160, 600 + (i % 3) * 380, 34 + (i % 2) * 14, '#FFE9A8', { shadow: .2, seed: i, inner: .46 }); });
      R.layer(1, () => {
        const vs = 26479 * E.out3(clamp((R.t - tS0) / (tS1 - tS0))), vd = 133846 * E.out3(clamp((R.t - tD0) / (tD1 - tD0)));
        P.counterBoard(R, 540, 640, 860, R.t < tS0 ? '0' : fmt(vs), 'GITHUB STARS', { bg: C.white, fg: C.ink, rot: -.02, icon: c => pieceStar(R, -350, -20, 60, C.yellow, { shadow: .6, seed: 4 }) });
        P.counterBoard(R, 540, 920, 860, R.t < tD0 - .1 ? '0' : fmt(vd), 'INSTALLER DOWNLOADS', { bg: C.white, fg: C.coralD, rot: .015, seed: 5 });
        P.sparkleBurst(R, tS1, 540, 640, { r: 300 }); P.sparkleBurst(R, tD1 - .2, 540, 920, { r: 300, col: C.coral });
        const days = R.t < tIn ? '15' : R.t < tDays - .1 ? '16' : R.t < tDays + .15 ? '17' : '18'; P.calendarPage(R, 870, 1540, 210, R.t < tIn ? '15' : String(Math.min(18, 15 + Math.floor(remap(R.t, tIn, tDays + .1) * 3.99))), 'DEC', { rot: .06 });
        txt(R, '3 DAYS', 870, 1700, { size: 46, fill: C.ink, rot: .04 });
        bean(R, { x: 300, y: 1830, sc: 1.25, look: { x: .3, y: -.6 }, armL: { a: 130 + 10 * Math.sin(R.t * 8), b: -10 }, armR: { a: 130 + 10 * Math.cos(R.t * 8), b: -10 }, emo: 'impressed' });
      });
    } });

  // ---------- S20 "You only pay for the AI you plug in. Gemini, Groq and OpenRouter all give free keys."
  const tPay = A('l22', 'pay', -2), tGem = A('l22', 'Gemini', -2), tGroq = A('l22', 'Groq', -2), tOR = A('l22', 'OpenRouter', -2), tFree = A('l22', 'free', -2), tPlug = A('l22', 'plug', -2);
  const camS20 = L.kf([[0, 960], [tGem - LS('l22') + .12 - .30, 960], [tGem - LS('l22') + .12 - .02, 2060]], E.io3);
  S.push({ id: 'S20', line: 'l22', cut: 'hard', capY: 1190,
    banners: [{ t0: LS('l22') + .1, t1: tGem - .35, text: "You pay your model's bill", src: 'Freefall README', bg: C.white }, { t0: tGem + .1, t1: LE('l22') + .2, text: 'Free tiers exist · daily caps', src: 'Vaaya · MixRoute', bg: C.yellow }],
    events: [[tPay, 'coin', -8], [tPlug, 'click', -4], [tGem - .32, 'swoosh', -8], [tGem, 'thud', -6], [tGroq, 'thud', -6], [tOR, 'thud', -6], [tFree, 'ding', -6]],
    cam: tl => ({ x: 540, y: camS20(tl), z: 1.0, rot: 0 }),
    draw(R, tl) {
      paperBG(R, '#CFE3FF'); hills(R, [{ y: 1480, col: '#B3CEF7', amp: 40, seed: 3, depth: .35 }, { y: 2900, col: '#9DBDF0', amp: 40, seed: 4, depth: .8 }], -300, 1500);
      R.layer(1, () => {
        const pu = E.io3(clamp((R.t - tPlug + .3) / .45)); P.laptop(R, 250, 700, 380, { screen: C.navy2, content: (c, w, h) => { c.fillStyle = C.mint; for (let i = 0; i < 4; i++) c.fillRect(24, 34 + i * 40, 90 + i * 40, 14); } });
        P.box3(R, 830, 740, 330, 260, C.coral, 'YOUR AI', { size: 54, seed: 3 }); pieceCircle(R, 830, 600, 46, C.white, { seed: 3 }); txt(R, R.t > tPay ? '$' : '', 830, 604, { size: 54 + 8 * Math.sin(R.t * 12), fill: C.coralD });
        const ex = lerp(430, 700, pu), ey = lerp(900, 745, pu); P.plugCable(R, 330, 770, ex, ey, { sag: 160 }); pieceRect(R, ex, ey, 50, 34, C.ink, { r: 6, seed: 3 });
        pieceRect(R, 540, 2110, 1000, 560, C.kraft, { r: 22, seed: 5 }); txt(R, 'FREE API KEYS', 540, 1900, { size: 56, fill: C.kraftD === C.kraft ? C.ink : '#6B4A1E' });
        const keys = [[tGem, 250, 'GEMINI', C.blue], [tGroq, 540, 'GROQ', C.coral], [tOR, 830, 'OPENROUTER', C.green]];
        for (const [t0, kx, lab, col] of keys) { const u = clamp((R.t - t0) / .4), pop = R.t < t0 ? 0 : E.elastic(u); pieceCircle(R, kx - 70, 2010, 10, C.ink, { seed: 2, shadow: .3 }); P.keyShape(R, kx - 70, 2020 + 40 * (1 - Math.min(1, pop)) , lab, col, { sc: .78 * (.82 + .18 * Math.min(1.2, pop)), rot: -.35 + (R.t > t0 ? .12 * Math.sin((R.t - t0) * 9) * Math.exp(-(R.t - t0) * 3) : 0) }); if (R.t > t0 + .15) tag(R, 'FREE', kx + 10, 2190, { size: 40, bg: C.green, fg: '#fff', rot: .06, sc: E.back(clamp((R.t - t0 - .15) / .2)) }); }
        P.sparkleBurst(R, tFree, 540, 2040, { r: 380, col: C.yellow });
        bean(R, { x: 540, y: camS20(tl) + 840, sc: 1.2, look: { x: 0, y: -.5 }, armL: { a: 100, b: 20 }, armR: { a: 100, b: 20 }, vx: 0, emo: R.t > tGem ? 'impressed' : 'neutral' });
      });
    } });

  // ---------- S21 "Limits apply. Windows and Linux are previews."   (honest caveats)
  const tLim = A('l24', 'Limits', -2), tPrev = A('l24', 'previews', -4), tWin = A('l24', 'Windows', -2);
  S.push({ id: 'S21', line: 'l24', cut: 'hard', capY: 1200,
    banners: [{ t0: LS('l24') + .1, t1: LE('l24') + .15, text: 'Mac is the main version', src: 'Freefall README', bg: C.white }],
    events: [[tLim, 'alarm', -8], [tWin, 'pop', -8], [tPrev, 'stamp', -4]],
    cam: tl => ({ x: 540, y: 960, z: lerp(1.0, 1.07, E.io2(clamp(tl / 2.8))), rot: lerp(.03, -.03, E.io2(clamp(tl / 2.8))) }),
    draw(R, tl) {
      paperBG(R, '#F4DDA6'); blob(R, 1520, '#E7C679', 4);
      R.layer(1, () => {
        const ctx = R.ctx, nd = lerp(-1.25, 1.1, E.out3(clamp((R.t - tLim + .05) / .35))) + (R.t > tLim + .4 ? .03 * Math.sin(R.t * 30) : 0);
        ctx.save(); ctx.translate(540, 660); ctx.scale(.8, .8); pieceCircle(R, 0, 0, 300, C.white, { seed: 3, sy: .98 }); ctx.save(); ctx.beginPath(); ctx.rect(-320, -320, 640, 330); ctx.clip(); for (let i = 0; i < 3; i++) { ctx.fillStyle = [C.green, C.yellow, C.red][i]; ctx.beginPath(); ctx.moveTo(0, 0); ctx.arc(0, 0, 270, Math.PI + i * Math.PI / 3, Math.PI + (i + 1) * Math.PI / 3); ctx.closePath(); ctx.fill(); } ctx.restore(); pieceCircle(R, 0, 0, 150, C.white, { seed: 6, shadow: 0 });
        ctx.rotate(nd - Math.PI / 2); piecePoly(R, 0, 0, [[-14, 0], [0, -250], [14, 0]], C.ink, { key: 'needle', amp: .6, shadow: .8 }); ctx.rotate(-(nd - Math.PI / 2)); pieceCircle(R, 0, 0, 26, C.ink, { shadow: .3 }); txt(R, 'DAILY LIMIT', 0, 140, { size: 44, font: 'Brico', fill: C.ink }); ctx.restore();
        const wu = E.back(clamp((R.t - tWin + .05) / .25)), pr = clamp((R.t - tPrev + .05) / .15);
        tag(R, 'WINDOWS', 300, 980, { size: 52, bg: C.white, rot: -.05, sc: wu, font: 'Brico' }); tag(R, 'LINUX', 790, 980, { size: 52, bg: C.white, rot: .05, sc: wu, font: 'Brico' });
        if (pr > 0) { P.bigStamp(R, 'PREVIEW', 300, 1075, { hit: tPrev, size: 54, rot: -.1, bg: C.coral }); P.bigStamp(R, 'PREVIEW', 790, 1075, { hit: tPrev + .08, size: 54, rot: .1, bg: C.coral }); }
        bean(R, { x: 540, y: 1840, sc: 1.1, look: { x: 0, y: -.3 }, armL: { a: 22, b: 8 }, armR: { a: 22, b: 8 }, emo: 'deadpan' });
      });
    } });

  // ---------- S22 "Start in dry-run mode. Escape twice stops it."
  const tDry = A('l25', 'dry-run', -2), tEsc = A('l25', 'Escape', -2), tTwice = A('l25', 'twice', -2);
  S.push({ id: 'S22', line: 'l25', cut: 'hard', capY: 1200,
    banners: [{ t0: LS('l25') + .1, t1: LE('l25') + .15, text: 'Asks before send, delete, pay', src: 'Freefall README', bg: C.white }],
    events: [[tDry, 'switch', -6], [tEsc, 'key', -4], [tTwice, 'key', -4], [tTwice + .05, 'ding', -6]],
    cam: tl => ({ x: 540, y: 960, z: 1.0 + .05 * kick(tl, tTwice - LS('l25') + .12, 1, 8, 24) + .05 * kick(tl, tEsc - LS('l25') + .12, 1, 8, 24) + lerp(0, .06, clamp(tl / 3)), rot: 0 }),
    draw(R, tl) {
      paperBG(R, '#BFEBD8'); blob(R, 1500, '#9DDCC0', 7);
      R.layer(1, () => {
        const on = clamp((R.t - tDry) / .25); P.toggle(R, 540, 640, on, { col: C.green, sc: 1.5 }); txt(R, 'DRY-RUN', 540, 530, { size: 90 }); if (on > .5) tag(R, 'CLICKS NOTHING', 540, 780, { size: 50, bg: C.white, rot: -.025 });
        const k1 = R.t > tEsc && R.t < tEsc + .18 ? 1 : 0, k2 = R.t > tTwice && R.t < tTwice + .18 ? 1 : 0; P.keycap(R, 540, 1000, 'esc', { press: Math.max(k1, k2), ring: (R.t > tEsc && R.t < tEsc + .5) ? (R.t - tEsc) / .5 : (R.t > tTwice && R.t < tTwice + .5 ? (R.t - tTwice) / .5 : undefined), size: 170 });
        if (R.t > tTwice) P.bigStamp(R, 'STOPPED', 760, 860, { hit: tTwice + .05, size: 70, rot: .12, bg: C.red });
        bean(R, { x: 250, y: 1830, sc: 1.2, look: { x: .6, y: -.4 }, armR: { a: 110, b: 10 }, armL: { a: 24, b: 8 }, emo: 'neutral' });
      });
    } });

  // ---------- S23 "Search Freefall on GitHub."
  const tSearch = A('l26', 'Search'), tGit = AE('l26', 'GitHub');
  S.push({ id: 'S23', line: 'l26', cut: 'tape', capY: 1130,
    banners: [{ t0: LS('l26') + .15, t1: LE('l26') + .2, text: 'walidboulanouar / freefall', src: 'GitHub · MIT', bg: C.white }],
    events: [[tSearch, 'typing', -6], [tGit + .05, 'click', -4]],
    cam: tl => ({ x: 540, y: 880, z: lerp(1.0, 1.35, E.io3(clamp((tl - .5) / 1.4))), rot: 0 }),
    draw(R, tl) {
      paperBG(R, '#FFB08A'); hills(R, [{ y: 1460, col: '#FF9B73', amp: 50, seed: 3, depth: .45 }, { y: 1660, col: '#F06A3A', amp: 36, seed: 4, depth: .8 }]);
      R.layer(1, () => {
        const full = 'freefall github', n = Math.floor(clamp((R.t - tSearch) / (tGit - tSearch)) * full.length + .001), typed = full.slice(0, R.t < tSearch ? 0 : n);
        P.searchBar(R, 540, 760, 900, typed, { caret: true, size: 54 });
        const cu = E.io3(clamp((R.t - tGit + .4) / .5)); P.cursor(R, lerp(900, 800, cu), lerp(1100, 800, cu), { click: R.t > tGit + .05 ? clamp((R.t - tGit - .05) / .4) : undefined, press: R.t > tGit && R.t < tGit + .1 ? 1 : 0 });
        bean(R, { x: 270, y: 1830, sc: 1.2, look: { x: .6, y: -.6 }, armR: { a: 125, b: -15 }, armL: { a: 24, b: 8 }, emo: 'neutral' });
      });
    } });

  // ---------- S24 "And Anthropic? Live video. Please."  (callback to the hook; ends on the opening composition so the loop is seamless)
  const tAnth = A('l27', 'Anthropic'), tLiveV = A('l27', 'Live', -2), tPlease = A('l27', 'Please', -2);
  S.push({ id: 'S24', line: 'l27', cut: 'whip', capY: 1090,
    events: [[LS('l27') - .1, 'whoosh', -6], [tLiveV, 'pop', -8], [tPlease, 'sparkle', -6]],
    cam: tl => { const u = E.io3(clamp(tl / (LE('l27') - LS('l27') + .55))); return { x: lerp(480, 540, u), y: lerp(1060, 960, u), z: lerp(1.35, 1.0, u), rot: 0 }; },
    draw(R, tl) {
      roomBG(R, '#F2E2BC'); R.layer(1, () => {
        rays(R, 770, 940, R.t); const bob = Math.sin(R.t * 3) * 10;
        P.box3(R, 770, 940 + bob, 330, 270, C.blue, '', { seed: 4 }); pieceRect(R, 770, 940 + bob, 56, 270, C.yellow, { r: 4, seed: 6 }); pieceRect(R, 770, 940 + bob - 24, 330, 52, C.blueD, { r: 8, seed: 3, shadow: .4 });
        pieceCircle(R, 745, 810 + bob, 36, C.yellow, { seed: 5, sx: 1.3, sy: .8, rot: -.4 }); pieceCircle(R, 800, 810 + bob, 36, C.yellow, { seed: 6, sx: 1.3, sy: .8, rot: .4 }); tag(R, 'LIVE VIDEO', 770, 990 + bob, { size: 42, bg: C.white, rot: -.04, boil: true });
        const k = E.io2(clamp((R.t - LS('l27')) / 1.4));
        P.bigStamp(R, 'ANTHROPIC?', 540, 500, { hit: tAnth - .05, size: 92, rot: -.05, bg: C.red }); P.bigStamp(R, 'PLEASE.', 560, 618, { hit: tPlease, size: 104, rot: .04, bg: C.ink });
        bean(R, { x: 290, y: 1790 + 30 * k, sc: 1.3, squash: 1 - .12 * k, look: { x: .9, y: -.5 }, armR: { a: 128 - 40 * k, b: -12 + 40 * k }, armL: { a: 26 + 70 * k, b: 14 - 40 * k }, emo: 'pleading' });
      });
    } });
};
