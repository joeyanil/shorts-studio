"""sfxlib.py - every sound effect a short needs, one door.

    from sfxlib import sfx, list_sfx
    x = sfx("boing", seed=2)            # synthesized (always available, cartoon / UI / hits / foley)
    x = sfx("lib:impact")               # recorded CC0 from assets/sfx (real-world texture); "lib:whoosh:3" = 4th file
    x = sfx("lib:kit:riser")            # the curated default kit

Synth  : boing bonk slide_up slide_down pop zip ding chime_up chime_down womp record_scratch typing shutter error
         success glitch slap punch heartbeat tick swoosh_up swoosh_down boom stinger_comedy stinger_dramatic
         footstep_wood footstep_soft clap_hands gulp cartoon_run
Beds   : room_tone wind birds crickets water crowd   (bed(name, dur) - loops/long)
Recorded categories: ambience click ding glitch impact kit pop riser tick transition typing ui-blip whoosh
Rule of thumb: recorded for realism (whoosh, impact, typing, UI), synthesized for cartoon character and anything
that must be EXACT in length or pitch. Layer both on big moments (a recorded impact + a synth boom).
"""
import glob, os, subprocess
import numpy as np
from scipy import signal
from dsp import SR, TAU, ns, tt, rng, lp, hp, bp, phase, modal, fades, pan, st, peq, read_wav
import kit as K
import sfx_gen as G

HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.environ.get("SFX_LIB") or next((p for p in (os.path.join(HERE, "..", "..", "assets", "sfx"), os.path.join(HERE, "assets", "sfx")) if os.path.isdir(p)), None)
_cache = {}


def _load_audio(path):
    if path in _cache:
        return _cache[path]
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32).reshape(-1, 2).T.astype(float)
    _cache[path] = x
    return x


def lib_files(category):
    if not LIB:
        return []
    return sorted(glob.glob(os.path.join(LIB, category, "*.ogg")) + glob.glob(os.path.join(LIB, category, "*.wav")))


def lib(spec):
    """'impact' | 'impact:2' | 'kit:riser' -> stereo array of a recorded effect"""
    parts = spec.split(":")
    cat = parts[0]
    files = lib_files(cat)
    if not files:
        raise ValueError(f"no recorded sfx in category {cat!r}; categories: {sorted(os.listdir(LIB)) if LIB else 'LIB missing'}")
    if len(parts) > 1 and parts[1].isdigit():
        return _load_audio(files[int(parts[1]) % len(files)]).copy()
    if len(parts) > 1:
        hit = [f for f in files if parts[1] in os.path.basename(f)]
        if hit:
            return _load_audio(hit[0]).copy()
    return _load_audio(files[0]).copy()


# ------------------------------------------------------------------ cartoon + UI + hits (synthesized)
def boing(r, f0=260, dur=0.75):
    n = ns(dur); t = np.arange(n) / SR
    wob = 1 + 0.55 * np.sin(TAU * 11 * t) * np.exp(-t / 0.22)
    y = np.sin(phase(f0 * wob * (1 + 0.35 * np.exp(-t / 0.5)))) + 0.35 * np.sin(phase(2 * f0 * wob))
    return fades(y * np.exp(-t / 0.3) * 0.7, 0.002, 0.05)


def bonk(r, f=420, dur=0.35):
    y = modal(dur, [(f, 1.0, 0.05), (f * 2.76, 0.5, 0.03), (f * 5.4, 0.25, 0.015)], r, glide=0.12, glide_tau=0.015)
    t = tt(dur)
    y += hp(r.standard_normal(len(t)), 2000) * np.exp(-t / 0.003) * 0.4
    return fades(y * 0.7, 0.0005, 0.03)


def slide(r, up=True, dur=0.7, lo=420, hi=2000):
    n = ns(dur); t = np.arange(n) / SR; u = t / dur
    f = lo * (hi / lo) ** (u if up else 1 - u)
    f = f * (1 + 0.012 * np.sin(TAU * 6.5 * t))
    y = np.sin(phase(f)) + 0.18 * np.sin(2 * phase(f))
    return fades(y * np.sin(np.pi * np.clip(u, 0, 1)) ** 0.5 * 0.55, 0.01, 0.04)


def pop(r, f=900, dur=0.14):
    n = ns(dur); t = np.arange(n) / SR
    y = np.sin(phase(f * (1 - 0.8 * (1 - np.exp(-t / 0.012))) + 80)) * np.exp(-t / 0.03)
    y += hp(r.standard_normal(n), 3000) * np.exp(-t / 0.002) * 0.3
    return fades(y * 0.8, 0.0003, 0.02)


def zip_(r):
    return K.whoosh(0.22, r, 0.55, True)


def ding(r, f=1568.0, dur=1.2):
    y = modal(dur, [(f, 1.0, 0.5), (f * 2.76, 0.4, 0.22), (f * 5.4, 0.18, 0.1), (f * 8.9, 0.08, 0.05)], r)
    return fades(y * 0.5, 0.0005, 0.1)


def chime(r, up=True, base=523.25):
    notes = [1, 5 / 4, 3 / 2, 2] if up else [2, 3 / 2, 5 / 4, 1]
    out = np.zeros(ns(1.6))
    for i, k in enumerate(notes):
        x = ding(r, base * k * 2, 0.9)
        j = ns(0.075 * i)
        out[j:j + len(x)] += x[:len(out) - j]
    return out


def womp(r, notes=(196.0, 185.0, 175.0, 147.0)):
    """sad-trombone 'womp womp womp wooomp'"""
    durs = [0.32, 0.32, 0.32, 0.9]
    out = np.zeros(ns(sum(durs) + 0.2)); t0 = 0.0
    for i, (f, d) in enumerate(zip(notes, durs)):
        n = ns(d + 0.05); t = np.arange(n) / SR
        vib = 1 + (0.02 * np.sin(TAU * 5.5 * t) if i == len(notes) - 1 else 0) - (0.06 * t / d if i == len(notes) - 1 else 0)
        y = K.saw(f * vib, n) + 0.5 * K.square(f * vib, n)
        y = K.lp_var(y, 550 + 900 * np.exp(-t / 0.12), 2) * K.adsr(n, 0.03, 0.05, 0.8, 0.05, gate=d) * 0.5
        j = ns(t0); out[j:j + n] += y[:len(out) - j]; t0 += d
    return out


def record_scratch(r, dur=0.55):
    n = ns(dur); t = np.arange(n) / SR; u = t / dur
    f = 900 * (1 - 0.93 * u ** 0.7)
    y = K.saw(f, n) * 0.5 + bp(r.standard_normal(n), 1200, 5000, 2) * 0.5
    gate = (np.sin(TAU * 14 * t) > -0.2) * 1.0
    return fades(bp(y, 300, 6000, 2) * np.exp(-t / 0.4) * gate * 0.8, 0.003, 0.05)


def typing(r, n_keys=10, rate=11.0):
    out = np.zeros(ns(n_keys / rate + 0.2)); t = 0.0
    for _ in range(n_keys):
        k = K.rim(r, 0.06) * r.uniform(0.5, 1.0) + modal(0.06, [(r.uniform(700, 1100), 0.4, 0.01)], r)
        j = ns(t); out[j:j + len(k)] += k[:len(out) - j]; t += float(r.exponential(1 / rate)) * 0.6 + 0.04
        if t > n_keys / rate: break
    return out


def shutter(r):
    out = np.zeros(ns(0.22))
    for t0, g in ((0.0, 1.0), (0.07, 0.7)):
        c = bp(r.standard_normal(ns(0.03)), 1500, 7000, 2) * np.exp(-np.arange(ns(0.03)) / SR / 0.006) * g
        j = ns(t0); out[j:j + len(c)] += c
    return out


def error(r):
    n = ns(0.38); t = np.arange(n) / SR
    y = K.square(np.full(n, 170.0), n) * (np.sin(TAU * 8 * t) > 0) * 0.35
    return fades(lp(y, 2400), 0.004, 0.02)


def success(r):
    out = np.zeros(ns(1.2))
    for i, m in enumerate((72, 76, 79, 84)):
        x = K.ep(K.m2f(m), 0.18, 0.7, 0.4, r); j = ns(0.085 * i); out[j:j + len(x)] += x[:len(out) - j]
    return out


def glitch(r, dur=0.4):
    n = ns(dur); base = bp(r.standard_normal(n), 300, 6000, 1) * 0.6
    out = np.zeros(n); i = 0
    while i < n:
        L = ns(float(r.uniform(0.01, 0.05))); seg = base[i:i + L]; rep = int(r.integers(1, 4))
        for _ in range(rep):
            if i + len(seg) > n: break
            out[i:i + len(seg)] += seg; i += len(seg)
        i += ns(float(r.uniform(0.0, 0.02)))
    q = np.round(out * 6) / 6
    return fades(q * 0.7, 0.001, 0.01)


def slap(r):
    n = ns(0.2); t = np.arange(n) / SR
    y = bp(r.standard_normal(n), 800, 6000, 2) * np.exp(-t / 0.012) + 0.8 * np.sin(phase(np.full(n, 150.0))) * np.exp(-t / 0.04)
    return fades(K.saturate(y, 1.8), 0.0002, 0.02)


def punch(r):
    n = ns(0.3); t = np.arange(n) / SR
    y = np.sin(phase(90 * (1 + 0.8 * np.exp(-t / 0.03)))) * np.exp(-t / 0.08) + lp(r.standard_normal(n), 3500) * np.exp(-t / 0.02) * 0.8
    return fades(K.saturate(y, 2.0), 0.0002, 0.03)


def heartbeat(r, bpm=70, beats=4):
    P = 60.0 / bpm; out = np.zeros(ns(P * beats + 0.4))
    for b in range(beats):
        for off, f, g in ((0, 60, 1.0), (0.17, 70, 0.7)):
            x = K.tom(f, 0.3) * g; j = ns(b * P + off); out[j:j + len(x)] += x[:len(out) - j]
    return out


def tick(r):
    return K.rim(r, 0.08)


def boom(r):
    return K.impact(2.4, r, 0.95, 42)


def stinger_comedy(r):
    """short comic 'ba-dum-tss'"""
    out = np.zeros(ns(1.3))
    for t0, x in ((0.0, K.tom(150, 0.25)), (0.17, K.tom(110, 0.3)), (0.38, K.hat(r, True, 0.3) * 1.8 + K.snare(r))):
        j = ns(t0); out[j:j + len(x)] += x[:len(out) - j]
    return out


def stinger_dramatic(r):
    return K.impact(2.8, r, 0.9, 40) + 0.7 * np.pad(K.bell(329.6, 0.6, 2.4, r), (0, ns(0.4)))[:ns(2.8)]


def footstep(r, soft=False):
    x = G.stroll_step(r, 0.6)
    return lp(x, 1800) * 0.7 if soft else x


def clap_hands(r):
    return K.clap(r) * 1.2


def gulp(r):
    n = ns(0.28); t = np.arange(n) / SR
    y = np.sin(phase(220 * (1 + 0.9 * (t / 0.28)) )) * np.exp(-((t - 0.1) / 0.06) ** 2) + lp(r.standard_normal(n), 900) * np.exp(-t / 0.05) * 0.3
    return fades(y * 0.6, 0.004, 0.03)


def cartoon_run(r, dur=0.8):
    """legs spinning: fast alternating pizzicato 'brrrr-p' + whoosh"""
    n = ns(dur); out = np.zeros(n); t = 0.0; k = 0
    while t < dur - 0.08:
        x = K.pluck(300 + 60 * (k % 5), 0.07, 0.8, 0.9, r); j = ns(t); out[j:j + len(x)] += x[:n - j] * 0.6; t += 0.045; k += 1
    return out + K.whoosh(dur, r, 0.4, True) * 0.3


SYNTH = {
    "boing": boing, "bonk": bonk, "slide_up": lambda r: slide(r, True), "slide_down": lambda r: slide(r, False), "pop": pop, "zip": zip_,
    "ding": ding, "chime_up": lambda r: chime(r, True), "chime_down": lambda r: chime(r, False), "womp": womp, "record_scratch": record_scratch,
    "typing": typing, "shutter": shutter, "error": error, "success": success, "glitch": glitch, "slap": slap, "punch": punch, "heartbeat": heartbeat,
    "tick": tick, "swoosh_up": lambda r: K.whoosh(0.5, r, 0.6, True), "swoosh_down": lambda r: K.whoosh(0.5, r, 0.6, False), "boom": boom,
    "stinger_comedy": stinger_comedy, "stinger_dramatic": stinger_dramatic, "footstep_wood": lambda r: footstep(r, False),
    "footstep_soft": lambda r: footstep(r, True), "clap_hands": clap_hands, "gulp": gulp, "cartoon_run": cartoon_run,
}


def list_sfx():
    cats = {c: len(lib_files(c)) for c in sorted(os.listdir(LIB))} if LIB and os.path.isdir(LIB) else {}
    return dict(synth=sorted(SYNTH), recorded_categories=cats)


def sfx(name, seed=0, **kw):
    """name: synth id, 'lib:<category>[:<index|substring>]' (recorded CC0), or 'file:<path>' (any audio file; relative paths start at the skill root). Returns stereo float array."""
    if name.startswith("lib:"):
        return lib(name[4:])
    if name.startswith("file:"):      # any wav/ogg/mp3 on disk, e.g. file:assets/sfx/hyperframes/pop.mp3 (resampled to 48 kHz by ffmpeg)
        import subprocess, tempfile
        f = name[5:]
        if not os.path.isabs(f):
            f = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", f)
        with tempfile.TemporaryDirectory() as d:
            w = os.path.join(d, "x.wav")
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f, "-ar", str(SR), "-ac", "2", w], check=True)
            x, _ = read_wav(w)
        return st(x)
    if name not in SYNTH:
        raise ValueError(f"unknown sfx {name!r}; have {sorted(SYNTH)} and lib:<category>")
    r = rng(seed or abs(hash(name)) % 9999)
    y = st(SYNTH[name](r, **kw) if kw else SYNTH[name](r))
    pk = np.abs(y).max()
    return y * (0.95 / pk) if pk > 0.95 else y


# ------------------------------------------------------------------ long beds (ambience)
def bed(name, dur, seed=1, level=1.0):
    r = rng(seed)
    if name == "room_tone":
        n = ns(dur); y = lp(colored_(n, r), 700) * 0.5 + 0.02 * np.sin(TAU * 60 * np.arange(n) / SR)
        return st(y * 0.05 * level)
    if name == "wind":
        return _cap(st(G.breeze(dur, r, level)))
    if name == "birds":
        return st(G.bird_chirps(dur, r, 0.5))
    if name == "crickets":
        return _cap(st(G.crickets(dur, r, 3)))
    if name == "water":
        return _cap(st(G.water_bed(dur, r)))
    if name == "crowd":
        return _cap(st(G.applause(dur, r, 40)))
    if name.startswith("lib:"):
        x = lib(name[4:])
        reps = int(np.ceil(ns(dur) / x.shape[1])); return np.tile(x, (1, reps))[:, :ns(dur)]
    raise ValueError("bed must be room_tone|wind|birds|crickets|water|crowd|lib:ambience")


def colored_(n, r):
    from dsp import colored
    return colored(n, r, 1.0)


def _cap(x, peak=0.5):
    pk = np.abs(x).max()
    return x * (peak / pk) if pk > peak else x
