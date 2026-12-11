#!/usr/bin/env python3
"""kokoro_rec.py [shorts-studio addition]: free offline voices for cartoon-shorts.

cartoon-shorts voices lines with OpenAI (paid key), macOS say, espeak-ng, or YOUR recordings in <episode>/rec/line_NN.wav.
This script writes those recordings with Kokoro (our engines/soundlab/voice.py), so a short can have a decent neural voice with no key:

  python3 kokoro_rec.py <episode dir> [--voice am_michael] [--speed 1.05]          # every line's "say" text -> rec/line_NN.wav
  (a line may carry its own  "kokoro": {"voice": "af_bella", "speed": 1.1}  in short.json to cast characters)

Then set  "voice": {"engine": "file", "dir": "rec"}  in short.json (new_episode.py --voice file does this) and run engine/audio.py as usual.
Line numbers are 0-based, like audio.py's i. Needs: pip install kokoro-onnx + the model in ~/.cache/shorts-studio/kokoro (see scripts/setup.sh of shorts-studio).
Voices: am_* / af_* US male/female, bm_* / bf_* UK. Cast different characters with different voices; use --speed 1.1-1.2 to match the cartoon-shorts tempo (it also applies atempo 1.2-1.35 itself from short.json "tempo": keep Kokoro near 1.0 to avoid double speed).
"""
import argparse, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
SOUNDLAB = os.environ.get("SOUNDLAB") or os.path.join(HERE, "..", "..", "..", "engines", "soundlab")
sys.path.insert(0, SOUNDLAB)
import numpy as np
import voice as V                      # engines/soundlab/voice.py
from dsp import write_wav

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("episode"); ap.add_argument("--voice", default="am_michael"); ap.add_argument("--speed", type=float, default=1.0)
    ap.add_argument("--lang", default="en-us")
    a = ap.parse_args()
    sj = os.path.join(a.episode, "short.json")
    spec = json.load(open(sj))
    rec = os.path.join(a.episode, spec.get("voice", {}).get("dir", "rec"))
    os.makedirs(rec, exist_ok=True)
    for i, ln in enumerate(spec["lines"]):
        k = ln.get("kokoro", {})
        y, meta = V.narrate([ln["say"]], voice=k.get("voice", a.voice), speed=k.get("speed", a.speed), lang=k.get("lang", a.lang), lead=0.0)
        p = os.path.join(rec, f"line_{i:02d}.wav")
        write_wav(p, y)
        print(f"line {i:02d}  {meta['duration']:.2f}s  {k.get('voice', a.voice)}  {ln['say'][:60]}")
    print("recordings in", rec)

if __name__ == "__main__":
    main()
