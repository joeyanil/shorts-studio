"""kit.py - sound kit for short-form video music and effects (numpy + scipy only, no downloads).

Everything here returns float arrays at dsp.SR (48 kHz). Mono arrays are (n,), stereo arrays are (2, n).
  drums   : kick, sub808, snare, clap, hat, cowbell, rim, tom, shaker
  synths  : saw_bass, reese, ep (FM electric piano), supersaw, chip, bell, pluck, pad_saw
  fx      : riser, downlifter, impact, reverse_swell, reverb, delay, saturate, sidechain, wow
  Track   : a stereo buffer you .add() notes into at times (seconds)
Band-limited oscillators use PolyBLEP, so highs do not alias into harsh noise.
"""
import numpy as np
from scipy import signal
from dsp import (SR, TAU, ns, tt, rng, lp, hp, bp, reson, peq, colored, ramp, fades, phase, pan, st, make_ir,
                 convolve_st, dbg)
import instruments as I

m2f = I.m2f


# ------------------------------------------------------------------ oscillators (PolyBLEP, no aliasing mess)
def _cycles(f, n):
    f = np.asarray(f, float)
    if f.ndim == 0:
        f = np.full(n, float(f))
    return np.cumsum(f) / SR, f / SR


def saw(f, n, ph0=0.0):
    c, dt = _cycles(f, n)
    t = (c + ph0) % 1.0
    y = 2 * t - 1
    m = t < dt
    if m.any():
        x = t[m] / dt[m]
        y[m] -= (x + x - x * x - 1)
    m = t > 1 - dt
    if m.any():
        x = (t[m] - 1) / dt[m]
        y[m] -= (x * x + x + x + 1)
    return y


def square(f, n, pw=0.5, ph0=0.0):
    return saw(f, n, ph0) - saw(f, n, ph0 + (1 - pw))


def tri(f, n, ph0=0.0):
    c, _ = _cycles(f, n)
    t = (c + ph0) % 1.0
    return 4 * np.abs(t - 0.5) - 1


def sine(f, n, ph0=0.0):
    c, _ = _cycles(f, n)
    return np.sin(TAU * (c + ph0))


def adsr(n, a=0.005, d=0.1, s=0.7, rel=0.1, gate=None):
    """amplitude envelope over n samples; gate = seconds the key is held (default: all but release)"""
    g = ns(gate) if gate is not None else max(1, n - ns(rel))
    g = min(g, n)
    e = np.zeros(n)
    A, D = max(1, ns(a)), max(1, ns(d))
    seg = np.concatenate([np.linspace(0, 1, A, endpoint=False) ** 1.5, 1 - (1 - s) * (1 - np.exp(-np.arange(D) / (D / 4.0)))])
    k = min(g, len(seg))
    e[:k] = seg[:k]
    if g > len(seg):
        e[len(seg):g] = s
    R = n - g
    if R > 0:
        last = e[g - 1] if g > 0 else 0
        e[g:] = last * np.exp(-np.arange(R) / max(1.0, ns(rel) / 5.0))
    return e



def lp_var(x, fc, order=2, blk=512):
    """low-pass whose cutoff moves over time (fc: array, one value per sample). Block-wise, state carried."""
    x = np.asarray(x, float)
    n = x.shape[-1]
    fc = np.broadcast_to(np.asarray(fc, float), (n,))
    out = np.empty_like(x)
    zi = None
    for i in range(0, n, blk):
        f = float(np.clip(fc[min(n - 1, i + blk // 2)], 30, SR * 0.45))
        sos = signal.butter(order, f, "low", fs=SR, output="sos")
        if zi is None:
            zi = np.zeros((sos.shape[0], 2) if x.ndim == 1 else (sos.shape[0], x.shape[0], 2))
        seg = x[..., i:i + blk]
        o, zi = signal.sosfilt(sos, seg, axis=-1, zi=zi)
        out[..., i:i + blk] = o
    return out

# ------------------------------------------------------------------ fx
def saturate(x, drive=2.0, mix=1.0):
    y = np.tanh(x * drive) / np.tanh(drive)
    return x * (1 - mix) + y * mix


def reverb(x, rt60=1.2, wet=0.25, seed=7, hf=1.2, pre=0.012):
    """convolution reverb on a stereo/mono signal; returns dry+wet, same length"""
    x = st(x)
    ir = make_ir(rt60, seed, hf=hf, pre=pre)
    w = convolve_st(x, ir)
    return x * (1 - wet * 0.5) + w * wet


def delay(x, time_s, fb=0.35, wet=0.3, hi=4500, pingpong=True):
    x = st(x)
    n = x.shape[1]
    d = max(1, ns(time_s))
    out = np.zeros_like(x)
    cur = x.copy()
    for k in range(1, 9):
        cur = lp(cur, hi, 1) * fb
        sh = k * d
        if sh >= n or np.abs(cur).max() < 1e-4:
            break
        tgt = out[:, sh:]
        src = cur[:, : n - sh]
        if pingpong and k % 2:
            src = src[::-1]
        tgt += src
    return x + out * wet


def sidechain(x, hit_times, depth=0.7, rel=0.18, att=0.004, length=None):
    """duck stereo x on every hit time (seconds): the classic pump. depth 0..1"""
    x = st(x)
    n = x.shape[1] if length is None else length
    g = np.ones(n)
    a, r_ = ns(att), max(1, ns(rel))
    shape_ = np.concatenate([np.linspace(1, 1 - depth, a, endpoint=False), (1 - depth) + depth * (1 - np.exp(-np.arange(r_) / (r_ / 3.0)))])
    for t in hit_times:
        i = max(0, ns(t))
        if i >= n:
            continue
        seg = shape_[: n - i]
        g[i:i + len(seg)] = np.minimum(g[i:i + len(seg)], seg)
    return x * g[None, :x.shape[1]]


def wow(x, depth_cents=14, rate=0.55, seed=3):
    """tape wobble (varispeed) for lofi: slow pitch drift"""
    x = st(x)
    n = x.shape[1]
    r = rng(seed)
    t = np.arange(n) / SR
    mod = depth_cents / 1200.0 * (np.sin(TAU * rate * t + r.uniform(0, 6)) + 0.4 * np.sin(TAU * rate * 2.7 * t + r.uniform(0, 6)))
    pos = np.cumsum(1 + mod * np.log(2))
    pos = np.clip(pos, 0, n - 1)
    return np.stack([np.interp(pos, np.arange(n), x[c]) for c in range(2)])


# ------------------------------------------------------------------ drums
def kick(r=None, f0=170, f1=46, dur=0.42, punch=1.0, click=0.5, drive=1.6, tail=0.17):
    r = r or rng(0)
    n = ns(dur)
    t = np.arange(n) / SR
    f = f1 + (f0 - f1) * np.exp(-t / 0.028)
    body = np.sin(phase(f)) * np.exp(-t / tail)
    cl = hp(r.standard_normal(n), 2500) * np.exp(-t / 0.0015) * click * 0.5
    y = saturate(body * punch + cl, drive)
    return fades(y * 0.95, 0.0003, 0.012)


def sub808(f, dur=0.8, glide=0.06, drive=2.2, tail=0.5, r=None):
    n = ns(dur)
    t = np.arange(n) / SR
    fr = f * (1 + 1.1 * np.exp(-t / glide))
    y = np.sin(phase(fr)) * np.exp(-t / tail) * (1 - np.exp(-t / 0.002))
    y = saturate(y, drive) * 0.9
    y = y + 0.18 * np.sin(2 * phase(fr)) * np.exp(-t / (tail * 0.6))
    return fades(y, 0.0005, 0.04)


def snare(r=None, tone=190, dur=0.3, snap=1.0, body=0.6):
    r = r or rng(1)
    n = ns(dur)
    t = np.arange(n) / SR
    tn = np.sin(phase(tone * (1 + 0.45 * np.exp(-t / 0.012)))) * np.exp(-t / 0.07) * body
    nz = bp(r.standard_normal(n), 1500, 9500, 2) * np.exp(-t / 0.085) * snap
    cl = hp(r.standard_normal(n), 3000) * np.exp(-t / 0.002) * 0.4
    return fades(saturate(tn + nz + cl, 1.4) * 0.9, 0.0003, 0.02)


def clap(r=None, dur=0.3):
    r = r or rng(2)
    n = ns(dur)
    t = np.arange(n) / SR
    nz = bp(r.standard_normal(n), 900, 4500, 2)
    env = np.zeros(n)
    for k, off in enumerate([0, 0.011, 0.022, 0.034]):
        i = ns(off)
        env[i:] += np.exp(-np.arange(n - i) / SR / (0.006 if k < 3 else 0.09)) * (0.7 if k < 3 else 1.0)
    return fades(nz * env * 0.8, 0.0003, 0.03)


def hat(r=None, open_=False, dur=None, bright=1.0):
    r = r or rng(3)
    d = dur or (0.32 if open_ else 0.07)
    n = ns(d)
    t = np.arange(n) / SR
    y = np.zeros(n)
    for f in (205.3, 304.4, 369.6, 522.7, 540.0, 800.0):   # classic metallic square cluster
        y += np.sign(np.sin(TAU * f * 6.1 * t + r.uniform(0, 6)))
    y = hp(y, 6500 * bright, 2) + hp(r.standard_normal(n), 8000) * 0.5
    env = np.exp(-t / (0.12 if open_ else 0.018))
    return fades(y * env * 0.25, 0.0002, 0.01)


def cowbell(r=None, dur=0.35):
    n = ns(dur)
    t = np.arange(n) / SR
    y = square(540.0, n) + square(800.0, n)
    y = bp(y, 500, 2600, 2) * np.exp(-t / 0.11)
    return fades(saturate(y * 0.5, 1.8), 0.0005, 0.02)


def rim(r=None, dur=0.12):
    r = r or rng(4)
    n = ns(dur)
    t = np.arange(n) / SR
    y = np.sin(phase(np.full(n, 1700.0))) * np.exp(-t / 0.012) + hp(r.standard_normal(n), 2500) * np.exp(-t / 0.004) * 0.5
    return fades(y * 0.6, 0.0002, 0.01)


def tom(f=110, dur=0.4):
    n = ns(dur)
    t = np.arange(n) / SR
    y = np.sin(phase(f * (1 + 0.6 * np.exp(-t / 0.04)))) * np.exp(-t / 0.13)
    return fades(saturate(y, 1.5), 0.0005, 0.03)


def shaker(r=None, dur=0.09):
    r = r or rng(5)
    n = ns(dur)
    t = np.arange(n) / SR
    y = hp(r.standard_normal(n), 5500) * np.sin(np.pi * np.minimum(1, t / dur)) ** 2
    return fades(y * 0.3, 0.003, 0.02)


# ------------------------------------------------------------------ synths
def saw_bass(f, dur, cutoff=700.0, res=0.0, drive=1.4, a=0.005, rel=0.08):
    n = ns(dur + rel)
    y = saw(f, n) * 0.6 + square(f, n) * 0.25 + sine(f / 2, n) * 0.5
    y = lp(y, cutoff, 2)
    return saturate(y * adsr(n, a, 0.12, 0.8, rel, gate=dur), drive) * 0.8


def reese(f, dur, rel=0.1):
    n = ns(dur + rel)
    t = np.arange(n) / SR
    y = saw(f * 2 ** (-8 / 1200), n) + saw(f * 2 ** (8 / 1200), n) + 0.6 * sine(f / 2, n)
    y = lp_var(y, 380 + 220 * np.sin(TAU * 0.4 * t), 2)
    return saturate(y * adsr(n, 0.01, 0.1, 0.85, rel, gate=dur), 1.8) * 0.5


def ep(f, dur, vel=0.7, rel=0.35, r=None):
    """FM electric piano (Rhodes-ish): bell-like tine + warm body"""
    n = ns(dur + rel)
    t = np.arange(n) / SR
    idx = (1.6 + 2.2 * vel) * np.exp(-t / 0.22)
    mod = np.sin(phase(np.full(n, f)) * 1.0 + 0.0)
    car = np.sin(phase(np.full(n, f)) + idx * mod)
    tine = np.sin(phase(np.full(n, f * 14.0))) * np.exp(-t / 0.035) * 0.12 * vel
    e = adsr(n, 0.003, 0.5, 0.45, rel, gate=dur) * np.exp(-t / (1.8 * (110 / f) ** 0.2 + 0.6))
    return (car * 0.7 + tine) * e * vel


def supersaw(f, dur, voices=7, spread=18.0, cutoff=5200, a=0.01, rel=0.25, vel=0.6, r=None):
    r = r or rng(6)
    n = ns(dur + rel)
    out = np.zeros((2, n))
    for i in range(voices):
        cents = (i - (voices - 1) / 2) / max(1, (voices - 1) / 2) * spread
        y = saw(f * 2 ** (cents / 1200), n, ph0=r.uniform(0, 1))
        out += pan(y, (i - (voices - 1) / 2) / max(1, (voices - 1) / 2) * 0.7)
    out = lp(out, cutoff, 2) / np.sqrt(voices)
    return out * adsr(n, a, 0.2, 0.7, rel, gate=dur)[None, :] * vel


def pad_saw(freqs, dur, vel=0.4, att=0.7, rel=1.0, cutoff=1800, r=None):
    n = ns(dur + rel)
    out = np.zeros((2, n))
    for f in freqs:
        out += supersaw(f, dur, 5, 12.0, cutoff, att, rel, 1.0, r)[:, :n]
    return out * vel / np.sqrt(max(1, len(freqs)))


def chip(f, dur, duty=0.25, vel=0.5, rel=0.03, vib=0.0):
    n = ns(dur + rel)
    t = np.arange(n) / SR
    fr = f * (1 + vib * np.sin(TAU * 6 * t) * (t > 0.08))
    y = square(fr, n, duty) * 0.5
    return y * adsr(n, 0.001, 0.05, 0.8, rel, gate=dur) * vel


def pluck(f, dur=0.5, vel=0.7, bright=0.5, r=None):
    return I.pluck(f, vel, r or rng(int(f)), max(0.15, dur), bright)


def bell(f, vel=0.6, dur=1.5, r=None):
    return I.glock(f, vel, r or rng(int(f)), dur)


# ------------------------------------------------------------------ transitions / hits
def riser(dur, f0=300.0, f1=7000.0, r=None, vel=0.7, tone=True):
    """noise sweep that builds to the end; hand the end time to impact() for a drop"""
    r = r or rng(11)
    n = ns(dur)
    t = np.arange(n) / SR
    u = t / dur
    fc = f0 * (f1 / f0) ** (u ** 1.6)
    nz = r.standard_normal(n)
    y = np.zeros(n)
    blk = 2048
    for i in range(0, n, blk):
        seg = nz[i:i + blk]
        c = fc[min(n - 1, i + blk // 2)]
        y[i:i + blk] = bp(seg, c * 0.7, c * 1.4, 1) if len(seg) > 64 else seg
    y = y * (u ** 2.2)
    if tone:
        y += 0.25 * np.sin(phase(f0 * 0.5 * (f1 / f0 * 0.5) ** (u ** 1.8))) * u ** 2
    return fades(y * vel * 0.6, 0.01, 0.002)


def downlifter(dur=1.0, r=None, vel=0.6):
    return riser(dur, 250, 6000, r, vel, tone=False)[::-1]   # a reversed riser: loud at the start, sweeping down and fading


def reverse_swell(x, dur=None):
    y = np.asarray(x)[::-1]
    return y * np.linspace(0, 1, len(y)) ** 2


def impact(dur=2.2, r=None, vel=0.9, f=48.0):
    """cinematic boom: sub drop + noise crack + long tail"""
    r = r or rng(12)
    n = ns(dur)
    t = np.arange(n) / SR
    boom = np.sin(phase(f * (1 + 2.2 * np.exp(-t / 0.09)))) * np.exp(-t / 0.7)
    crack = lp(r.standard_normal(n), 4500) * np.exp(-t / 0.05)
    body = lp(r.standard_normal(n), 400) * np.exp(-t / 0.35) * 0.6
    y = saturate(boom * 0.9 + crack * 0.6 + body, 1.6) * vel
    return fades(y, 0.0003, 0.2)


def whoosh(dur=0.5, r=None, vel=0.6, up=True):
    r = r or rng(13)
    n = ns(dur)
    t = np.arange(n) / SR
    u = t / dur
    nz = r.standard_normal(n)
    fc = (400 + 5000 * u ** 1.5) if up else (5400 - 5000 * u ** 0.8)
    y = np.zeros(n)
    blk = 1024
    for i in range(0, n, blk):
        seg = nz[i:i + blk]
        c = fc[min(n - 1, i + blk // 2)]
        y[i:i + blk] = bp(seg, c * 0.6, c * 1.6, 1) if len(seg) > 64 else seg
    env = np.sin(np.pi * np.clip(u, 0, 1)) ** 1.6
    return fades(y * env * vel, 0.004, 0.02)


# ------------------------------------------------------------------ the buffer you write notes into
class Track:
    def __init__(self, seconds, name=""):
        self.name = name
        self.n = ns(seconds)
        self.buf = np.zeros((2, self.n))

    def add(self, x, t, gain=1.0, p=0.0):
        x = np.asarray(x, float)
        if x.ndim == 1:
            x = pan(x, p)
        i = ns(t)
        if i >= self.n or i + x.shape[1] <= 0:
            return
        a = max(0, -i)
        b = min(x.shape[1], self.n - i)
        self.buf[:, i + a:i + b] += x[:, a:b] * gain
        return self

    def mixdown(self):
        return self.buf
