#!/usr/bin/env node
// Parallel, resumable frame renderer for the three.js engine (works with NO GPU: software WebGL).
//   node render_farm.cjs --film myfilm --out ../work/frames [--w 720 --h 1280 --fps 30 --workers 2 --fast 1]
//   node render_farm.cjs --stills 0.5,3,7 --film myfilm --out ../work/stills     (JPG stills to LOOK at before a full render)
// Frames land as <out>/f000001.jpg. Re-running skips frames that already exist, so an interrupted render continues.
// Extra page query: --xq "&set=home". Add --fast 1 for draft speed (no ambient occlusion, no SMAA, 1024 shadows).
const http = require('http'), fs = require('fs'), path = require('path'), { spawn } = require('child_process');
const A = {}; for (let i = 2; i < process.argv.length; i++) { const k = process.argv[i]; if (k.startsWith('--')) { A[k.slice(2)] = (process.argv[i + 1] && !process.argv[i + 1].startsWith('--')) ? process.argv[++i] : '1'; } }
const ROOT = __dirname, W = +(A.w || 540), H = +(A.h || 960), FPS = +(A.fps || 30), OUT = path.resolve(A.out || 'frames');
const WORKERS = +(A.workers || Math.max(1, Math.min(4, require('os').cpus().length)));
const QUERY = `&viewer=1${A.film ? '&film=' + A.film : ''}${A.skit ? '&skit=1' : ''}${A.fast ? '&ao=0&smaa=0&sm=1024' : ''}${A.xq || ''}`;
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.mjs': 'text/javascript' };
const CHROME = process.env.CHROME || ['/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser', '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'].find(f => fs.existsSync(f));
const GPU = process.env.GPU === '1';   // set GPU=1 on a machine with a real GPU
const ARGS = GPU ? ['--enable-gpu', '--ignore-gpu-blocklist'] : ['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--enable-webgl'];
const puppeteer = require('puppeteer-core');
const serve = () => new Promise(res => { const srv = http.createServer((q, r) => { const f = path.join(ROOT, decodeURIComponent(q.url.split('?')[0])); if (!f.startsWith(ROOT) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); return r.end(); }
  r.writeHead(200, { 'Content-Type': TYPES[path.extname(f)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(r); }).listen(0, () => res(srv)); });
async function open() { const srv = await serve(); const browser = await puppeteer.launch({ executablePath: CHROME, headless: true, args: ARGS });
  const page = await browser.newPage(); page.on('pageerror', e => console.error('PAGE ERROR', e.message)); page.on('response', r => { if (r.status() >= 400 && !/favicon|polyhaven/.test(r.url())) console.error('HTTP', r.status(), r.url()); });
  await page.goto(`http://127.0.0.1:${srv.address().port}/index.html?w=${W}&h=${H}&look=c&style=ph${QUERY}`); await page.waitForFunction('window.ready', { timeout: +(A.ready || 240000) }); return { srv, browser, page }; }
const jpg = d => Buffer.from(d.split(',')[1], 'base64');
(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  if (A.eval) { const { srv, browser, page } = await open(); await page.evaluate(t => window.frame(t), +(A.at || 0)); console.log(JSON.stringify(await page.evaluate(A.eval), null, 1)); await browser.close(); srv.close(); return; }   // --eval "window.__dbg" [--at 3.5]: read numbers back from a film (positions, bounding boxes)
  if (A.stills) { const { srv, browser, page } = await open(); for (const s of A.stills.split(',')) { const d = await page.evaluate(t => window.frame(t), +s); fs.writeFileSync(path.join(OUT, `still-${s}.jpg`), jpg(d)); console.log('still', s); } await browser.close(); srv.close(); return; }
  if (A.worker !== undefined) {   // child: render frames k, k+N, k+2N ...
    const k = +A.worker, N = +A.of, { srv, browser, page } = await open(); const dur = await page.evaluate(() => window.DUR), n = Math.round(dur * FPS); let done = 0;
    for (let f = k; f < n; f += N) { const p = path.join(OUT, `f${String(f + 1).padStart(6, '0')}.jpg`); if (fs.existsSync(p)) continue; const d = await page.evaluate(t => window.frame(t), f / FPS); fs.writeFileSync(p + '.tmp', jpg(d)); fs.renameSync(p + '.tmp', p); done++; if (done % 10 === 0) console.log(`worker ${k}: ${f + 1}/${n}`); }
    await browser.close(); srv.close(); return; }
  const t0 = Date.now(); const kids = [...Array(WORKERS).keys()].map(k => new Promise(res => { const c = spawn(process.execPath, [__filename, ...process.argv.slice(2), '--worker', String(k), '--of', String(WORKERS)], { stdio: 'inherit' }); c.on('close', res); }));
  await Promise.all(kids); const have = fs.readdirSync(OUT).filter(f => /^f\d+\.jpg$/.test(f)).length; console.log(`frames on disk: ${have}  (${((Date.now() - t0) / 1000).toFixed(0)}s)`); })().catch(e => { console.error(e); process.exit(1); });
