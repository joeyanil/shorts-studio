"""mixer.py - turns a CUE SHEET (json) into one finished soundtrack: voice + music + effects + ambience.

Cue sheet (all times in seconds on the video timeline):
{
  "length": 15.0,
  "voice":  {"file": "work/voice.wav", "start": 0.0, "gain_db": 0},                      # optional
  "music":  {"style": "comedy", "drop_at": 4.0, "seed": 3, "end": "cut", "key": "C",
             "bpm": null, "file": null, "under_voice_db": -10, "gain_db": 0},            # style OR file; optional
  "sfx":    [{"t": 0.0, "name": "lib:whoosh", "level": "normal", "pan": 0, "gain_db": 0, "seed": 1, "kw": {}}],
  "beds":   [{"name": "room_tone", "gain_db": -30, "start": 0, "end": null}],
  "master": {"lufs": -14.0, "ceiling_dbtp": -1.5}   # -1.5 default: AAC re-encode adds ~0.1 dB overshoot, measured -0.9 dBTP at -1.0
}
level: soft | normal | hit  (loudness of ONE effect while it plays: -30 / -24 / -17 dB RMS). gain_db fine-tunes.
Behaviour: music ducks automatically under speech (about -5 dB, 70 ms attack / 450 ms release) and gets a pocket cut at
2.5 kHz where the voice lives; the whole mix is limited to the ceiling and conformed to -14 LUFS integrated (TikTok / Shorts).
"""
import json, os, subprocess, sys
import numpy as np
from scipy import signal, ndimage

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dsp import SR, ns, dbg, st, hp, peq, read_wav, write_wav, integrated, true_peak, pan as pan_
import sfxlib, musicgen

LEVELS = {"soft": -30.0, "normal": -24.0, "hit": -17.0}


def limiter(x, ceil_db=-1.0, look=0.003, rel=0.08):
    """4x-oversampled look-ahead peak limiter (so true peak stays under the ceiling after AAC encoding)"""
    c = dbg(ceil_db)
    n = x.shape[1]
    up = np.abs(signal.resample_poly(x, 4, 1, axis=-1)).max(0)
    pk = np.pad(up, (0, max(0, 4 * n - len(up))))[: 4 * n].reshape(n, 4).max(1)
    gr = np.minimum(1.0, c / np.maximum(pk, 1e-12))
    La = max(1, ns(look))
    g1 = ndimage.minimum_filter1d(gr, 2 * La + 1, mode="nearest")
    g2 = g1.copy()
    idx = np.flatnonzero(g1 < 1.0)
    if len(idx):
        kr = 1 - np.exp(-1 / (rel * SR)); gap = ns(rel * 8)
        brk = np.flatnonzero(np.diff(idx) > gap)
        starts = np.concatenate([[idx[0]], idx[brk + 1]]); ends = np.concatenate([idx[brk], [idx[-1]]])
        for a, b in zip(starts, ends):
            e = min(n, b + gap); seg = g1[a:e]; out = np.empty(len(seg)); g = 1.0
            for k in range(len(seg)):
                g = min(seg[k], g + (1 - g) * kr); out[k] = g
            g2[a:e] = out
    g3 = np.minimum(ndimage.uniform_filter1d(g2, 2 * La + 1, mode="nearest"), 1.0)
    return x * g3[None, :]


def active_rms_db(x):
    m = np.abs(x).max(0)
    if m.max() < 1e-9:
        return -120.0
    act = m > 0.1 * m.max()
    return 20 * np.log10(np.sqrt((x[:, act] ** 2).mean()) + 1e-12)


def speech_env(v, thr_db=-42.0, att=0.07, rel=0.45, pre=0.08):
    """0..1 curve, 1 while someone is talking (smoothed so the music breathes instead of pumping)"""
    m = np.abs(v).max(0)
    w = ns(0.03)
    e = 20 * np.log10(np.sqrt(np.convolve(m ** 2, np.ones(w) / w, "same")) + 1e-12)
    on = (e > thr_db).astype(float)
    on = ndimage.maximum_filter1d(on, ns(0.25))                 # bridge tiny gaps between words
    on = np.roll(on, -ns(pre)); on[-ns(pre):] = 0
    a, r = 1 - np.exp(-1 / (att * SR)), 1 - np.exp(-1 / (rel * SR))
    # smoothing runs at 480 Hz (every 100 samples) then is interpolated back: fast and click-free
    step = 100
    d = on[::step]; sm = np.empty_like(d); g = 0.0
    for i, t in enumerate(d):
        k = 1 - np.exp(-step / (att * SR)) if t > g else 1 - np.exp(-step / (rel * SR))
        g += (t - g) * k; sm[i] = g
    return np.interp(np.arange(len(on)), np.arange(len(d)) * step, sm)


def _fit(x, n):
    x = st(x)
    if x.shape[1] >= n:
        return x[:, :n]
    return np.pad(x, ((0, 0), (0, n - x.shape[1])))


def build(cue, base="."):
    N = ns(float(cue["length"]))
    rep = {"layers": []}
    mix = np.zeros((2, N))
    path = lambda p: p if os.path.isabs(p) else os.path.join(base, p)
    env = None
    # ---- voice
    voice = None
    if cue.get("voice"):
        v = cue["voice"]
        x, sr = read_wav(path(v["file"]))
        assert sr == SR, f"voice must be {SR} Hz"
        voice = np.zeros((2, N)); i = ns(v.get("start", 0.0)); xs = st(x)[:, : max(0, N - i)]
        voice[:, i:i + xs.shape[1]] = xs * dbg(v.get("gain_db", 0.0))
        env = speech_env(voice)
        mix += voice
        rep["layers"].append(f"voice {v['file']} lufs {integrated(voice):.1f}")
    # ---- music
    if cue.get("music"):
        m = cue["music"]
        if m.get("file"):
            x, sr = read_wav(path(m["file"])); mus = _fit(x, N); info = {"file": m["file"]}
        else:
            r = musicgen.make_music(m.get("style", "upbeat"), cue["length"], m.get("bpm"), m.get("key"), m.get("seed", 1), m.get("drop_at"),
                                    m.get("end", "cut"), m.get("intensity", 0.85), m.get("arc"), bool(voice is not None))
            mus = _fit(r["mix"], N); info = r["meta"]
            rep["music_meta"] = {k: info[k] for k in ("style", "bpm", "bars", "key", "drop_t", "end")}
            rep["beats"] = info["beats"]
        target = (-16.0 + m.get("under_voice_db", -10.0)) if voice is not None else -16.0
        cur = integrated(mus)
        mus = mus * dbg(target - cur + m.get("gain_db", 0.0))
        if env is not None:
            mus = peq(mus, 2500, -3.0, 0.9)                     # leave the voice's frequency pocket
            mus = mus * (1 - (1 - dbg(-5.0)) * env)[None, :]
        mix += mus
        rep["layers"].append(f"music {m.get('style', m.get('file'))} -> {target:.1f} LUFS under voice" if voice is not None else f"music {m.get('style', m.get('file'))}")
    # ---- beds
    for b in cue.get("beds", []):
        t0, t1 = ns(b.get("start", 0.0)), ns(b["end"]) if b.get("end") else N
        x = sfxlib.bed(b["name"], (t1 - t0) / SR + 0.1, b.get("seed", 1))[:, : t1 - t0]
        x = x * dbg(b.get("gain_db", -30.0) - active_rms_db(x) - 0.0 + 0.0 + (-0.0))
        x = x * np.minimum(1, np.minimum(np.arange(x.shape[1]), x.shape[1] - np.arange(x.shape[1])) / (0.3 * SR))[None, :]
        mix[:, t0:t0 + x.shape[1]] += x
        rep["layers"].append(f"bed {b['name']} at {b.get('gain_db', -30)} dB RMS")
    # ---- sfx
    fx_times = []
    for e in sorted(cue.get("sfx", []), key=lambda z: z["t"]):
        x = sfxlib.sfx(e["name"], e.get("seed", 0), **e.get("kw", {}))
        lvl = LEVELS.get(e.get("level", "normal"), LEVELS["normal"])
        x = x * dbg(lvl - active_rms_db(x) + e.get("gain_db", 0.0))
        if e.get("pan"):
            x = pan_(x.mean(0), e["pan"])
        i = ns(e["t"])
        if i >= N: continue
        seg = x[:, : N - i]
        fade = np.ones(seg.shape[1]); k = min(len(fade), ns(0.01)); fade[-k:] = np.linspace(1, 0, k) if seg.shape[1] == x.shape[1] else fade[-k:]
        mix[:, i:i + seg.shape[1]] += seg * fade
        fx_times.append(e["t"])
    if fx_times:
        rep["layers"].append(f"{len(fx_times)} sfx")
    # ---- master
    M = cue.get("master", {})
    lufs, ceil = M.get("lufs", -14.0), M.get("ceiling_dbtp", -1.5)
    mix = hp(mix, 30, 2)
    for _ in range(3):
        cur = integrated(mix)
        mix = limiter(mix * dbg(lufs - cur), ceil)
        if abs(integrated(mix) - lufs) < 0.4: break
    rep.update(lufs=round(float(integrated(mix)), 2), true_peak_dbtp=round(float(true_peak(mix)), 2), seconds=round(N / SR, 3))
    return mix, rep


def to_m4a(wav, m4a):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", wav, "-c:a", "aac", "-b:a", "192k", m4a], check=True)


def mux(video, wav, out):
    """copy the picture untouched, add the new soundtrack (AAC 192k), end at the shorter of the two"""
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", video, "-i", wav, "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                    "-movflags", "+faststart", "-shortest", out], check=True)
