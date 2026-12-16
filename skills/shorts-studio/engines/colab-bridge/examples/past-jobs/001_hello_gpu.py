"""Test job: checks the GPU, PyTorch and ffmpeg. No video, nothing heavy."""
import json
import os
import shutil
import subprocess
import time

out = os.environ.get("JOB_OUT", ".")
result = {}

print("=== nvidia-smi ===")
try:
    print(subprocess.run(["nvidia-smi"], capture_output=True, text=True, timeout=30).stdout)
except Exception as e:  # noqa: BLE001
    print("nvidia-smi failed:", e)

try:
    import torch

    result["torch"] = torch.__version__
    result["cuda_available"] = torch.cuda.is_available()
    if torch.cuda.is_available():
        result["device"] = torch.cuda.get_device_name(0)
        result["vram_gb"] = round(torch.cuda.get_device_properties(0).total_memory / 1e9, 1)
        n = 4096
        a = torch.randn(n, n, device="cuda")
        b = torch.randn(n, n, device="cuda")
        torch.cuda.synchronize()
        t = time.time()
        for _ in range(10):
            a @ b
        torch.cuda.synchronize()
        result["gpu_matmul_4096_ms"] = round((time.time() - t) / 10 * 1000, 2)
    a = torch.randn(2048, 2048)
    b = torch.randn(2048, 2048)
    t = time.time()
    for _ in range(3):
        a @ b
    result["cpu_matmul_2048_ms"] = round((time.time() - t) / 3 * 1000, 2)
except Exception as e:  # noqa: BLE001
    result["torch_error"] = repr(e)

ffmpeg = shutil.which("ffmpeg")
result["ffmpeg"] = ffmpeg
if ffmpeg:
    first = subprocess.run([ffmpeg, "-version"], capture_output=True, text=True).stdout.splitlines()
    result["ffmpeg_version"] = first[0] if first else "unknown"

print(json.dumps(result, indent=2))
with open(os.path.join(out, "gpu_check.json"), "w") as f:
    json.dump(result, f, indent=2)
print("hello from the Colab GPU worker")
