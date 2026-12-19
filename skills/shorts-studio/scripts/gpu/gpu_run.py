#!/usr/bin/env python3
"""gpu_run.py PROJECT_DIR [--recipe ...] [--max-resubmits 6] [--timeout 1750]
Pack (gate-checked) -> check worker -> submit to Colab -> wait -> re-submit while the job says PARTIAL -> fetch + verify.
Needs GITHUB_TOKEN in the environment. Everything heavy happens on Colab; here it is only waiting and checking."""
import os, re, subprocess, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from gpu_lib import *
a = sys.argv[1:]
if not a: sys.exit(__doc__)
proj = os.path.abspath(a[0]); rec = os.path.join(proj, 'visuals', 'gpu_recipe.json'); maxre = 6; tmo = 1750
if '--recipe' in a: rec = os.path.abspath(a[a.index('--recipe') + 1])
if '--max-resubmits' in a: maxre = int(a[a.index('--max-resubmits') + 1])
if '--timeout' in a: tmo = int(a[a.index('--timeout') + 1])
r = load_recipe(rec); job = os.path.join(proj, 'visuals', 'colab_job.py')
x = subprocess.run([sys.executable, os.path.join(HERE, 'pack_job.py'), proj, '--recipe', rec, '--out', job])
if x.returncode: sys.exit(x.returncode)
BR = os.environ.get('COLAB_BRIDGE_DIR', '/tmp/gpu-mailbox')
# runtime: recipe field "runtime" = "cpu" (RAM/CPU render, x264, no GPU needed) | "gpu" (needs the T4: NVENC, GPU WebGL, AI models) | "either" (default: use whatever runs, GPU preferred)
rt = r.get('runtime', 'either'); need = {'gpu': 'gpu', 'cpu': 'cpu'}.get(rt)
x = subprocess.run(['sh', os.path.join(HERE, 'gpu_connect.sh')] + (['--need', need] if need else []))
if x.returncode in (3, 4): sys.exit(ask_joey(x.returncode, need) + ' Nothing was lost; run this again afterwards.')
if x.returncode: sys.exit(x.returncode)
for attempt in range(1, maxre + 2):
    rc, out = run_bridge(['run', job, '--name', r['name'], '--project', os.path.basename(proj), '--timeout', str(tmo)] + (['--gpu'] if rt == 'gpu' else ['--cpu']), BR)
    class p: returncode = rc
    m = re.search(r'== (\d{3}_[A-Za-z0-9_]+): state=(\w+)', out); jobid = m.group(1) if m else None
    if p.returncode == 2: sys.exit('timed out waiting; the job may still be running. Check: python3 engines/colab-bridge/bridge.py status, then watch/gpu_fetch.py <jobid>')
    if p.returncode == 1 or (m and m.group(2) != 'ok'): sys.exit(f'job failed (see traceback above). Fix the cause, run preflight again, resubmit. Job: {jobid}')
    if 'RESULT: DONE' in out: break
    if 'RESULT: PARTIAL' in out: print(f'partial render, resubmitting (attempt {attempt}/{maxre})'); continue
    sys.exit('job ended without a RESULT line; read the output above')
else: sys.exit('still partial after the allowed resubmits: lower quality/length or increase --max-resubmits')
sys.exit(subprocess.run([sys.executable, os.path.join(HERE, 'gpu_fetch.py'), proj, jobid, '--recipe', rec]).returncode)
