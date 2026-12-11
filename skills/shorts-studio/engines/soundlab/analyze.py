#!/usr/bin/env python3
"""analyze.py - ears for a Claude that cannot hear. Measures an audio/video file and writes a plain report + a picture.

  python3 analyze.py song.wav [--expect-bpm 128] [--expect-key A] [--png out.png] [--json out.json]
  python3 analyze.py video.mp4            (audio is pulled out with ffmpeg first)

Reports: length, integrated LUFS, short-term range, true peak, clipped samples, DC offset, stereo width,
tonal balance in 6 bands (is it muddy / thin / harsh?), tempo (and whether it matches what was asked), musical key,
silent gaps, how loudness moves over time, and a PASS/WARN/FAIL verdict against short-form targets
(-14 LUFS integrated, <= -1 dBTP, no clipping). Then LOOK at the PNG (spectrogram + loudness curve).
Numbers decide technical problems. Taste (is it good?) still needs a human ear: say so in the hand-off.
"""
import argparse, json, os, subprocess, sys, tempfile
import numpy as np
from scipy import signal

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dsp import SR, read_wav, integrated, short_term, true_peak, momentary, lra, st

BANDS = [("sub 20-60", 20, 60), ("bass 60-250", 60, 250), ("low-mid 250-500", 250, 500), ("mid 0.5-2k", 500, 2000),
         ("presence 2-6k", 2000, 6000), ("air 6k+", 6000, 20000)]
KS_MAJ = np.array([6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88])
KS_MIN = np.array([6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17])
NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]


def load(path):
    if path.lower().endswith(".wav"):
        try:
            return read_wav(path)
        except Exception:
            pass
    tmp = tempfile.mktemp(suffix=".wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", path, "-vn", "-ac", "2", "-ar", str(SR), "-c:a", "pcm_s24le", tmp], check=True)
    x, sr = read_wav(tmp)
    os.remove(tmp)
    return x, sr


def _a_weight_power(f):
    f2 = np.maximum(f, 1.0) ** 2
    ra = (12194.0 ** 2 * f2 ** 2) / ((f2 + 20.6 ** 2) * np.sqrt((f2 + 107.7 ** 2) * (f2 + 737.9 ** 2)) * (f2 + 12194.0 ** 2))
    return ra ** 2 / (0.7943 ** 2)   # linear power weight, ~1.0 at 1 kHz


def band_shares(x):
    m = x.mean(0)
    f, p = signal.welch(m, SR, nperseg=8192)
    p = p * _a_weight_power(f)          # perceptual: what an ear (and a phone speaker) actually hears
    tot = p.sum() + 1e-30
    return {n: float(p[(f >= lo) & (f < hi)].sum() / tot) for n, lo, hi in BANDS}


def tempo(x, lo=60, hi=190):
    m = x.mean(0)
    hop = int(SR * 0.010)
    f, t, S = signal.stft(m, SR, nperseg=1024, noverlap=1024 - hop)
    mag = np.log1p(np.abs(S) * 30)
    flux = np.maximum(0, np.diff(mag, axis=1)).sum(0)
    flux -= signal.medfilt(flux, 41)
    flux = np.maximum(flux, 0)
    if flux.std() < 1e-9:
        return None, 0.0
    ac = signal.correlate(flux, flux, "full")[len(flux) - 1:]
    ac /= ac[0] + 1e-12
    lags = np.arange(len(ac)) * 0.010
    best, bs = None, 0
    for bpm in np.arange(lo, hi, 0.5):
        L = 60.0 / bpm
        s = sum(np.interp(L * k, lags, ac) / k ** 0.3 for k in (1, 2, 4))
        if s > bs:
            best, bs = bpm, s
    return float(best), float(bs)


def key_of(x):
    m = x.mean(0)
    f, t, S = signal.stft(m, SR, nperseg=16384, noverlap=8192)
    mag = np.abs(S).mean(1)
    chroma = np.zeros(12)
    for fi, a in zip(f, mag):
        if 55 < fi < 2000:
            chroma[int(round(12 * np.log2(fi / 440.0) + 9)) % 12] += a ** 1.0
    best = (-2, None)
    for mode, prof in (("major", KS_MAJ), ("minor", KS_MIN)):
        for k in range(12):
            c = np.corrcoef(chroma, np.roll(prof, k))[0, 1]
            if c > best[0]:
                best = (c, f"{NAMES[k]} {mode}")
    return best[1], float(best[0])


def silent_gaps(x, thr_db=-55, min_len=0.25):
    m = np.abs(x).max(0)
    w = int(SR * 0.02)
    env = np.sqrt(np.convolve(m ** 2, np.ones(w) / w, "same"))
    db = 20 * np.log10(env + 1e-12)
    quiet = db < thr_db
    gaps, i = [], 0
    while i < len(quiet):
        if quiet[i]:
            j = i
            while j < len(quiet) and quiet[j]:
                j += 1
            if (j - i) / SR >= min_len:
                gaps.append((round(i / SR, 2), round(j / SR, 2)))
            i = j
        else:
            i += 1
    return gaps


def analyze(path, expect_bpm=None, expect_key=None, png=None):
    x, sr = load(path)
    x = st(x)
    dur = x.shape[1] / SR
    I = float(integrated(x))
    stl = short_term(x)
    stl = stl[np.isfinite(stl)] if hasattr(stl, "__len__") else np.array([])
    tp = float(true_peak(x))
    clipped = int((np.abs(x) >= 0.999).sum())
    bands = band_shares(x)
    bpm, conf = tempo(x)
    key, kconf = key_of(x)
    gaps = silent_gaps(x)
    side = (x[0] - x[1]) / 2
    mid = (x[0] + x[1]) / 2
    width = float(np.sqrt((side ** 2).mean() / ((mid ** 2).mean() + 1e-30)))
    rep = dict(file=os.path.basename(path), seconds=round(dur, 2), lufs_integrated=round(I, 1), true_peak_dbtp=round(tp, 1), clipped_samples=clipped,
               dc_offset=round(float(abs(x.mean())), 5), stereo_side_over_mid=round(width, 2), loudness_range_st=(round(float(np.percentile(stl, 95) - np.percentile(stl, 5)), 1) if len(stl) > 4 else None),
               band_share_percent={k: round(100 * v, 1) for k, v in bands.items()}, tempo_bpm=None if bpm is None else round(bpm, 1), tempo_confidence=round(conf, 2),
               key=key, key_confidence=round(kconf, 2), silent_gaps=gaps)
    verdict, notes = "PASS", []
    def bad(level, msg):
        nonlocal verdict
        notes.append(f"{level}: {msg}")
        if level == "FAIL" or verdict == "PASS":
            verdict = level if (level == "FAIL" or verdict != "FAIL") else verdict
    if clipped > 0: bad("FAIL", f"{clipped} clipped samples")
    if tp > -0.9: bad("FAIL", f"true peak {tp:.1f} dBTP is above -1 (platforms re-encode and distort)")
    if np.isfinite(I) and not (-16.5 <= I <= -12.5): bad("WARN", f"integrated {I:.1f} LUFS; short-form target is about -14")
    b = rep["band_share_percent"]
    if b["bass 60-250"] + b["sub 20-60"] > 55: bad("WARN", "bass-heavy even after ear-weighting: a phone speaker will play little of it (add 200Hz-4kHz content)")
    if b["low-mid 250-500"] > 28: bad("WARN", "muddy: too much 250-500 Hz")
    if b["presence 2-6k"] + b["air 6k+"] > 40: bad("WARN", "bright/harsh: too much above 2 kHz")
    if b["mid 0.5-2k"] + b["presence 2-6k"] < 30: bad("WARN", "hollow: little energy where phones and voices live (0.5-6 kHz)")
    if width > 1.2: bad("WARN", "extremely wide stereo: collapses to mono on some phones")
    if rep["dc_offset"] > 0.01: bad("WARN", "DC offset")
    if expect_bpm and bpm and abs(bpm - expect_bpm) > 3 and abs(bpm * 2 - expect_bpm) > 3 and abs(bpm / 2 - expect_bpm) > 2: bad("WARN", f"detected tempo {bpm:.1f} vs expected {expect_bpm}")
    if expect_key and key and not key.startswith(expect_key + " "): bad("WARN", f"detected key {key} vs expected {expect_key} (relative major/minor is fine)")
    if gaps: bad("WARN", f"silent gaps (s): {gaps} - intended? (dead air inside a short loses viewers)")
    rep["verdict"], rep["notes"] = verdict, notes
    if png:
        picture(x, rep, png)
        rep["png"] = png
    return rep


def picture(x, rep, png):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    m = x.mean(0)
    fig, ax = plt.subplots(3, 1, figsize=(10, 7.5), gridspec_kw=dict(height_ratios=[2.2, 1, 1]))
    f, t, S = signal.spectrogram(m, SR, nperseg=2048, noverlap=1536)
    ax[0].pcolormesh(t, f, 10 * np.log10(S + 1e-12), vmin=-110, vmax=-30, shading="auto", cmap="magma")
    ax[0].set_ylim(30, 12000); ax[0].set_yscale("log"); ax[0].set_ylabel("Hz"); ax[0].set_title(f"{rep['file']}  {rep['lufs_integrated']} LUFS  {rep['true_peak_dbtp']} dBTP  tempo {rep['tempo_bpm']}  key {rep['key']}  [{rep['verdict']}]")
    mm = momentary(x)
    ax[1].plot(np.arange(len(mm)) * 0.01 if len(mm) > 1000 else np.linspace(0, x.shape[1] / SR, len(mm)), mm, lw=1)
    ax[1].set_ylabel("LUFS (momentary)"); ax[1].set_ylim(-45, -5); ax[1].grid(alpha=.3)
    ax[2].plot(np.arange(len(m)) / SR, m, lw=0.3); ax[2].set_ylabel("waveform"); ax[2].set_xlabel("seconds"); ax[2].set_ylim(-1, 1)
    plt.tight_layout(); plt.savefig(png, dpi=90); plt.close()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("file"); ap.add_argument("--expect-bpm", type=float); ap.add_argument("--expect-key"); ap.add_argument("--png"); ap.add_argument("--json")
    a = ap.parse_args()
    rep = analyze(a.file, a.expect_bpm, a.expect_key, a.png)
    if a.json:
        json.dump(rep, open(a.json, "w"), indent=1)
    for k, v in rep.items():
        if k not in ("notes",):
            print(f"{k:22s} {v}")
    for n in rep["notes"]:
        print("  *", n)
    sys.exit(1 if rep["verdict"] == "FAIL" else 0)


if __name__ == "__main__":
    main()
