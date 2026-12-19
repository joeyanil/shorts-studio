#!/usr/bin/env python3
"""gpu_session.py PROJECT [--tests-only] [--dry]
ONE-SESSION FLOW (Joey 2026-12-17; since 2026-12-19 the test step is OPTIONAL: with an empty queue this goes straight to production). Run it only when the sandbox part is 100% finished and Joey has started the Colab cell.
  1  run every queued GPU test in ONE job (gpu_queue.py bundle -> Colab -> record)
  2  any failure: stop here (exit 4). Fix it in the sandbox, re-run this script; Colab can stay on, no new cell needed
  3  all clean: continue straight into production (gpu_run.py: gate, render on Colab, fetch, verify)
Needs GITHUB_TOKEN in the environment."""
import os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); a = sys.argv[1:]
if not a: sys.exit(__doc__)
proj = os.path.abspath(a[0]); BR = os.environ.get('COLAB_BRIDGE_DIR', '/tmp/gpu-mailbox'); py = sys.executable
def Q(*c): return subprocess.run([py, os.path.join(HERE, 'gpu_queue.py'), c[0], proj, *c[1:]])
if Q('status').returncode:
    if Q('bundle').returncode: sys.exit(1)
    if '--dry' in a: sys.exit('dry run: bundle built, nothing sent')
    need = subprocess.run([py, os.path.join(HERE, 'gpu_queue.py'), 'runtime', proj], capture_output=True, text=True).stdout.strip() or 'gpu'
    sys.path.insert(0, HERE); from gpu_lib import run_bridge, ask_joey
    r = subprocess.run(['sh', os.path.join(HERE, 'gpu_connect.sh'), '--need', need])
    if r.returncode in (3, 4): sys.exit(ask_joey(r.returncode, need) + ' Then run this again.')
    if r.returncode: sys.exit(r.returncode)
    rc, out = run_bridge(['run', os.path.join(proj, 'visuals', 'gpu_testbundle.py'), '--name', os.path.basename(proj)[-24:].replace('-', '_') + '_tests', '--project', os.path.basename(proj), '--timeout', '1750', '--gpu' if need == 'gpu' else '--cpu'], BR)
    m = re.search(r'== (\d{3}_[A-Za-z0-9_]+): state=(\w+)', out)
    if not m or m.group(2) != 'ok': sys.exit('test job did not finish ok (see output): fix and re-run')
    if Q('record', m.group(1)).returncode: sys.exit(4)
    print('GPU TESTS CLEAN')
else: print('GPU tests already proven for the current code')
if '--tests-only' in a or '--dry' in a: sys.exit(0)
sys.exit(subprocess.run([py, os.path.join(HERE, 'gpu_run.py'), proj]).returncode)
