# One-time CHECK JOB for the Colab worker (submit with: python3 engines/colab-bridge/bridge.py run scripts/gpu/gpu_bench_job.py --name bench).
# Answers the open questions in docs/GPU.md "Not verified yet": does headless Chrome use the T4 for WebGL, does NVENC work,
# can Colab reach Hugging Face / npm / PyPI, is node present, how fast is a tiny render. Light: about 2-4 minutes. Prints one JSON.
import json, os, shutil, subprocess, sys, time, urllib.request
OUT = os.environ.get('JOB_OUT', 'out'); os.makedirs(OUT, exist_ok=True); R = {}
def sh(c, t=300):
    try:
        p = subprocess.run(c, shell=True, capture_output=True, text=True, timeout=t); return p.returncode, (p.stdout + p.stderr)[-600:]
    except Exception as e: return -1, str(e)[:200]
R['gpu'] = sh('nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv,noheader')[1].strip()
R['python'] = sys.version.split()[0]; R['node'] = shutil.which('node') or None; R['ffmpeg'] = bool(shutil.which('ffmpeg'))
R['cpus'] = os.cpu_count(); R['disk_free_gb'] = round(shutil.disk_usage('/').free / 1e9)
# network reach from Colab
net = {}
for k, u in {'huggingface': 'https://huggingface.co/hf-internal-testing/tiny-random-gpt2/resolve/main/config.json', 'pypi': 'https://pypi.org/simple/pip/', 'npm': 'https://registry.npmjs.org/left-pad', 'github_raw': 'https://raw.githubusercontent.com/joeyanil/Colab-GPU/main/README.md', 'modelscope': 'https://modelscope.cn'}.items():
    try: net[k] = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'x'}), timeout=15).status
    except Exception as e: net[k] = 'FAIL ' + str(e)[:60]
R['network'] = net
# NVENC
t = time.time(); rc, o = sh(f'ffmpeg -y -v error -f lavfi -i testsrc2=s=1080x1920:r=30:d=4 -c:v h264_nvenc -b:v 12M {OUT}/nvenc.mp4')
R['nvenc'] = {'ok': rc == 0, 'seconds': round(time.time() - t, 1), 'err': '' if rc == 0 else o}
# torch
try:
    import torch; R['torch'] = {'version': torch.__version__, 'cuda': torch.cuda.is_available()}
except Exception as e: R['torch'] = 'FAIL ' + str(e)[:80]
# headless Chrome: which WebGL renderer does it get with GPU flags vs software?
try:
    try: import playwright
    except ImportError: sh(f'{sys.executable} -m pip install -q playwright')
    sh(f'{sys.executable} -m playwright install --with-deps chromium', 600)
    from playwright.sync_api import sync_playwright
    html = "<canvas id=c></canvas><script>const g=document.getElementById('c').getContext('webgl2')||document.getElementById('c').getContext('webgl');const e=g&&g.getExtension('WEBGL_debug_renderer_info');window.R=g?(e?g.getParameter(e.UNMASKED_RENDERER_WEBGL):g.getParameter(g.RENDERER)):'no webgl'</script>"
    open('/tmp/gl.html', 'w').write(html); gl = {}
    with sync_playwright() as p:
        for name, args in {'default': [], 'gpu_flags': ['--enable-gpu', '--ignore-gpu-blocklist'], 'angle_vulkan': ['--enable-gpu', '--ignore-gpu-blocklist', '--use-angle=vulkan', '--enable-features=Vulkan'], 'angle_egl': ['--enable-gpu', '--ignore-gpu-blocklist', '--use-gl=angle', '--use-angle=gl-egl']}.items():
            try:
                b = p.chromium.launch(args=args); pg = b.new_page(); pg.goto('file:///tmp/gl.html'); gl[name] = pg.evaluate('window.R'); b.close()
            except Exception as e: gl[name] = 'FAIL ' + str(e)[:80]
    R['webgl_renderer_by_flags'] = gl
except Exception as e: R['webgl_renderer_by_flags'] = 'FAIL ' + str(e)[:120]
json.dump(R, open(OUT + '/bench.json', 'w'), indent=1); print(json.dumps(R, indent=1))
print('RESULT: DONE bench (paste into docs/GPU.md "Verified on Colab")')
