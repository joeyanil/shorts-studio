#!/usr/bin/env python3
"""gpu_queue.py: collect every question that needs the GPU, then ask Joey for Colab ONCE.

  add     PROJECT NAME --why "what this proves" (--file test.py | --lib t10_whisper) [--timeout 600] [--cpu] [--asset path ...]   (--cpu = this test needs only RAM/CPU; default = needs the GPU)
  list    PROJECT                      the queue and which tests are already proven
  bundle  PROJECT                      writes PROJECT/visuals/gpu_testbundle.py (one Colab job that runs all pending tests)
  record  PROJECT JOB_ID               reads results/<job>/files/report.json from the mailbox clone, updates status
  status  PROJECT                      exit 0 = every queued test passed with unchanged code; 1 = pending/failed

A test is a normal Python file. It must exit 0 to pass. It may use helpers: `from gputest_helpers import *`
(sh, pip, vram_gb, note, asset, OUT = a folder for small result files). Tests run one by one in separate processes."""
import base64, hashlib, json, os, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from gpu_lib import repo_root
a = sys.argv[1:]
if len(a) < 2: sys.exit(__doc__)
cmd, proj = a[0], os.path.abspath(a[1]); nd = os.path.join(proj, 'notes', 'gpu_tests'); os.makedirs(nd, exist_ok=True)
qf, sf = nd + '/queue.json', nd + '/status.json'
Q = json.load(open(qf)) if os.path.exists(qf) else []; S = json.load(open(sf)) if os.path.exists(sf) else {'results': {}}
def fp(e):
    h = hashlib.sha1(open(os.path.join(nd, e['file']), 'rb').read())
    for an in e.get('assets', []): h.update(open(os.path.join(nd, 'assets', an), 'rb').read())
    return h.hexdigest()[:12]
def proven(e): r = S['results'].get(e['name']); return bool(r and r.get('pass') and r.get('fingerprint') == fp(e))
def opt(k, d=None): return a[a.index(k) + 1] if k in a else d
if cmd == 'add':
    name = a[2]; why = opt('--why', ''); tmo = int(opt('--timeout', 600)); lib = opt('--lib'); fl = opt('--file')
    if not why: sys.exit('--why "what this proves" is required: Joey reads it')
    src = fl or os.path.join(repo_root(), 'skills', 'shorts-studio', 'library', 'gpu-tests', lib + '.py')
    if not os.path.exists(src): sys.exit(f'test file not found: {src}')
    shutil.copy(src, f'{nd}/{name}.py'); assets = []
    for i, x in enumerate(a):
        if x == '--asset':
            os.makedirs(nd + '/assets', exist_ok=True); shutil.copy(a[i + 1], nd + '/assets/'); assets.append(os.path.basename(a[i + 1]))
    Q = [e for e in Q if e['name'] != name] + [{'name': name, 'why': why, 'file': name + '.py', 'timeout': tmo, 'assets': assets, 'runtime': 'cpu' if '--cpu' in a else 'gpu'}]
    json.dump(Q, open(qf, 'w'), indent=1); print('queued', name)
elif cmd == 'list':
    for e in Q: print(('PROVEN ' if proven(e) else 'PENDING'), '[' + e.get('runtime', 'gpu') + ']', e['name'], '-', e['why'])
    print(f'{sum(not proven(e) for e in Q)} pending, {sum(proven(e) for e in Q)} proven')
elif cmd == 'runtime':
    # which Colab runtime the pending tests need: prints gpu if any pending test needs the T4, else cpu
    pend = [e for e in Q if not proven(e)]; print('gpu' if any(e.get('runtime', 'gpu') == 'gpu' for e in pend) else 'cpu')
elif cmd == 'bundle':
    pend = [e for e in Q if not proven(e)]
    if not pend: sys.exit('nothing pending: all queued tests are proven')
    tests = [{'name': e['name'], 'why': e['why'], 'timeout': e['timeout'], 'fingerprint': fp(e), 'code': open(f"{nd}/{e['file']}").read(), 'assets': {x: base64.b64encode(open(f'{nd}/assets/{x}', 'rb').read()).decode() for x in e.get('assets', [])}} for e in pend]
    tpl = open(os.path.join(HERE, 'gpu_testbundle_template.py')).read(); out = os.path.join(proj, 'visuals', 'gpu_testbundle.py'); os.makedirs(os.path.dirname(out), exist_ok=True)
    b = base64.b64encode(json.dumps(tests).encode()).decode()
    if len(b) > 60 * 1048576: sys.exit('assets too big for one job (60 MB limit): shrink them')
    open(out, 'w').write(tpl.replace('@@TESTS@@', b)); print(f'bundle: {out} ({len(tests)} tests, {os.path.getsize(out)/1048576:.1f} MB)')
elif cmd == 'record':
    job = a[2]; rp = f"{os.environ.get('COLAB_BRIDGE_DIR', '/tmp/gpu-mailbox')}/results/{job}/files/report.json"
    if not os.path.exists(rp): sys.exit(f'no report at {rp} (git pull the bridge clone; check the job output)')
    rep = json.load(open(rp)); S['results'].update(rep['results']); S['last_job'] = job; json.dump(S, open(sf, 'w'), indent=1)
    shutil.copy(rp, f'{nd}/report-{job}.json'); md = rp[:-4] + 'md'
    if os.path.exists(md): shutil.copy(md, f'{nd}/report-{job}.md')
    bad = [n for n, r in rep['results'].items() if not r['pass']]
    print('recorded:', len(rep['results']), 'tests,', len(bad), 'failed' + (': ' + ', '.join(bad) if bad else ''))
    for n in bad: print(f'--- {n}\n{rep["results"][n]["output_tail"][-700:]}')
    sys.exit(1 if bad else 0)
elif cmd == 'status':
    pend = [e['name'] for e in Q if not proven(e)]
    print('GPU TESTS CLEAN' if not pend else 'GPU TESTS NOT CLEAN: ' + ', '.join(pend)); sys.exit(1 if pend else 0)
else: sys.exit(__doc__)
