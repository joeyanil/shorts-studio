"""Test job: tiny and instant. Reports the Colab machine's CPU, RAM and disk."""
import json
import os
import platform
import shutil
import sys
import time

out = os.environ["JOB_OUT"]
info = {
    "epoch": time.time(),
    "python": sys.version.split()[0],
    "cpus": os.cpu_count(),
    "platform": platform.platform(),
}
try:
    with open("/proc/meminfo") as f:
        kb = int([l for l in f if l.startswith("MemTotal")][0].split()[1])
    info["ram_total_gb"] = round(kb / 1e6, 1)
except Exception as e:  # noqa: BLE001
    info["ram_error"] = repr(e)
try:
    info["disk_free_gb"] = round(shutil.disk_usage("/content").free / 1e9, 1)
except Exception as e:  # noqa: BLE001
    info["disk_error"] = repr(e)

print(json.dumps(info, indent=2))
with open(os.path.join(out, "info.json"), "w") as f:
    json.dump(info, f, indent=2)
