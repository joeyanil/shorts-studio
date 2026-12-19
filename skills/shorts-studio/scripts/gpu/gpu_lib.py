"""Shared helpers for the gpu/ scripts (stdlib only)."""
import hashlib, json, os, subprocess, sys
def repo_root():
    d = os.path.abspath(os.getcwd())
    while d != '/':
        if os.path.isdir(os.path.join(d, 'skills', 'shorts-studio')): return d
        d = os.path.dirname(d)
    sys.exit('run inside the shorts-studio repo')
def load_recipe(path):
    r = json.load(open(path))
    need = ['name', 'kind', 'w', 'h', 'duration']
    miss = [k for k in need if k not in r]
    if miss: sys.exit(f'recipe {path}: missing {miss}')
    if int(r['w']) % 2 or int(r['h']) % 2: sys.exit('w and h must be even numbers (h264)')
    if r['kind'] == 'html' and 'entry' not in r: sys.exit('recipe kind html needs "entry"')
    if r['kind'] == 'three3d' and 'film' not in r: sys.exit('recipe kind three3d needs "film"')
    if r['kind'] not in ('html', 'three3d'): sys.exit('kind must be html or three3d')
    return r
def payload_files(project_dir, r):
    """Files (absolute path -> path inside payload) that travel to Colab."""
    out = {}
    base = os.path.join(project_dir, 'visuals')
    if r['kind'] == 'html':
        for rel in [r['entry']] + r.get('files', []):
            p = os.path.join(base, rel)
            if os.path.isdir(p):
                for dp, dn, fn in os.walk(p):
                    for f in fn: out[os.path.join(dp, f)] = os.path.relpath(os.path.join(dp, f), base)
            else: out[p] = rel
    else:
        eng = os.path.join(repo_root(), 'skills', 'shorts-studio', 'engines', 'three3d', 'engine')
        skip = {'node_modules', 'frames', 'work', '.git'}
        for dp, dn, fn in os.walk(eng):
            dn[:] = [d for d in dn if d not in skip]
            for f in fn: out[os.path.join(dp, f)] = os.path.join('engine', os.path.relpath(os.path.join(dp, f), eng))
        film = os.path.join(base, r['film'] + '.js')           # project's own film overrides/extends the engine's films
        if os.path.exists(film): out[film] = os.path.join('engine', 'films', r['film'] + '.js')
        for rel in r.get('files', []):
            p = os.path.join(base, rel); out[p] = os.path.join('engine', rel) if not os.path.isabs(rel) else rel
    if r.get('audio'):
        a = os.path.join(project_dir, r['audio']) if os.path.exists(os.path.join(project_dir, r['audio'])) else os.path.join(base, r['audio'])
        out[a] = r['audio']
    if r.get('captions'):
        c = os.path.join(project_dir, r['captions']) if os.path.exists(os.path.join(project_dir, r['captions'])) else os.path.join(base, r['captions'])
        out[c] = r['captions']
    return out
def fingerprint(project_dir, r):
    h = hashlib.sha1(json.dumps(r, sort_keys=True).encode())
    for p in sorted(payload_files(project_dir, r)):
        try: h.update(open(p, 'rb').read())
        except OSError: h.update(b'MISSING' + p.encode())
    return h.hexdigest()
def run(*c, **k): return subprocess.run(c, capture_output=True, text=True, **k)


def run_bridge(args, mailbox=None):
    """Run engines/colab-bridge/bridge.py (the mailbox is the gpu-mailbox branch of shorts-studio), STREAMING its output
    line by line (live progress) and returning (returncode, whole_output)."""
    import subprocess, sys, os
    here = os.path.dirname(os.path.abspath(__file__))
    bridge = os.path.normpath(os.path.join(here, '..', '..', 'engines', 'colab-bridge', 'bridge.py'))
    env = dict(os.environ, MAILBOX_DIR=mailbox or os.environ.get('COLAB_BRIDGE_DIR', '/tmp/gpu-mailbox'), PYTHONUNBUFFERED='1')
    p = subprocess.Popen([sys.executable, bridge, *args], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, env=env)
    out = []
    for line in p.stdout:
        print(line, end='', flush=True); out.append(line)
    p.wait()
    return p.returncode, ''.join(out)

def ask_joey(code, need):
    """one standard sentence per situation; Joey only has to follow it"""
    if code == 3:
        return 'Colab worker not confirmed. Ask Joey: "Please run the Colab notebook now ' + ('with the GPU runtime (T4)' if need == 'gpu' else 'with the CPU-only runtime, no GPU needed') + '".'
    if code == 4:
        return 'Colab is running but CPU-only, and this step needs the GPU. Ask Joey: "Please restart the Colab notebook with the GPU runtime (Runtime > Change runtime type > T4 GPU) and run the cell again."'
    return 'connect failed (exit %s)' % code
