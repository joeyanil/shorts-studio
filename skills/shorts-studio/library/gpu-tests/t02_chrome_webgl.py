# TEST t02_chrome_webgl: does headless Chrome get a REAL GPU for WebGL (matters for the 3D engine) or software? Decides GPU=1 for three3d.
from gputest_helpers import *
pip("playwright"); sh("python3 -m playwright install --with-deps chromium 2>&1 | tail -2")
code = r'''
from playwright.sync_api import sync_playwright
import sys
for name, args in {"default":[], "gpu":["--use-gl=angle","--use-angle=gl","--enable-gpu","--ignore-gpu-blocklist"], "egl":["--use-gl=egl","--ignore-gpu-blocklist"]}.items():
    try:
        with sync_playwright() as p:
            b = p.chromium.launch(args=args); pg = b.new_page()
            pg.set_content("<canvas id=c></canvas>")
            r = pg.evaluate("""()=>{const g=document.getElementById('c').getContext('webgl');if(!g)return 'NO WEBGL';const e=g.getExtension('WEBGL_debug_renderer_info');return e?g.getParameter(e.UNMASKED_RENDERER_WEBGL):'webgl but unknown'}""")
            print(name, "->", r); b.close()
    except Exception as ex: print(name, "ERROR", str(ex)[:150])
'''
open("/tmp/webgl.py","w").write(code); sh("python3 /tmp/webgl.py")
note("Look for NVIDIA in a line = real GPU WebGL. SwiftShader/llvmpipe = software (still fine, just slower).")
