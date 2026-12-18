"""Tiny helper a Colab job can import (the worker puts this folder on PYTHONPATH):
    from gpu_progress import progress
    progress(42, "drawing frame 380/900")
Same as printing a line `PROGRESS 42% drawing frame 380/900` - the worker turns it into live progress Claude can watch."""
import sys


def progress(pct, msg=""):
    print(f"PROGRESS {float(pct):g}% {msg}".rstrip(), flush=True)
