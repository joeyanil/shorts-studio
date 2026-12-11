"""musicgen.py - original background music for 15 / 30 / 60 s shorts, made from scratch (no samples, no downloads).

    from musicgen import make_music
    m = make_music("phonk", length=15.0, drop_at=4.0, seed=3)
    m["mix"]   -> stereo float array (2, N) exactly `length` seconds
    m["meta"]  -> bpm, bars, key, beat times, drop time ... (use these to land cuts on the beat)

Styles: lofi, phonk, cinematic, comedy, upbeat, chiptune, house, mystery   (see STYLES for tempo and use)
Why it is built this way: tempo is fitted so the track is a whole number of bars and ENDS ON A BAR LINE at your
exact length; a riser lands the `drop_at` second on a downbeat with an impact; `end` can be cut | hit | fade | loop.
Claude cannot hear. Always run analyze.py on the result (tempo, key, loudness, balance, spectrogram) before using it.
"""
import numpy as np
from dsp import SR, ns, rng, lp, hp, peq, fades, st, integrated, dbg
import kit as K

m2f = K.m2f

SCALES = {"minor": [0, 2, 3, 5, 7, 8, 10], "major": [0, 2, 4, 5, 7, 9, 11], "phrygian": [0, 1, 3, 5, 7, 8, 10],
          "dorian": [0, 2, 3, 5, 7, 9, 10], "pent_minor": [0, 3, 5, 7, 10], "pent_major": [0, 2, 4, 7, 9]}
CHORDS = {"m": [0, 3, 7], "M": [0, 4, 7], "m7": [0, 3, 7, 10], "maj7": [0, 4, 7, 11], "7": [0, 4, 7, 10], "m9": [0, 3, 7, 10, 14],
          "maj9": [0, 4, 7, 11, 14], "13": [0, 4, 10, 14, 21], "sus": [0, 5, 7], "5": [0, 7, 12]}
NOTE = {"C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "Gb": 6, "G": 7, "G#": 8, "Ab": 8, "A": 9, "A#": 10, "Bb": 10, "B": 11}

STYLES = {  # name: (bpm_low, bpm_high, default key, what it is good for)
    "lofi": (74, 86, "A", "calm, study, storytime, aesthetic, slice of life"),
    "phonk": (132, 146, "F", "edits, cars, gym, hype montages, 'sigma' content"),
    "cinematic": (70, 96, "D", "dramatic facts, documentaries, tension, 'you won't believe' stories"),
    "comedy": (108, 124, "C", "cartoon skits, funny mistakes, light office humour, bouncy 3D shorts"),
    "upbeat": (110, 124, "G", "tips, tutorials, product, positive explainers"),
    "chiptune": (128, 150, "E", "games, retro, quick facts, playful chaos"),
    "house": (122, 127, "A", "energy, fitness, transitions, tech, launches"),
    "mystery": (64, 84, "E", "true crime, secrets, 'what really happened', suspense"),
}


# ------------------------------------------------------------------ small helpers
class Grid:
    def __init__(self, bpm, nbars):
        self.bpm, self.nbars = bpm, nbars
        self.beat = 60.0 / bpm
        self.bar = 4 * self.beat
        self.s16 = self.beat / 4
        self.total = nbars * self.bar

    def t(self, bar, step=0.0, swing=0.0):
        """time of 16th-note `step` inside `bar`; swing delays odd 16ths by swing * s16"""
        sw = swing * self.s16 if int(step) % 2 == 1 else 0.0
        return bar * self.bar + step * self.s16 + sw


def fit_bpm(length, bpm, bars=None):
    """whole number of bars that is closest to the asked tempo; returns (bars, bpm_fitted)"""
    nb = bars or max(2, int(round(length * bpm / 240.0)))
    return nb, nb * 240.0 / length


def chord_notes(key_pc, off, qual, base=48):
    root = base + ((key_pc + off) % 12)
    return [root + i for i in CHORDS[qual]]


def voice_lead(prev, new, lo=52, hi=72):
    """pick octaves of `new` tones so the chord stays in lo..hi and moves least from prev"""
    out = []
    for n in new:
        pc = n % 12
        cands = [pc + 12 * o for o in range(3, 8) if lo <= pc + 12 * o <= hi]
        if not cands:
            cands = [min(max(n, lo), hi)]
        ref = prev[len(out) % len(prev)] if prev else (lo + hi) / 2
        out.append(min(cands, key=lambda c: abs(c - ref)))
    return sorted(out)


def pool(key_pc, scale, lo, hi):
    return [m for m in range(lo, hi + 1) if (m - key_pc) % 12 in SCALES[scale]]


def make_motif(r, notes, chord_pcs, steps=32, density=0.45, anchor=None):
    """2-bar motif: [(step, midi, len_steps)]. Strong beats prefer chord tones, mostly stepwise, ends on a chord tone."""
    out, cur = [], anchor if anchor is not None else notes[len(notes) // 2]
    s = 0
    while s < steps:
        if r.random() < density or s % 8 == 0:
            strong = s % 8 == 0
            cand = [n for n in notes if abs(n - cur) <= 5]
            if strong:
                ct = [n for n in cand if n % 12 in chord_pcs]
                cand = ct or cand
            n = cur if not cand else cand[int(r.integers(len(cand)))]
            ln = int(r.choice([1, 2, 2, 3, 4]))
            ln = min(ln, steps - s)
            out.append((s, n, ln))
            cur = n
            s += ln
        else:
            s += 1
    if out:
        s0, _, l0 = out[-1]
        tones = [n for n in notes if n % 12 in chord_pcs and abs(n - cur) <= 7]
        if tones:
            out[-1] = (s0, tones[0], l0)
    return out


def jit(r, ms=5):
    return float(r.uniform(-ms, ms)) / 1000.0


def pat(p):
    """'x..x' -> list of (step, accent) ; X = accent"""
    return [(i, 1.0 if c == "X" else 0.75) for i, c in enumerate(p.replace(" ", "")) if c in "xX"]


# ------------------------------------------------------------------ energy arc
def energy_arc(nbars, drop_bar, kind, intensity):
    e = np.full(nbars, float(intensity))
    if kind == "build_drop" and drop_bar is not None and nbars > 3:
        pre = max(1, drop_bar)
        e[:pre] = np.linspace(0.45, 0.72, pre) * intensity
        e[pre:] = 1.0 * intensity
        e[-1] = min(e[-1], 0.85 * intensity)
    elif kind == "rise":
        e = np.linspace(0.5, 1.0, nbars) * intensity
    elif kind == "wave":
        e = (0.75 + 0.25 * np.sin(np.arange(nbars) * np.pi / 2)) * intensity
    return np.clip(e, 0.05, 1.0)


# ------------------------------------------------------------------ the composer
def make_music(style, length=15.0, bpm=None, key=None, seed=1, drop_at=None, end="cut", intensity=0.85,
               arc=None, room_for_voice=False, bars=None):
    if style not in STYLES:
        raise ValueError(f"style must be one of {sorted(STYLES)}")
    lo, hi, defkey, _ = STYLES[style]
    r = rng(seed)
    bpm0 = bpm or float(r.uniform(lo, hi))
    if drop_at is not None and drop_at > 0.8:
        # land the drop EXACTLY at drop_at: bend the tempo (a few %) so drop_at is a whole number of bars from the start.
        k = max(1, int(round(drop_at * bpm0 / 240.0)))
        bpm = 240.0 * k / drop_at
        nbars = int(np.ceil(length / (240.0 / bpm) - 1e-6))
        drop_bar = k
    else:
        nbars, bpm = fit_bpm(length, bpm0, bars)   # whole bars: the track ends on a bar line at exactly `length`
        drop_bar = None
    G = Grid(bpm, nbars)
    key = key or defkey
    kpc = NOTE[key]
    kind = arc or ("build_drop" if drop_bar is not None else "flat")
    E = energy_arc(nbars, drop_bar, kind, intensity)
    T = {n: K.Track(G.total + 3.5, n) for n in ("drums", "bass", "harm", "lead", "fx")}
    ctx = dict(G=G, r=r, kpc=kpc, E=E, drop_bar=drop_bar, T=T, nbars=nbars, bpm=bpm, end=end, room=room_for_voice, length=length)
    globals()["_c_" + style](ctx)
    # shared transitions: riser into the drop + impact on it, and an end stinger
    if drop_bar is not None:
        td = G.t(drop_bar)
        rl = min(td - 0.1, max(1.0, G.bar * min(2, drop_bar)))
        if rl > 0.6:
            T["fx"].add(K.riser(rl, r=rng(seed + 5)), td - rl, 0.55 * (0.6 + 0.4 * intensity))
        T["fx"].add(K.impact(2.0, rng(seed + 6), 0.9, f=m2f(24 + kpc % 12)), td, 0.7)
    if end == "hit":
        tl = max(G.t(b) for b in range(nbars) if G.t(b) <= length - 0.4)   # last bar line before the end
        T["fx"].add(K.impact(min(3.0, G.bar * 1.2), rng(seed + 7), 0.8), tl, 0.6)
    meta = dict(style=style, bpm=round(bpm, 3), bars=nbars, key=key, length=length, seed=seed,
                beats=[round(i * G.beat, 4) for i in range(nbars * 4 + 1)], bar_times=[round(i * G.bar, 4) for i in range(nbars + 1)],
                drop_t=None if drop_bar is None else round(G.t(drop_bar), 4), energy=[round(float(x), 2) for x in E], end=end)
    mix, stems = _master(T, G, style, length, end, room_for_voice)
    return dict(mix=mix, stems=stems, meta=meta)


TONE = {  # (centre Hz, gain dB, Q)
    "lofi": [(300, -4.0, 0.8), (140, -2.0, 0.7), (3200, 3.0, 0.7)],
    "phonk": [(8500, -5.0, 0.7), (4800, -2.5, 0.8), (90, -1.5, 0.8)],
    "cinematic": [(60, -3.0, 0.8), (2500, 3.0, 0.7)],
    "comedy": [(110, 3.0, 0.8), (1200, -2.0, 0.8), (4200, 3.0, 0.7)],
    "upbeat": [(70, -2.0, 0.8), (2600, 2.0, 0.7)],
    "chiptune": [(130, -4.0, 0.8), (2200, 1.5, 0.7)],
    "house": [(340, -3.0, 0.8), (6500, -2.0, 0.7)],
    "mystery": [(120, -3.5, 0.8), (3000, 3.5, 0.7)],
}


def _master(T, G, style, length, end, room):
    n = ns(length)
    wet = {"lofi": 0.28, "phonk": 0.16, "cinematic": 0.42, "comedy": 0.14, "upbeat": 0.18, "chiptune": 0.1, "house": 0.2, "mystery": 0.5}[style]
    stems = {}
    for name, tr in T.items():
        b = tr.buf
        if name in ("harm", "lead", "fx"):
            b = K.reverb(b, rt60=1.6 if style in ("cinematic", "mystery") else 0.9, wet=wet * (1.4 if name == "fx" else 1.0))
        if room and name in ("harm", "lead"):
            b = peq(b, 2200, -3.5, 0.9)
        stems[name] = b
    # loop: fold the tail back onto the head so the reverb of the last bar flows into the first
    mix = sum(stems.values())
    if end == "loop":
        tail = mix[:, n:]
        mix = mix[:, :n].copy()
        k = min(tail.shape[1], n)
        mix[:, :k] += tail[:, :k]
        for k2 in stems:
            stems[k2] = stems[k2][:, :n]
    else:
        mix = mix[:, :n]
        for k2 in stems:
            stems[k2] = stems[k2][:, :n]
        fo = {"cut": 0.06, "hit": 0.35, "fade": max(1.2, G.bar)}[end]
        g = np.ones(n)
        m_ = min(n, ns(fo))
        g[n - m_:] = np.linspace(1, 0, m_) ** (1.0 if end == "fade" else 2.0)
        mix = mix * g
        for k2 in stems:
            stems[k2] = stems[k2] * g
    for f0, g, q in TONE[style]:          # per-style tone correction, found by measuring (analyze.py), not by guessing
        mix = peq(mix, f0, g, q)
        stems = {k: peq(v, f0, g, q) for k, v in stems.items()}
    mix = hp(mix, 32, 2)
    if style == "lofi":
        mix = lp(mix, 9500, 2)
    cur = integrated(mix)
    if np.isfinite(cur):
        sc = dbg(-16.0 - cur)
        mix = mix * sc
        stems = {k: v * sc for k, v in stems.items()}
    return mix, stems


def _drum_hits(c, kick_p, snare_p, hat_p, ohat_p="", clap_p="", swing=0.0, lay=None, kick_fn=None, snare_fn=None, hat_fn=None, rim_p="", sidehits=None):
    G, r, E, T = c["G"], c["r"], c["E"], c["T"]
    for b in range(c["nbars"]):
        e = E[b]
        L = lay(e, b) if lay else dict(kick=1, snare=1, hat=1, ohat=1, clap=1, rim=1)
        for (s, a) in pat(kick_p) * int(bool(L["kick"])):
            t = G.t(b, s, swing) + jit(r, 2)
            T["drums"].add(kick_fn() if kick_fn else K.kick(r), t, 0.9 * a)
            if sidehits is not None:
                sidehits.append(t)
        for (s, a) in pat(snare_p) * int(bool(L["snare"])):
            T["drums"].add(snare_fn() if snare_fn else K.snare(r), G.t(b, s, swing) + jit(r, 4), 0.7 * a, p=0.0)
        for (s, a) in pat(clap_p) * int(bool(L["clap"])):
            T["drums"].add(K.clap(r), G.t(b, s, swing) + jit(r, 4), 0.6 * a, p=0.05)
        for (s, a) in pat(rim_p) * int(bool(L["rim"])):
            T["drums"].add(K.rim(r), G.t(b, s, swing) + jit(r, 4), 0.5 * a, p=-0.2)
        for (s, a) in pat(hat_p) * int(bool(L["hat"])):
            v = 0.32 * a * float(r.uniform(0.75, 1.1))
            T["drums"].add(hat_fn() if hat_fn else K.hat(r), G.t(b, s, swing) + jit(r, 3), v, p=float(r.uniform(-0.3, 0.3)))
        for (s, a) in pat(ohat_p) * int(bool(L["ohat"])):
            T["drums"].add(K.hat(r, True), G.t(b, s, swing) + jit(r, 2), 0.3 * a, p=0.25)


def _chords_per_bar(c, prog, base=48, lo=52, hi=72):
    out, prev = [], None
    for b in range(c["nbars"]):
        off, q = prog[b % len(prog)]
        v = voice_lead(prev, chord_notes(c["kpc"], off, q, base), lo, hi)
        out.append((off, q, v))
        prev = v
    return out


def _melody(c, scale, lo, hi, prog_chords, density, voice_fn, gain, steps_per_bar=16, offset_bars=0, every=2, gate=0.9, octave=0, pan_=0.0, min_e=0.0):
    """A-A-B-A motif over the progression. voice_fn(midi, dur_s) -> audio"""
    G, r, T = c["G"], c["r"], c["T"]
    notes = pool(c["kpc"], scale, lo, hi)
    motifs = {}
    for b in range(offset_bars, c["nbars"]):
        if c["E"][b] < min_e:
            continue
        grp = (b - offset_bars) // every
        which = "A" if grp % 4 != 2 else "B"
        off, q, v = prog_chords[b]
        pcs = {n % 12 for n in v}
        if (which, b % every) not in motifs or which == "B":
            motifs[(which, b % every)] = make_motif(r, notes, pcs, steps_per_bar * every, density, anchor=notes[len(notes) // 2 + (3 if which == "B" else 0)])
        mot = motifs[(which, b % every)]
        base_step = (b % every) * steps_per_bar
        for (s, n, ln) in mot:
            if base_step <= s < base_step + steps_per_bar:
                t = G.t(b, s - base_step) + jit(r, 4)
                T["lead"].add(voice_fn(n + 12 * octave, max(0.08, ln * G.s16 * gate)), t, gain * float(r.uniform(0.85, 1.05)), p=pan_)


# ------------------------------------------------------------------ the eight styles
def _c_lofi(c):
    G, r, E, T, kpc = c["G"], c["r"], c["E"], c["T"], c["kpc"]
    prog = [(2, "m9"), (7, "13"), (0, "maj9"), (9, "m7")]
    ch = _chords_per_bar(c, prog, 48, 53, 74)
    swing = 0.5
    lay = lambda e, b: dict(kick=e > 0.2, snare=e > 0.2, hat=e > 0.1, ohat=0, clap=0, rim=e > 0.5)
    _drum_hits(c, "x.....x...x.....", "....x.......x...", "x.x.x.x.x.x.x.x.", rim_p="..............x.", swing=swing, lay=lay,
               kick_fn=lambda: K.lp(K.kick(r, 120, 50, 0.4, 0.8, 0.2, 1.2), 3200), snare_fn=lambda: K.lp(K.snare(r, 180, 0.25, 0.7, 0.9), 5200), hat_fn=lambda: K.lp(K.hat(r, bright=0.8), 9000))
    for b in range(c["nbars"]):
        off, q, v = ch[b]
        roll = 0.014
        for i, n in enumerate(v):   # strummed Rhodes chord, two touches per bar
            for s0, g in ((0, 0.5), (10, 0.32)):
                T["harm"].add(K.ep(m2f(n), G.beat * (2.6 if s0 == 0 else 1.4), 0.55 + 0.1 * float(r.random())), G.t(b, s0) + i * roll + jit(r, 8), g, p=-0.25 + 0.5 * i / max(1, len(v) - 1))
        root = 36 + ((kpc + off) % 12)
        T["bass"].add(K.saw_bass(m2f(root), G.beat * 1.4, 320, drive=1.1), G.t(b, 0) + jit(r, 3), 0.8)
        if E[b] > 0.5:
            T["bass"].add(K.saw_bass(m2f(root + (7 if b % 2 else 0)), G.beat * 0.9, 300, drive=1.1), G.t(b, 10 + (0.5 if b % 2 else 0), swing) + jit(r, 3), 0.55)
    _melody(c, "pent_major" if False else "pent_minor", 64, 84, ch, 0.34, lambda n, d: K.ep(m2f(n), d, 0.5, 0.5), 0.34, every=2, offset_bars=1, octave=0, pan_=0.2, min_e=0.3)
    # vinyl crackle + room hiss bed
    n = T["fx"].n
    cr = np.zeros(n)
    idx = (r.random(int(c["nbars"] * G.bar * 14)) * n).astype(int)
    cr[np.clip(idx, 0, n - 1)] = r.uniform(-1, 1, len(idx)) * 0.25
    T["fx"].buf += K.st(hp(lp(cr, 7000), 1200)) * 0.05
    T["fx"].buf += K.st(hp(lp(r.standard_normal(n), 6000), 3000)) * 0.004
    T["harm"].buf[:] = K.wow(T["harm"].buf, 9, 0.5, 4)


def _c_phonk(c):
    G, r, E, T, kpc = c["G"], c["r"], c["E"], c["T"], c["kpc"]
    prog = [(0, "m"), (8, "M"), (3, "M"), (10, "M")]
    ch = _chords_per_bar(c, prog, 48, 50, 68)
    hits = []
    lay = lambda e, b: dict(kick=e > 0.3, snare=e > 0.45, hat=True, ohat=e > 0.6, clap=e > 0.45, rim=0)
    kp = "x.....x...x..x.." if True else ""
    _drum_hits(c, kp, "........x.......", "x.xxx.xxx.xxx.xx", "...........x....", "........x.......", swing=0.0, lay=lay,
               kick_fn=lambda: K.kick(r, 190, 42, 0.5, 1.2, 0.8, 2.4, 0.2), snare_fn=lambda: K.saturate(K.snare(r, 210, 0.32, 1.1, 0.8), 2.2), sidehits=hits)
    riff_notes = pool(kpc, "phrygian", 67, 84)
    riff = make_motif(r, riff_notes, {kpc % 12, (kpc + 3) % 12, (kpc + 7) % 12}, 16, 0.5)
    for b in range(c["nbars"]):
        off, q, v = ch[b]
        root = 24 + ((kpc + off) % 12)
        e = E[b]
        if e > 0.3:   # 808 with a slide on the bar's last hit
            for (s, a) in pat("x.....x....x...") if b % 2 == 0 else pat("x.....x...x.x..."):
                f0 = m2f(root + (0 if s < 10 else (7 if b % 4 == 3 else 0)))
                T["bass"].add(K.sub808(f0, G.s16 * 5.5, 0.07, 2.6, 0.45), G.t(b, s) + jit(r, 2), 0.85 * a)
        if e > 0.35:   # cowbell riff = the phonk hook
            for (s, n, ln) in riff:
                T["lead"].add(K.cowbell() if False else K.pluck(m2f(n) * 1.0, G.s16 * ln * 0.9, 0.7, 0.9), G.t(b, s) + jit(r, 3), 0.30)
                if s % 4 == 0:
                    T["lead"].add(K.cowbell(), G.t(b, s), 0.22, p=0.3)
        T["harm"].add(K.pad_saw([m2f(n) for n in v], G.bar * 0.98, 0.45, 0.25, 0.6, 1100), G.t(b), 0.5)
    if hits:
        T["harm"].buf[:] = K.sidechain(T["harm"].buf, hits, 0.5, 0.2)
        T["lead"].buf[:] = K.sidechain(T["lead"].buf, hits, 0.35, 0.15)


def _c_cinematic(c):
    G, r, E, T, kpc = c["G"], c["r"], c["E"], c["T"], c["kpc"]
    prog = [(0, "m"), (8, "M"), (5, "m"), (7, "M")]
    ch = _chords_per_bar(c, prog, 36, 48, 67)
    for b in range(c["nbars"]):
        off, q, v = ch[b]
        e = E[b]
        T["harm"].add(K.pad_saw([m2f(n) for n in v], G.bar * 1.02, 0.55, 1.2, 1.5, 700 + 1700 * e), G.t(b), 0.7)
        root = 24 + ((kpc + off) % 12)
        T["bass"].add(K.saw_bass(m2f(root), G.bar * 1.0, 180 + 300 * e, drive=1.2, a=0.2, rel=0.5), G.t(b), 0.8)
        if e > 0.35:   # heartbeat pulse: two soft low hits on 1 and 1.5
            for st_ in (0, 3):
                T["drums"].add(K.tom(52, 0.5), G.t(b, st_ * 2), 0.5 * e)
        if b % 2 == 0 and e > 0.5:
            T["drums"].add(K.tom(70, 0.9), G.t(b), 0.7)
            T["fx"].add(K.impact(1.6, r, 0.5, 44), G.t(b), 0.25)
        if e > 0.55:   # slow rising arpeggio of bells, sparse
            tones = [n + 12 for n in v]
            for i in range(4):
                T["lead"].add(K.bell(m2f(tones[i % len(tones)] + 12), 0.45, 1.8, r), G.t(b, i * 4 + 2) + jit(r, 6), 0.28, p=-0.3 + 0.2 * i)
        if e > 0.4 and b % 2 == 1:
            T["fx"].add(K.whoosh(G.beat * 3, r, 0.25, True), G.t(b, 4), 0.5)


def _c_comedy(c):
    G, r, E, T, kpc = c["G"], c["r"], c["E"], c["T"], c["kpc"]
    prog = [(0, "M"), (7, "M"), (9, "m"), (5, "M")]
    ch = _chords_per_bar(c, prog, 48, 55, 76)
    swing = 0.25
    lay = lambda e, b: dict(kick=False, snare=False, hat=e > 0.5, ohat=0, clap=0, rim=True)
    _drum_hits(c, "", "", "x.x.x.x.x.x.x.x.", rim_p="....x.......x...", swing=swing, lay=lay, hat_fn=lambda: K.shaker(r) * 0.6)
    for b in range(c["nbars"]):
        off, q, v = ch[b]
        root = 36 + ((kpc + off) % 12)
        fifth = root + 7
        for s, nn in ((0, root), (8, fifth)):   # oom
            T["bass"].add(K.pluck(m2f(nn), 0.32, 0.9, 0.3, r) * 1.2, G.t(b, s) + jit(r, 3), 0.8)
        for s in (4, 12):   # pah - staccato pizzicato chord
            for n in v[:3]:
                T["harm"].add(K.pluck(m2f(n), 0.16, 0.55, 0.6, r), G.t(b, s, swing) + jit(r, 4), 0.34, p=0.3)
        if b % 4 == 3 and E[b] > 0.4:   # little fill into the next phrase
            for i, n in enumerate((84, 83, 81, 79)):
                T["lead"].add(K.bell(m2f(n - 12 + kpc % 12 - 0), 0.5, 0.5, r), G.t(b, 12 + i) + jit(r, 3), 0.3)
    _melody(c, "pent_major", 67, 88, ch, 0.52, lambda n, d: K.bell(m2f(n), 0.55, 0.7, r), 0.5, every=2, offset_bars=0, min_e=0.3)
    if c["end"] in ("cut", "hit"):   # cartoon "ta-da" on the last downbeat
        tl_ = max(G.t(b) for b in range(c["nbars"]) if G.t(b) <= c["length"] - 0.5)
        T["lead"].add(K.bell(m2f(72 + kpc % 12), 0.8, 1.6, r), tl_, 0.5)
        T["lead"].add(K.bell(m2f(79 + kpc % 12), 0.8, 1.6, r), tl_ + 0.04, 0.4)


def _c_upbeat(c):
    G, r, E, T, kpc = c["G"], c["r"], c["E"], c["T"], c["kpc"]
    prog = [(0, "M"), (7, "M"), (9, "m"), (5, "M")]
    ch = _chords_per_bar(c, prog, 48, 55, 76)
    hits = []
    lay = lambda e, b: dict(kick=e > 0.35, snare=0, hat=e > 0.3, ohat=e > 0.7, clap=e > 0.45, rim=0)
    _drum_hits(c, "x...x...x...x...", "", "..x...x...x...x.", "..x...x...x...x.", "....x.......x...", lay=lay, sidehits=hits,
               kick_fn=lambda: K.kick(r, 160, 52, 0.35, 0.9, 0.4, 1.4, 0.13))
    for b in range(c["nbars"]):
        off, q, v = ch[b]
        e = E[b]
        root = 36 + ((kpc + off) % 12)
        for s in range(0, 16, 2):   # eighth-note bass
            T["bass"].add(K.saw_bass(m2f(root + (12 if s in (6, 14) else 0)), G.s16 * 1.6, 520, drive=1.3), G.t(b, s) + jit(r, 2), 0.55 if s % 4 else 0.7)
        for s in (2, 6, 10, 14) if e > 0.4 else (4, 12):   # off-beat chord stabs
            for n in v[:4]:
                T["harm"].add(K.supersaw(m2f(n), G.s16 * 1.6, 5, 14, 4200, 0.003, 0.08, 0.5, r), G.t(b, s) + jit(r, 3), 0.3)
        if e > 0.4:
            tones = [n + 12 for n in v] + [v[0] + 24]
            for s in range(16):
                if s % 2 == 0 or e > 0.8:
                    T["lead"].add(K.pluck(m2f(tones[s % len(tones)]), G.s16 * 1.5, 0.6, 0.7, r), G.t(b, s) + jit(r, 3), 0.17, p=-0.4 + 0.8 * (s % 4) / 3)
    _melody(c, "pent_major", 69, 88, ch, 0.4, lambda n, d: K.chip(m2f(n), d, 0.25, 0.7, 0.05) if False else K.pluck(m2f(n), d, 0.8, 0.8, r), 0.55, every=2, offset_bars=0, min_e=0.55)
    if hits:
        T["harm"].buf[:] = K.sidechain(T["harm"].buf, hits, 0.45, 0.16)


def _c_chiptune(c):
    G, r, E, T, kpc = c["G"], c["r"], c["E"], c["T"], c["kpc"]
    prog = [(0, "m"), (8, "M"), (3, "M"), (10, "M")]
    ch = _chords_per_bar(c, prog, 48, 55, 76)
    lay = lambda e, b: dict(kick=e > 0.3, snare=e > 0.3, hat=True, ohat=0, clap=0, rim=0)
    _drum_hits(c, "x.....x.x.......", "....x.......x...", "x.x.x.x.x.x.x.x.", lay=lay,
               kick_fn=lambda: K.tom(120, 0.22) * 1.3, snare_fn=lambda: K.lp(K.hp(r.standard_normal(ns(0.16)), 1500) * np.exp(-np.arange(ns(0.16)) / SR / 0.04), 9000) * 0.8,
               hat_fn=lambda: K.hp(r.standard_normal(ns(0.04)), 7000) * np.exp(-np.arange(ns(0.04)) / SR / 0.01) * 0.5)
    for b in range(c["nbars"]):
        off, q, v = ch[b]
        e = E[b]
        root = 36 + ((kpc + off) % 12)
        for s in range(0, 16, 2):   # triangle bass, octave bounce
            T["bass"].add(K.tri(m2f(root + (12 if (s // 2) % 2 else 0)), ns(G.s16 * 1.9)) * K.adsr(ns(G.s16 * 1.9), 0.002, 0.05, 0.8, 0.02, gate=G.s16 * 1.7) * 0.7, G.t(b, s), 1.0)
        arp = [n + 12 for n in v] + [v[0] + 24, v[1] + 12]
        for s in range(16):   # fast arpeggio
            T["harm"].add(K.chip(m2f(arp[s % len(arp)]), G.s16 * 0.9, 0.125, 0.4, 0.01), G.t(b, s), 0.28)
    _melody(c, "pent_minor", 69, 91, ch, 0.55, lambda n, d: K.chip(m2f(n), d, 0.5, 0.6, 0.02, vib=0.004), 0.5, every=2, offset_bars=0, min_e=0.45)


def _c_house(c):
    G, r, E, T, kpc = c["G"], c["r"], c["E"], c["T"], c["kpc"]
    prog = [(0, "m7"), (8, "maj7"), (3, "maj7"), (10, "7")]
    ch = _chords_per_bar(c, prog, 48, 55, 74)
    hits = []
    lay = lambda e, b: dict(kick=e > 0.3, snare=0, hat=e > 0.4, ohat=e > 0.35, clap=e > 0.45, rim=0)
    _drum_hits(c, "x...x...x...x...", "", "x.xxx.xxx.xxx.xx" if False else "..x...x...x...x.", "..x...x...x...x.", "....x.......x...", lay=lay, sidehits=hits,
               kick_fn=lambda: K.kick(r, 175, 48, 0.4, 1.0, 0.5, 1.6, 0.15))
    for b in range(c["nbars"]):
        off, q, v = ch[b]
        e = E[b]
        root = 36 + ((kpc + off) % 12)
        if e > 0.35:   # rolling off-beat bass
            for s in (2, 6, 10, 14):
                T["bass"].add(K.saw_bass(m2f(root), G.s16 * 2.2, 260 + 500 * e, drive=1.5), G.t(b, s) + jit(r, 2), 0.7)
        for s in ((3, 6, 10, 14) if e > 0.6 else (6, 14)) if e > 0.3 else ():   # syncopated minor-7 stabs
            for n in v:
                T["harm"].add(K.supersaw(m2f(n), G.s16 * 1.5, 5, 15, 3600 + 2000 * e, 0.003, 0.1, 0.5, r), G.t(b, s) + jit(r, 3), 0.3)
        if e > 0.7:
            for s in range(0, 16, 2):
                T["lead"].add(K.pluck(m2f(v[(s // 2) % len(v)] + 24), G.s16 * 1.4, 0.55, 0.8, r), G.t(b, s + 1) + jit(r, 3), 0.15, p=0.5 * (-1) ** (s // 2))
    if hits:
        T["harm"].buf[:] = K.sidechain(T["harm"].buf, hits, 0.6, 0.18)
        T["bass"].buf[:] = K.sidechain(T["bass"].buf, hits, 0.5, 0.14)


def _c_mystery(c):
    G, r, E, T, kpc = c["G"], c["r"], c["E"], c["T"], c["kpc"]
    prog = [(0, "m"), (1, "M"), (0, "m"), (8, "M")]
    ch = _chords_per_bar(c, prog, 36, 48, 65)
    notes = pool(kpc, "phrygian", 72, 90)
    for b in range(c["nbars"]):
        off, q, v = ch[b]
        e = E[b]
        T["harm"].add(K.pad_saw([m2f(n) for n in v[:3]], G.bar * 1.05, 0.4, 1.4, 1.6, 600 + 800 * e), G.t(b), 0.7)
        root = 24 + ((kpc + off) % 12)
        T["bass"].add(K.sub808(m2f(root + 12), G.bar * 0.9, 0.2, 1.4, G.bar * 0.7), G.t(b), 0.55)
        for i in range(2):   # heartbeat: lub-dub
            T["drums"].add(K.tom(58, 0.35) * 0.8, G.t(b, 0 + i * 8), 0.5 * e)
            T["drums"].add(K.tom(66, 0.3) * 0.6, G.t(b, 2 + i * 8), 0.35 * e)
        for s in range(3):   # sparse plinks
            if r.random() < 0.65:
                n = notes[int(r.integers(len(notes)))]
                T["lead"].add(K.bell(m2f(n), 0.5, 2.0, r), G.t(b, int(r.integers(2, 15))) + jit(r, 8), 0.28 + 0.12 * e, p=float(r.uniform(-0.6, 0.6)))
        if e > 0.5 and b % 2 == 0:   # ticking clock
            for s in range(0, 16, 4):
                T["drums"].add(K.rim(r), G.t(b, s), 0.22)
        if b % 4 == 2:
            T["fx"].add(K.reverse_swell(K.impact(G.bar, r, 0.5, 40)), G.t(b) + G.bar * 0.3, 0.5)
