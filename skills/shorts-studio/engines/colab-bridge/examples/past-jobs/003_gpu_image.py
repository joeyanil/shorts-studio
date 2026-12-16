"""Test job: draws a Julia-set image on the GPU (pure math, no model download)."""
import os
import time

import numpy as np
import torch
from PIL import Image

out = os.environ["JOB_OUT"]
dev = "cuda" if torch.cuda.is_available() else "cpu"
n, iters = 1024, 200
print("device:", dev)

if dev == "cuda":
    torch.cuda.synchronize()
t0 = time.time()

lin = torch.linspace(-1.5, 1.5, n, device=dev)
ys, xs = torch.meshgrid(lin, lin, indexing="ij")
z = torch.complex(xs, ys)
c = torch.complex(torch.tensor(-0.8, device=dev), torch.tensor(0.156, device=dev))
count = torch.zeros(n, n, device=dev)
for _ in range(iters):
    z = z * z + c
    alive = z.abs() <= 2
    count += alive
    z = torch.where(alive, z, torch.full_like(z, 2 + 0j))

if dev == "cuda":
    torch.cuda.synchronize()
elapsed = time.time() - t0
print(f"computed {n}x{n} x {iters} iterations in {elapsed * 1000:.1f} ms")

v = (count / iters).cpu().numpy()
r = (255 * np.sqrt(v)).astype(np.uint8)
g = (255 * v ** 1.5).astype(np.uint8)
b = (255 * (0.4 + 0.6 * np.sin(6 * v))).clip(0, 255).astype(np.uint8)
img = Image.fromarray(np.stack([r, g, b], axis=-1))
path = os.path.join(out, "julia.png")
img.save(path)
print("saved", path, os.path.getsize(path), "bytes")
