#!/usr/bin/env python3
"""doctor.py: check that the sandbox can run shorts-studio. Prints OK/MISSING per item and what to do. Read-only: installs nothing.
Usage: python3 scripts/doctor.py
"""
import importlib, os, shutil, subprocess, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
bad = 0

def line(ok, name, note=""):
    global bad
    if not ok: bad += 1
    print(f"  {'OK     ' if ok else 'MISSING'} {name}" + (f"  ({note})" if note else ""))

def run(cmd):
    try: return subprocess.run(cmd, capture_output=True, text=True, timeout=20).stdout.strip().split("\n")[0]
    except Exception: return ""

print("tools")
ff = shutil.which("ffmpeg"); line(bool(ff), "ffmpeg", run(["ffmpeg", "-version"])[:40] if ff else "needed for every render/mux")
line(bool(shutil.which("ffprobe")), "ffprobe")
nd = shutil.which("node"); line(bool(nd), "node", run(["node", "-v"]) if nd else "needs 20+ (22 recommended)")
chrome = next((p for p in ("/usr/bin/google-chrome", "/usr/bin/chromium", shutil.which("google-chrome") or "") if p and os.path.exists(p)), "")
line(bool(chrome), "chrome", chrome or "needed for HTML/three.js engines; Playwright's chromium also works")
if ff:
    filt = run(["ffmpeg", "-hide_banner", "-filters"]) and subprocess.run(["ffmpeg", "-hide_banner", "-filters"], capture_output=True, text=True).stdout
    for f in ("drawtext", "subtitles", "loudnorm", "ebur128"):
        line(f in filt, f"ffmpeg filter {f}")

print("python packages")
for m in ("numpy", "scipy", "PIL", "soundfile", "soxr", "kokoro_onnx"):
    try: importlib.import_module(m); line(True, m)
    except Exception: line(False, m, "bash scripts/setup.sh")

print("voice model")
K = os.environ.get("KOKORO_DIR") or os.path.expanduser("~/.cache/shorts-studio/kokoro")
for f, size in (("kokoro.onnx", 90e6), ("voices.bin", 25e6)):
    p = os.path.join(K, f); line(os.path.exists(p) and os.path.getsize(p) > size, f, p)

print("skill content")
for p in ("engines/three3d/engine/main.js", "engines/soundlab/soundlab.py", "scripts/assemble.py", "scripts/captions.py", "assets/sfx/manifest.json", "SKILL.md"):
    line(os.path.exists(os.path.join(ROOT, p)), p)

print("node engines installed (optional: only the ones you will use)")
for p in ("engines/three3d", "vendor/cartoon-shorts", "vendor/motionmaxxing", "vendor/lemo-opuscar", "vendor/claude-animated-shorts"):
    d = os.path.join(ROOT, p)
    if os.path.isdir(d): print(f"  {'installed' if os.path.isdir(os.path.join(d, 'node_modules')) else 'not installed'}  {p}   (bash scripts/setup.sh --only {os.path.basename(p)})")

print("\nenv for engines: CHROME_PATH=/usr/bin/google-chrome  CHROME_BIN=/usr/bin/google-chrome REMOTION_GL=swangle  PLAYWRIGHT_CHROME=/usr/bin/google-chrome  LEMO_ANGLE=swiftshader  LEMO_OLD_FFMPEG=1")
print("blocked in the sandbox: Hugging Face (no Whisper), github.com/google/fonts, YouTube/TikTok/IG downloads, most CDNs, apt. Reachable: GitHub releases/clone, npm, PyPI, crates.io.")
print("ALL GOOD" if bad == 0 else f"{bad} item(s) missing: fix with `bash scripts/setup.sh`, then rerun doctor")
sys.exit(0 if bad == 0 else 1)
