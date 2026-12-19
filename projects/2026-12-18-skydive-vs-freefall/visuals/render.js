'use strict';
// render.js - frame composer + CLI.   node render.js still 1.2 3.4 --scale .5 --out ../qa/stills
//                                      node render.js chunk 0 240 --scale 1 --out ../renders/c000.mp4
//                                      node render.js info
const fs = require('fs'), path = require('path'), { spawn } = require('child_process');
const L = require('./lib'), P = require('./props'), N = require('./anim'), { SCENES, EVENTS } = require('./scenes');
const { W, H, FPS, C, E, clamp, lerp, createCanvas } = L; const { loadImage } = require('@napi-rs/canvas');
const WD = 0.12, WDIST = 1700;

function sceneAt(t) { let k = 0; for (let i = 0; i < SCENES.length; i++) if (t >= SCENES[i].from - 1e-9) k = i; return SCENES[k]; }
function whipX(sc, t) {                                         // camera x offset for whip cuts (outgoing and incoming side)
  let x = 0; const nx = SCENES[sc.i + 1];
  if (sc.cut === 'whip' && t - sc.from < WD) x -= WDIST * (1 - E.out3(clamp((t - sc.from) / WD)));
  if (nx && nx.cut === 'whip' && t > sc.to - WD) x += WDIST * E.in3(clamp((t - (sc.to - WD)) / WD));
  return x;
}
function camFor(sc, t) {
  const tl = t - sc.from, c = sc.cam ? sc.cam(tl, t) : { x: W / 2, y: H / 2, z: 1, rot: 0 }, h = N.handheld(t, .55, sc.i + 3);
  return { x: c.x + h.x + whipX(sc, t), y: c.y + h.y, z: c.z, rot: (c.rot || 0) + h.rot };
}
function tapeOverlay(R, t) {
  const ctx = R.ctx; for (const sc of SCENES) { if (sc.cut !== 'tape') continue; const u1 = (t - (sc.from - .13)) / .13, u2 = (t - sc.from) / .13; let x0, x1;
    if (u1 > 0 && u1 < 1) { x0 = W * (1 - E.io2(u1)); x1 = W + 60; } else if (u2 >= 0 && u2 < 1) { x0 = -60; x1 = W * (1 - E.io2(u2)); } else continue;
    ctx.save(); ctx.fillStyle = '#D9B67A'; ctx.beginPath(); ctx.moveTo(x0, 0); for (let y = 0; y <= H; y += 60) ctx.lineTo(x0 + (y / 60 % 2 ? 14 : -4), y); ctx.lineTo(x1, H); ctx.lineTo(x1, 0); ctx.closePath(); ctx.fill();
    ctx.globalAlpha = .2; ctx.fillStyle = R.pattern(); ctx.fill(); ctx.globalAlpha = .12; ctx.fillStyle = '#fff'; for (let y = 120; y < H; y += 260) ctx.fillRect(Math.max(0, x0), y, x1 - Math.max(0, x0), 8); ctx.restore(); }
}
function compose(ctx, scale, f) {
  const R = new L.Frame(ctx, scale, f), t = R.t, sc = sceneAt(t);
  ctx.save(); ctx.scale(scale, scale); ctx.fillStyle = '#000'; ctx.fillRect(0, 0, W, H);
  R.cam = camFor(sc, t); R.scene = sc; sc.draw(R, t - sc.from);
  for (const b of sc.banners || []) N.drawBanner(R, b);
  if (sc.over) sc.over(R, t - sc.from);
  N.drawCaptions(R, sc.capY || 1090);
  N.vignette(R); tapeOverlay(R, t);
  ctx.restore(); return R;
}
// motion blur: average sub-frames when the camera/whip moves fast
function blurSamples(f) {
  const t = f / FPS, sc = sceneAt(t); let n = 1;
  if (Math.abs(whipX(sc, t)) > 5 || Math.abs(whipX(sc, t + 1 / FPS)) > 5 || Math.abs(whipX(sc, t - 1 / FPS)) > 5) n = 7;
  else { const a = camFor(sc, t), b = camFor(sc, t + 1 / FPS), v = Math.hypot(a.x - b.x, a.y - b.y) * a.z + Math.abs(a.z - b.z) * 600 + Math.abs(a.rot - b.rot) * 900; if (v > 22) n = 4; else if (v > 11) n = 3; }
  return n;
}
function renderFrame(cv, ctx, scale, f, blur = true) {
  const n = blur ? blurSamples(f) : 1; if (n === 1) { compose(ctx, scale, f); return { R: null, n }; }
  const w = cv.width, h = cv.height, acc = new Float32Array(w * h * 4); let R;
  for (let i = 0; i < n; i++) { R = compose(ctx, scale, f + (i / (n - 1) - .5) * .9); const d = ctx.getImageData(0, 0, w, h).data; for (let k = 0; k < d.length; k++) acc[k] += d[k]; }
  const out = ctx.createImageData(w, h); for (let k = 0; k < acc.length; k++) out.data[k] = acc[k] / n + .5; ctx.putImageData(out, 0, 0); return { R, n };
}
async function init() { for (const [k, f] of Object.entries({ hero: 'freefall-readme-hero-light.png', compare: 'freefall-feature-compare.png', popover: 'freefall-app-popover-light.png', modes: 'freefall-feature-modes.png' })) P.IMG[k] = await loadImage(path.join(__dirname, 'assets', f)); }

async function main() {
  const a = process.argv.slice(2), cmd = a[0]; const opt = (k, d) => { const i = a.indexOf('--' + k); return i < 0 ? d : a[i + 1]; };
  const scale = +opt('scale', .5), out = opt('out', '../qa/stills'); await init();
  const cv = createCanvas(Math.round(W * scale), Math.round(H * scale)), ctx = cv.getContext('2d');
  if (cmd === 'info') { console.log('scenes', SCENES.map(s => `${s.id} ${s.from.toFixed(2)}-${s.to.toFixed(2)} ${s.cut || ''}`).join('\n')); fs.writeFileSync(path.join(__dirname, '../build/events.json'), JSON.stringify(EVENTS, null, 1)); fs.writeFileSync(path.join(__dirname, '../build/scene_table.json'), JSON.stringify(Object.fromEntries(SCENES.map(s => [s.id, { from: +s.from.toFixed(4), to: +s.to.toFixed(4), cut: s.cut || 'hard' }])), null, 1)); console.log(EVENTS.length, 'events'); return; }
  if (cmd === 'still') { fs.mkdirSync(out, { recursive: true }); const ts = a.slice(1).filter(x => !x.startsWith('--') && !isNaN(+x) && a[a.indexOf(x) - 1] !== '--scale' && a[a.indexOf(x) - 1] !== '--out').map(Number); for (const t of ts) { const f = Math.round(t * FPS); renderFrame(cv, ctx, scale, f, a.includes('--blur')); fs.writeFileSync(path.join(out, `t${t.toFixed(2).padStart(6, '0')}.png`), cv.toBuffer('image/png')); } console.log('stills', ts.length); return; }
  if (cmd === 'chunk') {
    const f0 = +a[1], f1 = +a[2], file = opt('out', 'chunk.mp4'); fs.mkdirSync(path.dirname(file), { recursive: true }); const t0 = Date.now(); let blurred = 0;
    const ff = spawn('ffmpeg', ['-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', `${cv.width}x${cv.height}`, '-r', String(FPS), '-i', '-', '-an', '-c:v', 'libx264', '-preset', opt('preset', 'veryfast'), '-crf', opt('crf', '14'), '-pix_fmt', 'yuv420p', file], { stdio: ['pipe', 'inherit', 'inherit'] });
    for (let f = f0; f < f1; f++) { const r = renderFrame(cv, ctx, scale, f); if (r.n > 1) blurred++; const buf = Buffer.from(cv.data()); if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r)); }
    ff.stdin.end(); await new Promise(r => ff.on('close', r)); console.log(`chunk ${f0}-${f1} ${((Date.now() - t0) / 1000).toFixed(1)}s (${blurred} motion-blurred) -> ${file}`); return;
  }
  console.log('usage: info | still T.. | chunk F0 F1');
}
if (require.main === module) main().catch(e => { console.error(e); process.exit(1); });
module.exports = { compose, renderFrame, sceneAt, camFor, init, blurSamples };
