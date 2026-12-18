"""Install Blender on Colab and prove GPU rendering works."""
import glob
import os
import re
import subprocess
import sys
import time
import urllib.request

T0 = time.time()
ROOT = "/content/blender_app"
MARK = "/content/blender_path.txt"


def sh(cmd, timeout=900):
    print("$", cmd, flush=True)
    p = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=timeout)
    if p.stdout.strip():
        print(p.stdout[-2500:])
    if p.stderr.strip():
        print("stderr:", p.stderr[-1500:])
    return p


sh("nvidia-smi --query-gpu=name,memory.used,memory.total --format=csv")
sh("head -2 /etc/os-release; python3 --version; df -h /content | tail -1; free -g | head -2; nproc")
sh("apt-get update -qq && apt-get install -y -qq libxi6 libxxf86vm1 libxfixes3 libxrender1 "
   "libgl1 libxkbcommon0 libsm6 libegl1 libxext6 libxkbcommon-x11-0 xz-utils 2>&1 | tail -3")

blender = None
if os.path.exists(MARK):
    cand = open(MARK).read().strip()
    if os.path.exists(cand):
        blender = cand
        print("Blender already installed:", blender)

if not blender:
    BASE = "https://download.blender.org/release/"
    url = None
    for series in ["Blender4.5", "Blender4.2"]:
        try:
            idx = urllib.request.urlopen(BASE + series + "/", timeout=40).read().decode()
        except Exception as e:  # noqa: BLE001
            print("index failed", series, e)
            continue
        files = re.findall(r'href="(blender-([\d.]+)-linux-x64\.tar\.xz)"', idx)
        if files:
            files.sort(key=lambda f: [int(x) for x in f[1].split(".")])
            url = BASE + series + "/" + files[-1][0]
            break
    print("download url:", url)
    if not url:
        sys.exit("could not find a Blender download")
    tar = "/content/blender_dl.tar.xz"
    sh(f"wget -q -O {tar} {url} && ls -la {tar}", timeout=1200)
    os.makedirs(ROOT, exist_ok=True)
    sh(f"tar -xf {tar} -C {ROOT} && rm -f {tar}", timeout=1200)
    found = glob.glob(ROOT + "/*/blender")
    if not found:
        sys.exit("blender binary not found after extract")
    blender = found[0]
    open(MARK, "w").write(blender)
print("blender:", blender, "elapsed", round(time.time() - T0, 1), "s")

probe = r'''
import bpy, time
print("BLENDER", bpy.app.version_string)
prefs = bpy.context.preferences.addons["cycles"].preferences
for kind in ("OPTIX", "CUDA"):
    try:
        prefs.compute_device_type = kind
        prefs.get_devices()
        devs = [(d.name, d.type, d.use) for d in prefs.devices]
        print(kind, devs)
        if any(d.type == kind for d in prefs.devices):
            for d in prefs.devices:
                d.use = d.type == kind
            break
    except Exception as e:
        print(kind, "failed", e)
sc = bpy.context.scene
sc.render.engine = "CYCLES"
sc.cycles.device = "GPU"
sc.cycles.samples = 64
sc.render.resolution_x = sc.render.resolution_y = 384
bpy.ops.mesh.primitive_monkey_add(location=(0, 0, 0))
bpy.ops.object.shade_smooth()
bpy.ops.object.light_add(type="AREA", location=(3, -3, 4))
bpy.context.object.data.energy = 600
bpy.ops.object.camera_add(location=(0, -5, 0.5), rotation=(1.5708, 0, 0))
sc.camera = bpy.context.object
import os
sc.render.filepath = os.path.join(os.environ["JOB_OUT"], "probe.png")
t = time.time()
bpy.ops.render.render(write_still=True)
print("PROBE RENDER seconds", round(time.time() - t, 2))
'''
open("/content/probe_blender.py", "w").write(probe)
p = sh(f"{blender} -b --factory-startup -P /content/probe_blender.py 2>&1 | tail -30", timeout=900)
print("total seconds", round(time.time() - T0, 1))
