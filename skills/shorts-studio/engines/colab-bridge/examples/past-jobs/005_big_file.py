"""Test job: one 30 MB file (should stay on Colab) and one small file (should come back)."""
import os

out = os.environ["JOB_OUT"]
with open(os.path.join(out, "big_30mb.bin"), "wb") as f:
    f.write(os.urandom(30 * 1024 * 1024))
with open(os.path.join(out, "small.txt"), "w") as f:
    f.write("small file stays in git\n")
print("wrote one 30 MB file and one small file")
