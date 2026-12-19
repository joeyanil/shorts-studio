#!/usr/bin/env python3
"""listen.py - how Claude "hears" from the sandbox: turn sound into a LISTENING SHEET (pictures) + a second-by-second TEXT SCORE.

  python3 listen.py track.wav [--out DIR] [--window 0.5] [--voice] [--expect "C4 E4 G4 ..."] [--expect-bpm 120]
  python3 listen.py video.mp4                    (audio is pulled out with ffmpeg first)

Claude cannot hear, but it CAN read pictures and numbers. This tool makes both, tuned for the question "what would a listener notice?":
  sheet.png    5 stacked panels on one shared time axis (read it like sheet music):
               1 waveform + loudness (is it flat, does it breathe, where are the hits/silences)
               2 mel spectrogram (WHAT is sounding: bass, vocals/mids, hats/air; harmonics = tonal, vertical smear = noise/percussion)
               3 chromagram (WHICH notes/chords: 12 pitch classes, bright row = that note is sounding)
               4 melody line: strongest pitch over time on a piano-roll (voice/lead; --voice uses the voice range and pYIN)
               5 rhythm: onset strength, detected beats (red ticks), downbeats guess, section boundaries (dashed)
  score.txt    every `--window` seconds: loudness (LUFS-ish), brightness, dominant note, chord guess, onset count, "what stands out"
  summary.txt  tempo, key, chords used, sections, melody range, silence, clipping, voice-vs-music guess, PASS/WARN lines
With --expect "C4 E4 G4 ..." (notes a singer/instrument was SUPPOSED to hit, one per detected note in order) it scores pitch accuracy in cents.
Look at sheet.png with the Read tool (it is a picture), then read summary.txt. Numbers settle technical questions; whether it is GOOD or moving
still needs a human ear: say so in the hand-off. Limits: chords from chroma are guesses on dense mixes; melody tracking follows ONE line at a time (for a pitch check of a singer, give it the voice alone, not the full mix).
"""
import argparse, json, os, subprocess, sys, tempfile
import numpy as np
import librosa, librosa.display
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
KS_MAJ = np.array([6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88])
KS_MIN = np.array([6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17])


def load(path):
    if path.lower().endswith((".mp4", ".mov", ".mkv", ".webm", ".m4a", ".aac")):
        tmp = tempfile.mktemp(suffix=".wav")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", path, "-vn", "-ac", "1", "-ar", "22050", tmp], check=True)
        y, sr = librosa.load(tmp, sr=22050, mono=True); os.remove(tmp)
    else:
        y, sr = librosa.load(path, sr=22050, mono=True)
    return y, sr


def note_name(midi):
    return f"{NAMES[int(round(midi)) % 12]}{int(round(midi)) // 12 - 1}"


def chord_templates():
    T, labels = [], []
    for r in range(12):
        for kind, iv in (("", (0, 4, 7)), ("m", (0, 3, 7))):
            v = np.zeros(12)
            for i in iv: v[(r + i) % 12] = 1
            T.append(v / np.linalg.norm(v)); labels.append(NAMES[r] + kind)
    return np.array(T), labels


def key_of(chroma_mean):
    best = (-9, "?")
    for r in range(12):
        for prof, nm in ((KS_MAJ, "major"), (KS_MIN, "minor")):
            c = np.corrcoef(chroma_mean, np.roll(prof, r))[0, 1]
            if c > best[0]: best = (c, f"{NAMES[r]} {nm}")
    return best[1], float(best[0])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file"); ap.add_argument("--out"); ap.add_argument("--window", type=float, default=0.5)
    ap.add_argument("--voice", action="store_true", help="melody is a human voice (uses pYIN, 80-1000 Hz)")
    ap.add_argument("--expect", help='notes the singer should hit, e.g. "C4 E4 G4 E4"'); ap.add_argument("--expect-bpm", type=float)
    ap.add_argument("--max-seconds", type=float, default=180)
    a = ap.parse_args()
    out = a.out or os.path.splitext(a.file)[0] + "_listen"; os.makedirs(out, exist_ok=True)
    y, sr = load(a.file)
    if len(y) / sr > a.max_seconds: y = y[: int(a.max_seconds * sr)]
    dur = len(y) / sr; hop = 512; t_end = dur
    S = librosa.feature.melspectrogram(y=y, sr=sr, n_fft=2048, hop_length=hop, n_mels=96, fmax=10000)
    Sdb = librosa.power_to_db(S, ref=np.max)
    rms = librosa.feature.rms(y=y, hop_length=hop)[0]; rdb = 20 * np.log10(np.maximum(rms, 1e-6))
    times = librosa.frames_to_time(np.arange(len(rms)), sr=sr, hop_length=hop)
    harm, perc = librosa.effects.hpss(y)
    chroma = librosa.feature.chroma_cqt(y=harm, sr=sr, hop_length=hop)
    onset_env = librosa.onset.onset_strength(y=y, sr=sr, hop_length=hop)
    tempo, beats = librosa.beat.beat_track(onset_envelope=onset_env, sr=sr, hop_length=hop)
    tempo = float(np.atleast_1d(tempo)[0]); beat_t = librosa.frames_to_time(beats, sr=sr, hop_length=hop)
    onsets = librosa.onset.onset_detect(onset_envelope=onset_env, sr=sr, hop_length=hop, units="time")
    cent = librosa.feature.spectral_centroid(y=y, sr=sr, hop_length=hop)[0]
    # melody
    if a.voice:
        f0, vf, vp = librosa.pyin(y, fmin=80, fmax=1000, sr=sr, frame_length=2048, hop_length=hop)
    else:
        # "skyline" melody: in each frame take the HIGHEST strong note of the harmonic part (lead lines sit on top of chords and bass)
        C = np.abs(librosa.cqt(harm, sr=sr, hop_length=hop, fmin=librosa.note_to_hz("C3"), n_bins=180, bins_per_octave=36))
        Cn = C / (C.max(axis=0, keepdims=True) + 1e-9)
        f0 = np.full(C.shape[1], np.nan); vf = np.zeros(C.shape[1], bool)
        gate = np.percentile(C.max(axis=0), 20)
        for j in range(C.shape[1]):
            if C[:, j].max() < gate: continue
            col = C[:, j]; idx = np.where((Cn[:, j] > 0.45) & (col >= np.roll(col, 1)) & (col >= np.roll(col, -1)))[0]
            if len(idx):
                k = int(idx.max()); frac = 0.0
                if 0 < k < len(col) - 1:   # parabolic interpolation between neighbouring bins = cent-accurate pitch
                    a1, b1, c1 = np.log(col[k - 1] + 1e-9), np.log(col[k] + 1e-9), np.log(col[k + 1] + 1e-9)
                    den = a1 - 2 * b1 + c1; frac = 0.5 * (a1 - c1) / den if den != 0 else 0.0
                f0[j] = librosa.note_to_hz("C3") * 2 ** ((k + frac) / 36); vf[j] = True
        vp = vf.astype(float)
    ft = librosa.frames_to_time(np.arange(len(f0)), sr=sr, hop_length=hop)
    midi = librosa.hz_to_midi(f0)
    # chords per window
    T, labels = chord_templates(); W = a.window; nwin = int(np.ceil(dur / W))
    wf = int(W * sr / hop)
    chords, rows = [], []
    for i in range(nwin):
        s, e = i * wf, min((i + 1) * wf, chroma.shape[1])
        if e <= s: break
        c = chroma[:, s:e].mean(axis=1); cn = np.linalg.norm(c)
        ch = labels[int(np.argmax(T @ (c / cn)))] if cn > 1e-3 and rdb[s:e].mean() > -55 else "-"
        chords.append(ch)
        m = midi[s:e]; m = m[~np.isnan(m)]
        nt = note_name(np.median(m)) if len(m) > 2 else "-"
        on = int(((onsets >= i * W) & (onsets < (i + 1) * W)).sum())
        loud = float(np.mean(rdb[s:e])); br = float(np.mean(cent[s:e]))
        note = []
        if loud < -50: note.append("silence")
        if on >= 4: note.append("busy rhythm")
        if br > 3500: note.append("bright/hissy")
        if br < 900: note.append("dark/bassy")
        rows.append((i * W, loud, br, nt, ch, on, ", ".join(note)))
    key, kconf = key_of(chroma.mean(axis=1))
    # sections from chroma+mfcc novelty
    feat = np.vstack([librosa.util.normalize(chroma, axis=0), librosa.util.normalize(librosa.feature.mfcc(y=y, sr=sr, hop_length=hop, n_mfcc=13), axis=0)])
    try:
        k = max(2, min(8, int(dur // 8) + 1))
        bnd = librosa.segment.agglomerative(feat, k); bt = librosa.frames_to_time(bnd, sr=sr, hop_length=hop)
    except Exception:  # noqa: BLE001
        bt = np.array([0.0])
    # ---- sheet
    fig, ax = plt.subplots(5, 1, figsize=(16, 15), sharex=True, gridspec_kw={"height_ratios": [1.1, 2.2, 1.4, 1.7, 1.1]})
    ax[0].plot(times, rms / (rms.max() + 1e-9), lw=.7, color="#444"); ax[0].fill_between(times, 0, rms / (rms.max() + 1e-9), color="#9ab", alpha=.6)
    ax[0].set_ylabel("loudness"); ax[0].set_title(f"{os.path.basename(a.file)}  |  {dur:.1f}s  tempo~{tempo:.0f} BPM  key {key}")
    librosa.display.specshow(Sdb, x_axis="time", y_axis="mel", sr=sr, hop_length=hop, fmax=10000, ax=ax[1], cmap="magma"); ax[1].set_ylabel("spectrogram (mel)")
    librosa.display.specshow(chroma, x_axis="time", y_axis="chroma", sr=sr, hop_length=hop, ax=ax[2], cmap="Blues"); ax[2].set_ylabel("notes (chroma)")
    for i, ch in enumerate(chords):
        if ch != "-" and (i == 0 or chords[i - 1] != ch): ax[2].text(i * W + .02, 11.2, ch, fontsize=9, color="#c00", va="center", fontweight="bold")
    mv = np.where(vf, midi, np.nan); ax[3].scatter(ft, mv, s=4, c="#0a6"); ax[3].set_ylabel("melody (pitch)")
    if np.isfinite(mv).any():
        lo, hi = int(np.nanmin(mv)) - 2, int(np.nanmax(mv)) + 2; ax[3].set_ylim(lo, hi)
        ticks = [m for m in range(lo, hi + 1) if m % 12 in (0, 4, 7)]
        ax[3].set_yticks(ticks); ax[3].set_yticklabels([note_name(m) for m in ticks]); ax[3].grid(axis="y", alpha=.3)
    ax[4].plot(times, onset_env / (onset_env.max() + 1e-9), lw=.7, color="#555")
    for b in beat_t: ax[4].axvline(b, color="r", alpha=.35, lw=.8)
    for b in bt[1:]:
        for x in ax: x.axvline(b, color="k", ls="--", lw=.8, alpha=.5)
    ax[4].set_ylabel("rhythm (red = beats)"); ax[4].set_xlabel("seconds"); ax[4].set_xlim(0, t_end)
    plt.tight_layout(); plt.savefig(os.path.join(out, "sheet.png"), dpi=70); plt.close()
    # ---- text score
    with open(os.path.join(out, "score.txt"), "w") as f:
        f.write("t(s)   loud(dB)  bright(Hz)  note  chord  onsets  stands out\n")
        for r in rows: f.write(f"{r[0]:5.1f}  {r[1]:8.1f}  {r[2]:9.0f}  {r[3]:>4}  {r[4]:>5}  {r[5]:5d}   {r[6]}\n")
    # ---- summary
    voiced = float(np.mean(vf)) if len(vf) else 0.0; fl = librosa.feature.spectral_flatness(y=y, hop_length=hop)[0]
    peak = float(np.max(np.abs(y))); clip = int((np.abs(y) > 0.999).sum()); sil = float(np.mean(rdb < -50))
    used = []
    for c in chords:
        if c != "-" and c not in used: used.append(c)
    L = []
    L.append(f"LENGTH {dur:.1f}s | TEMPO ~{tempo:.0f} BPM" + (f" (asked {a.expect_bpm:g}: {'OK' if abs(tempo - a.expect_bpm) < 4 or abs(tempo / 2 - a.expect_bpm) < 3 or abs(tempo * 2 - a.expect_bpm) < 6 else 'MISMATCH'})" if a.expect_bpm else ""))
    L.append(f"KEY ~{key} (confidence {kconf:.2f}; below 0.5 means unclear/atonal)")
    L.append("CHORDS seen (guess, in order): " + " ".join(used[:16]))
    L.append("SECTIONS start at (s): " + ", ".join(f"{b:.1f}" for b in bt))
    if np.isfinite(mv).any(): L.append(f"MELODY range {note_name(np.nanmin(mv))} to {note_name(np.nanmax(mv))}, tracked {100 * voiced:.0f}% of the time (low = not a clear single line)")
    L.append(f"LOUDNESS mean {np.mean(rdb):.1f} dB, loudest moment at {times[int(np.argmax(rms))]:.1f}s, silence {100 * sil:.0f}% of the time, peak {peak:.2f}, clipped samples {clip}")
    L.append(f"CHARACTER: {'noisy/percussive' if np.mean(fl) > .08 else 'tonal/harmonic'}, brightness {np.mean(cent):.0f} Hz average, onsets {len(onsets)} ({len(onsets) / dur:.1f}/s)")
    if clip: L.append("WARN clipping: audible crackle, lower the gain")
    if sil > .35: L.append("WARN a third or more of this is silence")
    if kconf < .4 and np.isfinite(mv).any(): L.append("NOTE melody wanders outside one clear key; check it is not out of tune")
    if a.expect:
        want = [n for n in a.expect.split()]
        # segment melody into notes (median of stable runs)
        notes, run = [], []
        for m, v in zip(midi, vf):
            if v and np.isfinite(m):
                if run and abs(m - np.median(run)) > .8:
                    if len(run) >= 5: notes.append(float(np.median(run)))
                    run = []
                run.append(m)
            else:
                if len(run) >= 5: notes.append(float(np.median(run)))
                run = []
        if len(run) >= 5: notes.append(float(np.median(run)))
        wm = [librosa.note_to_midi(n) for n in want]
        L.append(f"EXPECTED {len(want)} notes, DETECTED {len(notes)} steady notes")
        if notes:
            # align the wanted notes to the detected ones in time order (subsequence DTW on pitch class), so extra/decay notes do not break it
            D = np.array([[min(abs(d - g) % 12, 12 - abs(d - g) % 12) for d in notes] for g in wm])
            acc, back = np.full((len(wm) + 1, len(notes) + 1), 1e9), {}
            acc[0, :] = 0
            for i in range(1, len(wm) + 1):
                for j in range(1, len(notes) + 1):
                    cands = [(acc[i - 1, j - 1], (i - 1, j - 1)), (acc[i, j - 1] + 0.6, (i, j - 1))]
                    c, pr = min(cands, key=lambda z: z[0]); acc[i, j] = c + D[i - 1, j - 1]; back[(i, j)] = pr
            j = int(np.argmin(acc[len(wm), 1:]) + 1); i = len(wm); match = {}
            while i > 0 and j > 0:
                pi, pj = back[(i, j)]
                if pi == i - 1: match[i - 1] = j - 1
                i, j = pi, pj
            errs = []
            for i2 in range(len(wm)):
                if i2 not in match: L.append(f"  note {i2 + 1}: want {want[i2]:>3} NOT FOUND"); continue
                d = notes[match[i2]]; e = (d - wm[i2]) * 100; oct_off = round(e / 1200); e_pc = e - 1200 * oct_off; errs.append(e_pc)
                L.append(f"  note {i2 + 1}: want {want[i2]:>3} heard {note_name(d):>3} ({e_pc:+.0f} cents" + (f", {oct_off:+d} octave" if oct_off else "") + ")" + ("  OFF" if abs(e_pc) > 50 else ""))
            if errs: L.append(f"PITCH vs wanted: mean error {np.mean(np.abs(errs)):.0f} cents; {'IN TUNE' if np.mean(np.abs(errs)) < 30 else 'NOT IN TUNE (over 30 cents)'} (100 cents = one semitone; octave shifts are listed, not counted)")
    # tuning of steady notes against the 12-note grid (needs no expected list)
    st_notes = []; run = []
    for m, v in zip(midi, vf):
        if v and np.isfinite(m) and (not run or abs(m - np.median(run)) < .8): run.append(m)
        else:
            if len(run) >= 6: st_notes.append(float(np.median(run)))
            run = [m] if (v and np.isfinite(m)) else []
    if len(run) >= 6: st_notes.append(float(np.median(run)))
    if st_notes:
        dev = np.array([(n - round(n)) * 100 for n in st_notes]); L.append(f"TUNING of {len(st_notes)} steady notes vs the 12-note grid: median |off| {np.median(np.abs(dev)):.0f} cents, {100 * np.mean(np.abs(dev) < 25):.0f}% within 25 cents (a piano-like grid; singers and bends may differ on purpose)")
    open(os.path.join(out, "summary.txt"), "w").write("\n".join(L) + "\n")
    json.dump({"tempo": tempo, "key": key, "key_conf": kconf, "chords": used, "sections": [float(b) for b in bt], "duration": dur}, open(os.path.join(out, "summary.json"), "w"))
    print("\n".join(L)); print(f"\nLOOK AT: {out}/sheet.png   READ: {out}/score.txt")


if __name__ == "__main__":
    main()
