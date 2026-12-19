#!/usr/bin/env python3
"""voice.py - script.json -> voice.wav + timeline.json (exact line times, estimated word times).
Each line is synthesised on its own, so a line's start and end are exact; words inside a line are estimated (about 60-80 ms).
Run: python3 build/voice.py   (from the project folder)"""
import json, os, sys, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
LAB = os.path.abspath(os.path.join(ROOT, "../../skills/shorts-studio/engines/soundlab"))
sys.path.insert(0, LAB)
import voice as V
from dsp import SR, write_wav
from scipy import signal

def main():
    sc = json.load(open(os.path.join(ROOT, "script/script.json")))
    k = V.kokoro(); voice = sc["voice"]
    t = 0.30                                   # lead-in before the first word
    parts = [np.zeros(int(t * V.KSR))]
    lines, words = [], []
    for ln in sc["lines"]:
        pre = ln.get("pre", 0.2)
        parts.append(np.zeros(int(pre * V.KSR))); t += pre
        y, _ = k.create(ln["text"], voice=voice, speed=ln.get("speed", 1.0), lang="en-us")
        y = np.asarray(y, float)
        y, _off = V.trim(y, pad=0.03)
        ws = V.align(V.split_words(ln["text"]), y, V.KSR, t)
        lines.append(dict(id=ln["id"], beat=ln["beat"], emo=ln["emo"], text=ln["text"], start=round(t, 3), end=round(t + len(y) / V.KSR, 3), stress=ln.get("stress", [])))
        for i, w in enumerate(ws): w["line"] = ln["id"]; w["idx"] = i; words.append(w)
        parts.append(y); t += len(y) / V.KSR
    tail = 0.55
    parts.append(np.zeros(int(tail * V.KSR))); t += tail
    y = np.concatenate(parts)
    y48 = signal.resample_poly(y, SR, V.KSR)
    y48 = V.voice_chain(y48)
    os.makedirs(os.path.join(ROOT, "audio/voice"), exist_ok=True)
    write_wav(os.path.join(ROOT, "audio/voice/voice.wav"), np.stack([y48, y48]))
    meta = dict(voice=voice, duration=round(len(y48) / SR, 3), lines=lines, words=words)
    json.dump(meta, open(os.path.join(ROOT, "audio/voice/timeline.json"), "w"), indent=1)
    print("duration", meta["duration"], "s;", len(lines), "lines;", len(words), "words")
    for l in lines: print(f'{l["start"]:6.2f}-{l["end"]:6.2f}  {l["id"]}  {l["text"]}')

if __name__ == "__main__":
    main()
