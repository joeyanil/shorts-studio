#!/usr/bin/env python3
"""pack_job.py PROJECT_DIR [--recipe visuals/gpu_recipe.json] [--out visuals/colab_job.py]
Builds the self-contained Colab job (payload + recipe + colab_render_template.py). Refuses unless preflight passed,
someone LOOKED at the stills (--confirm-looked) and nothing changed since."""
import base64, io, json, os, sys, tarfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gpu_lib import *
a = sys.argv[1:]
if not a: sys.exit(__doc__)
proj = os.path.abspath(a[0]); rec = os.path.join(proj, 'visuals', 'gpu_recipe.json'); out = os.path.join(proj, 'visuals', 'colab_job.py')
if '--recipe' in a: rec = os.path.abspath(a[a.index('--recipe') + 1])
if '--out' in a: out = os.path.abspath(a[a.index('--out') + 1])
r = load_recipe(rec); pf = os.path.join(proj, 'notes', 'preflight.json')
if not os.path.exists(pf): sys.exit('GATE: run preflight_gpu.py first')
d = json.load(open(pf))
if not d.get('ok'): sys.exit('GATE: preflight did not pass')
if d.get('fingerprint') != fingerprint(proj, r): sys.exit('GATE: files changed since preflight; run it again')
if not d.get('looked'): sys.exit('GATE: view notes/preflight/contact.jpg, then run preflight_gpu.py --confirm-looked "..."')
qf = os.path.join(proj, 'notes', 'gpu_tests', 'queue.json')
# Joey 2026-12-19: no mandatory Colab test phase. The queue gate only applies if GPU_REQUIRE_TESTS=1 is set (optional, for risky new model ideas).
if os.environ.get('GPU_REQUIRE_TESTS') == '1' and os.path.exists(qf) and json.load(open(qf)):
    import subprocess
    x = subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'gpu_queue.py'), 'status', proj], capture_output=True, text=True)
    if x.returncode: sys.exit('GATE: queued GPU tests are not all proven yet (' + x.stdout.strip() + '). Run scripts/gpu/gpu_session.py: tests first, then production.')
files = payload_files(proj, r); buf = io.BytesIO()
with tarfile.open(fileobj=buf, mode='w:gz', compresslevel=9) as t:
    for p, arc in sorted(files.items()): t.add(p, arcname=arc)
b = base64.b64encode(buf.getvalue()).decode()
if len(b) > 90 * 1048576: sys.exit(f'job would be {len(b)/1048576:.0f} MB (GitHub limit 100 MB): trim the payload')
tpl = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'colab_render_template.py')).read()
open(out, 'w').write(tpl.replace('@@PAYLOAD@@', b).replace('@@RECIPE@@', json.dumps(r)))
print(f'job written: {out}  ({os.path.getsize(out)/1048576:.1f} MB, {len(files)} files)')
