#!/usr/bin/env python3
"""preflight_gpu.py PROJECT_DIR [--recipe visuals/gpu_recipe.json] [--confirm-looked "what I saw in the stills"]

THE GATE. Nothing goes to the Colab GPU until this passes. Everything here is light (seconds, small stills):
  1 recipe + payload files exist and are small enough      4 stills at 3 moments (small) -> notes/preflight/contact.jpg
  2 syntax of every .py / .js file                          5 audio: duration vs recipe, loudness (-14 LUFS target), peak
  3 render contract works (html: seek(t); three3d: stills) 6 motion check: stills must differ (no frozen page)
Then LOOK at notes/preflight/contact.jpg with the Read tool and run again with --confirm-looked "..." (that note is saved).
Result: PROJECT/notes/preflight.json (pack_job.py refuses to build the job unless ok + looked + unchanged)."""
import json, os, re, subprocess, sys, time, hashlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gpu_lib import *
a = sys.argv[1:]
if not a: sys.exit(__doc__)
proj = os.path.abspath(a[0]); rec = os.path.join(proj, 'visuals', 'gpu_recipe.json'); looked = None
if '--recipe' in a: rec = os.path.abspath(a[a.index('--recipe') + 1])
if '--confirm-looked' in a: looked = a[a.index('--confirm-looked') + 1]
notes = os.path.join(proj, 'notes'); os.makedirs(notes + '/preflight', exist_ok=True); pf = notes + '/preflight.json'
r = load_recipe(rec); files = payload_files(proj, r); checks = []
def chk(name, ok, detail=''): checks.append({'check': name, 'ok': bool(ok), 'detail': detail}); print(('PASS ' if ok else 'FAIL ') + name + (': ' + str(detail) if detail else ''))
fp = fingerprint(proj, r)
if looked is not None and os.path.exists(pf):          # second run: only record the look, keep earlier checks
    d = json.load(open(pf))
    if d.get('fingerprint') != fp: sys.exit('files changed since the last preflight: run preflight again first')
    if len(looked.strip()) < 15: sys.exit('--confirm-looked needs a real sentence about what you saw (framing, text readable, motion, safe zone)')
    d['looked'] = looked; d['looked_at'] = time.strftime('%Y-%m-%d %H:%M:%S'); json.dump(d, open(pf, 'w'), indent=1); print('saved look note. Next: python3 scripts/gpu/gpu_run.py', proj); sys.exit(0)
# 1 files
miss = [p for p in files if not os.path.exists(p)]; size = sum(os.path.getsize(p) for p in files if os.path.exists(p))
chk('payload files exist', not miss, miss[:3]); chk('payload size <= 55 MB (git limit after base64)', size <= 55 * 1048576, f'{size/1048576:.1f} MB')
# 2 syntax
bad = []
vis = os.path.join(proj, 'visuals') + os.sep
for p in files:                                   # only the project's own files (engine files are upstream and already tested)
    if not p.startswith(vis) or p.endswith('colab_job.py'): continue
    if p.endswith('.py'):
        x = run(sys.executable, '-m', 'py_compile', p)
        if x.returncode: bad.append(p + ': ' + x.stderr[-120:])
    elif p.endswith(('.js', '.mjs')):
        x = subprocess.run(['node', '--input-type=module', '--check'], input=open(p).read(), capture_output=True, text=True)
        if x.returncode: bad.append(p + ': ' + x.stderr[-160:])
    elif p.endswith('.cjs'):
        x = run('node', '--check', p)
        if x.returncode: bad.append(p + ': ' + x.stderr[-160:])
chk('syntax of .py/.js files', not bad, bad[:3])
# 3 + 4 + 6: stills at 3 moments
dur = float(r['duration']); ts = [0.3, dur / 2, max(0.3, dur - 0.4)]; sd = notes + '/preflight'; stills = []
for f in os.listdir(sd): os.remove(os.path.join(sd, f))
w, h = max(160, int(r['w']) // 4), max(280, int(r['h']) // 4)
if r['kind'] == 'html':
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            g = p.chromium.launch().new_page(viewport={'width': int(r['w']), 'height': int(r['h'])}); err = []
            g.on('pageerror', lambda e: err.append(str(e)))
            entry = os.path.join(proj, 'visuals', r['entry']); g.goto('file://' + entry); g.evaluate('document.fonts.ready.then(()=>1)')
            has = g.evaluate("typeof seek==='function'"); chk('page defines seek(t)', has)
            if has:
                for i, t in enumerate(ts):
                    g.evaluate(f'seek({t})'); fn = f'{sd}/still{i}.png'; g.screenshot(path=fn); stills.append(fn)
            chk('no page errors while seeking', not err, err[:2])
    except Exception as e: chk('html contract test ran', False, str(e)[:200])
else:
    eng = os.path.join(repo_root(), 'skills', 'shorts-studio', 'engines', 'three3d', 'engine')
    if not os.path.isdir(eng + '/node_modules'): chk('three3d engine installed (run scripts/setup.sh)', False)
    else:
        film = os.path.join(proj, 'visuals', r['film'] + '.js'); tmp = None
        if os.path.exists(film): tmp = os.path.join(eng, 'films', r['film'] + '.js'); open(tmp, 'w').write(open(film).read())
        x = run('node', 'render_farm.cjs', '--film', r['film'], '--stills', ','.join(f'{t:.2f}' for t in ts), '--out', sd, '--w', str(w), '--h', str(h), '--fast', '1', cwd=eng, timeout=600)
        stills = sorted(os.path.join(sd, f) for f in os.listdir(sd) if f.endswith('.jpg'))
        chk('three3d stills rendered (draft, 3 moments)', len(stills) == 3, (x.stderr or x.stdout)[-200:])
if len(stills) == 3:
    hs = [hashlib.md5(open(s, 'rb').read()).hexdigest() for s in stills]
    chk('motion: the three moments differ (page is not frozen)', len(set(hs)) == 3)
    x = run('ffmpeg', '-y', '-v', 'error', *sum([['-i', s] for s in stills], []), '-filter_complex', f'hstack=inputs=3,scale=-2:{h}', '-frames:v', '1', sd + '/contact.jpg')
    chk('contact sheet written', x.returncode == 0 and os.path.exists(sd + '/contact.jpg'), sd + '/contact.jpg')
if r.get('captions'): chk('captions file is .ass', r['captions'].endswith('.ass'))
# 5 audio
if r.get('audio'):
    ap = [p for p in files if p.endswith(r['audio'])][0]
    if os.path.exists(ap):
        pr = run('ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', ap); d = float(pr.stdout.strip() or 0)
        chk(f'audio length {d:.2f}s matches recipe {dur}s (+-0.25)', abs(d - dur) <= 0.25)
        e = run('ffmpeg', '-v', 'info', '-i', ap, '-af', 'ebur128=peak=true', '-f', 'null', '-').stderr
        li = re.findall(r'I:\s+(-?[\d.]+) LUFS', e); tp = re.findall(r'Peak:\s+(-?[\d.]+) dBFS', e)
        if li: chk(f'loudness {li[-1]} LUFS (target -14 +-2)', abs(float(li[-1]) + 14) <= 2)
        if tp: chk(f'true peak {tp[-1]} dBFS (<= -1.0)', float(tp[-1]) <= -1.0)
else: print('note: no audio in recipe (silent video)')
ok = all(c['ok'] for c in checks)
json.dump({'ok': ok, 'time': time.strftime('%Y-%m-%d %H:%M:%S'), 'fingerprint': fp, 'recipe': os.path.relpath(rec, proj), 'checks': checks, 'looked': None}, open(pf, 'w'), indent=1)
print('\nPREFLIGHT', 'PASSED' if ok else 'FAILED')
if ok: print(f'NEXT: view {sd}/contact.jpg with Read, then: preflight_gpu.py {proj} --confirm-looked "<what you saw>"')
sys.exit(0 if ok else 1)
