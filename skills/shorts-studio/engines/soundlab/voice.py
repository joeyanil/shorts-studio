#!/usr/bin/env python3
"""voice.py - offline neural narrator (Kokoro, 54 voices, free, runs on CPU) + per-word timings for captions.

  python3 voice.py --text "Line one. Line two." --voice am_michael --speed 1.05 --out work/voice.wav
  python3 voice.py --script script.txt --voice af_heart --out work/voice.wav       (one line per beat; blank line = longer pause)
  python3 voice.py --list-voices

Writes  <out>.wav (48 kHz mono, voice chain applied)  and  <out>.words.json:
  {"duration": 12.4, "lines": [{"text":..., "start":.., "end":..}], "words": [{"w":"Hello","start":0.31,"end":0.62}, ...]}
Word times are ESTIMATED (Kokoro does not expose them): each sentence is measured exactly, then split between its words by
syllable weight and snapped to real energy dips in the audio. Typically within ~60-80 ms: fine for pop-on captions.
If a recording of a real person is supplied instead, use captions.py --align on it.

Setup (once per session, ~1 min): bash scripts/setup.sh   (installs kokoro-onnx and downloads ~120 MB model from GitHub)
Voices: am_* / af_* = US male / female, bm_* / bf_* = UK.  Good defaults: am_michael (deadpan guy), af_heart (warm), am_adam (deep),
bm_george (British doc), af_bella (energetic), am_puck (playful).
"""
import argparse, json, os, re, sys
import numpy as np
from scipy import signal

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dsp import SR, hp, peq, write_wav, integrated, dbg, ns

CACHE = os.environ.get("KOKORO_DIR") or os.path.expanduser("~/.cache/shorts-studio/kokoro")
KSR = 24000
_k = None


def kokoro():
    global _k
    if _k is None:
        from kokoro_onnx import Kokoro
        m, v = os.path.join(CACHE, "kokoro.onnx"), os.path.join(CACHE, "voices.bin")
        if not (os.path.exists(m) and os.path.exists(v)):
            raise SystemExit(f"Kokoro model missing in {CACHE}. Run: bash scripts/setup.sh  (or set KOKORO_DIR)")
        _k = Kokoro(m, v)
    return _k


def syllables(w):
    w = re.sub(r"[^a-z]", "", w.lower())
    if not w:
        return 1
    g = re.findall(r"[aeiouy]+", w)
    n = len(g) - (1 if w.endswith("e") and len(g) > 1 and not w.endswith("le") else 0)
    return max(1, n)


def trim(x, thr_db=-42, pad=0.05):
    a = np.abs(x)
    idx = np.flatnonzero(a > dbg(thr_db) * max(a.max(), 1e-9))
    if len(idx) == 0:
        return x, 0.0
    i0, i1 = max(0, idx[0] - int(pad * KSR)), min(len(x), idx[-1] + int(pad * KSR))
    return x[i0:i1], i0 / KSR


def split_words(text):
    return re.findall(r"[A-Za-z0-9'’\-\.,!?%$&]+", text)


def align(words, y, sr, t0):
    """distribute words across audio y (mono at sr) using syllable weights, snapped to energy minima"""
    if not words:
        return []
    wts = []
    for w in words:
        base = 0.55 * syllables(w) + 0.12 * len(re.sub(r"\W", "", w))
        if re.search(r"[,;:]$", w): base += 0.35
        if re.search(r"[.!?]$", w): base += 0.5
        wts.append(base)
    cum = np.concatenate([[0], np.cumsum(wts)]) / sum(wts)
    dur = len(y) / sr
    env = np.convolve(np.abs(y), np.ones(int(0.012 * sr)) / int(0.012 * sr), "same")
    bounds = [0.0]
    for c in cum[1:-1]:
        t = c * dur
        lo, hi = int(max(0, t - 0.07) * sr), int(min(dur, t + 0.07) * sr)
        seg = env[lo:hi]
        bounds.append((lo + int(np.argmin(seg))) / sr if len(seg) else t)
    bounds.append(dur)
    bounds = np.maximum.accumulate(np.array(bounds))
    return [dict(w=w, start=round(t0 + bounds[i], 3), end=round(t0 + bounds[i + 1], 3)) for i, w in enumerate(words)]


def voice_chain(x, target_lufs=-16.0):
    """HP, gentle presence, light compression, loudness: makes TTS sit on top of music on a phone speaker"""
    x = hp(x, 85, 2)
    x = peq(x, 220, -1.5, 0.9)
    x = peq(x, 3200, 2.5, 0.8)
    env = np.sqrt(np.convolve(x ** 2, np.ones(int(0.02 * SR)) / int(0.02 * SR), "same")) + 1e-6
    db = 20 * np.log10(env)
    gr = np.where(db > -24, (db + 24) * (1 - 1 / 2.5), 0.0)           # 2.5:1 above -24 dB
    gr = signal.lfilter([1 - np.exp(-1 / (0.12 * SR))], [1, -np.exp(-1 / (0.12 * SR))], gr)
    y = x * 10 ** (-gr / 20)
    cur = integrated(np.stack([y, y]))
    return y * dbg(target_lufs - cur) if np.isfinite(cur) else y


def narrate(lines, voice="am_michael", speed=1.0, lang="en-us", pause=0.16, para_pause=0.42, trim_pad=0.04, lead=0.12):
    """lines: list of strings ('' = paragraph pause). Returns (audio mono @48k, meta dict)"""
    k = kokoro()
    out, words, linemeta, t = [], [], [], lead
    out.append(np.zeros(int(lead * KSR)))
    for ln in lines:
        if not ln.strip():
            gap = np.zeros(int(para_pause * KSR)); out.append(gap); t += para_pause; continue
        s, sr = k.create(ln.strip(), voice=voice, speed=speed, lang=lang)
        s = np.asarray(s, float)
        s, off = trim(s, pad=trim_pad)
        words.extend(align(split_words(ln), s, KSR, t))
        linemeta.append(dict(text=ln.strip(), start=round(t, 3), end=round(t + len(s) / KSR, 3)))
        out.append(s); t += len(s) / KSR
        out.append(np.zeros(int(pause * KSR))); t += pause
    y = np.concatenate(out)
    y48 = signal.resample_poly(y, SR, KSR)
    y48 = voice_chain(y48)
    return y48, dict(duration=round(len(y48) / SR, 3), voice=voice, speed=speed, lines=linemeta, words=words)


def character(x, semitones=0.0, speed=1.0):
    """cheap cartoon voice: resample pitch (changes speed too; compensate with `speed`). +4 chipmunk, -4 giant"""
    r = 2 ** (semitones / 12.0) * speed
    from fractions import Fraction
    f = Fraction(r).limit_denominator(100)
    return signal.resample_poly(x, f.denominator, f.numerator)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--text"); ap.add_argument("--script"); ap.add_argument("--voice", default="am_michael"); ap.add_argument("--speed", type=float, default=1.0)
    ap.add_argument("--out", default="voice.wav"); ap.add_argument("--lang", default="en-us"); ap.add_argument("--list-voices", action="store_true")
    ap.add_argument("--pause", type=float, default=0.16)
    a = ap.parse_args()
    if a.list_voices:
        print("\n".join(sorted(kokoro().get_voices()))); return
    if a.script:
        lines = open(a.script, encoding="utf-8").read().split("\n")
    elif a.text:
        lines = re.split(r"(?<=[.!?])\s+", a.text.strip())
    else:
        ap.error("give --text or --script")
    y, meta = narrate(lines, a.voice, a.speed, a.lang, a.pause)
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    write_wav(a.out, np.stack([y, y]))
    json.dump(meta, open(os.path.splitext(a.out)[0] + ".words.json", "w"), indent=1)
    print(f"voice {a.voice}: {meta['duration']} s, {len(meta['words'])} words -> {a.out}")


if __name__ == "__main__":
    main()
