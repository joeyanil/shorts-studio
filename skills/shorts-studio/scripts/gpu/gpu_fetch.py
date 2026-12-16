#!/usr/bin/env python3
"""gpu_fetch.py PROJECT_DIR JOB_ID [--recipe ...]   e.g.  gpu_fetch.py projects/2026-12-16-x 008_tibeb
Copies a finished Colab job into PROJECT/renders/, re-joins split parts, then VERIFIES the file here (cheap ffprobe/ffmpeg):
size + fps + length + audio stream, loudness, black frames, frozen picture. Writes notes/render-<job>.json and prints the
contact sheet path: LOOK at it with Read (Claude cannot watch video; Joey judges motion and taste)."""
import glob, hashlib, json, os, re, shutil, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gpu_lib import *
a = sys.argv[1:]
if len(a) < 2: sys.exit(__doc__)
proj, job = os.path.abspath(a[0]), a[1]; rec = os.path.join(proj, 'visuals', 'gpu_recipe.json')
if '--recipe' in a: rec = os.path.abspath(a[a.index('--recipe') + 1])
r = load_recipe(rec); BR = os.environ.get('COLAB_BRIDGE_DIR', '/tmp/gpu-mailbox'); src = f'{BR}/results/{job}/files'
if not os.path.isdir(src): sys.exit(f'{src} missing: git pull in {BR} (gpu_connect.sh) or check the job id')
rd = os.path.join(proj, 'renders'); os.makedirs(rd, exist_ok=True); nm = f'{r["name"]}-{job}'
parts = sorted(glob.glob(src + f'/{r["name"]}.mp4.part*')); dst = f'{rd}/{nm}.mp4'
if parts:
    with open(dst, 'wb') as o:
        for p in parts: o.write(open(p, 'rb').read())
    want = open(src + f'/{r["name"]}.mp4.sha256').read().strip() if os.path.exists(src + f'/{r["name"]}.mp4.sha256') else None
    got = hashlib.sha256(open(dst, 'rb').read()).hexdigest()
    print('joined', len(parts), 'parts; checksum', 'OK' if want == got else f'MISMATCH ({want} vs {got})')
    if want != got: sys.exit(1)
elif os.path.exists(f'{src}/{r["name"]}.mp4'): shutil.copy(f'{src}/{r["name"]}.mp4', dst)
else: sys.exit('no video in the result files; read results/%s/output.txt' % job)
for f in ('contact.jpg', 'qa.txt', 'probe.json', 'timing.json'):
    if os.path.exists(f'{src}/{f}'): shutil.copy(f'{src}/{f}', f'{rd}/{nm}-{f}')
# verify here
pr = json.loads(run('ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', dst).stdout or '{}')
v = [s for s in pr.get('streams', []) if s['codec_type'] == 'video']; au = [s for s in pr.get('streams', []) if s['codec_type'] == 'audio']
res = []
def chk(n, ok, d=''): res.append((n, bool(ok), d)); print(('PASS ' if ok else 'FAIL ') + n + (f': {d}' if d else ''))
if v:
    fr = v[0].get('r_frame_rate', '0/1').split('/'); fps = float(fr[0]) / max(1, float(fr[1]))
    chk('size', int(v[0]['width']) == int(r['w']) and int(v[0]['height']) == int(r['h']), f"{v[0]['width']}x{v[0]['height']}")
    chk('fps', abs(fps - r.get('fps', 30)) < 0.5, f'{fps:.2f}')
    d = float(pr['format']['duration']); chk('length', abs(d - float(r['duration'])) < 0.3, f'{d:.2f}s vs {r["duration"]}s')
else: chk('video stream', False)
if r.get('audio'): chk('audio stream present', bool(au))
e = run('ffmpeg', '-v', 'info', '-i', dst, '-vf', 'blackdetect=d=0.4:pic_th=0.98,freezedetect=n=-60dB:d=1.2', '-af', 'ebur128=peak=true', '-f', 'null', '-').stderr
blk = re.findall(r'black_start:([\d.]+)', e); frz = re.findall(r'freeze_start: ([\d.]+)', e)
li = re.findall(r'I:\s+(-?[\d.]+) LUFS', e); tp = re.findall(r'Peak:\s+(-?[\d.]+) dBFS', e)
chk('no black frames (> 0.4 s)', not blk, blk[:3]); chk('no frozen picture (> 1.2 s)', not frz, frz[:3] or 'a static end card is ok: check by eye')
if li: chk('loudness', abs(float(li[-1]) + 14) <= 2.5, f'{li[-1]} LUFS (target -14)')
if tp: chk('true peak <= -1.0', float(tp[-1]) <= -1.0, f'{tp[-1]} dBFS')
json.dump({'job': job, 'file': os.path.relpath(dst, proj), 'checks': [{'check': n, 'ok': o, 'detail': str(d)} for n, o, d in res]}, open(f'{proj}/notes/render-{job}.json', 'w'), indent=1)
big = os.path.getsize(dst) / 1048576
print(f'\nSAVED {dst} ({big:.1f} MB)' + ('  NOTE: > 40 MB: save_project.sh will warn; consider keeping only the final in git' if big > 40 else ''))
print(f'LOOK: {rd}/{nm}-contact.jpg (Read it). Then tell Joey what the numbers say and what he should judge by eye/ear.')
