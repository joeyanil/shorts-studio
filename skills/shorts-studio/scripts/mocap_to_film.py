#!/usr/bin/env python3
"""mocap_to_film.py: turn FreeMoCap/MediaPipe 3D body data into a small JSON a three3d film can replay.

Input : mediapipe_body_3d_xyz.npy  (frames x 33 x 3, millimetres, from a FreeMoCap recording's output folder)
        or a CSV/parquet exported from it (--csv with columns like nose_x..; not needed for .npy)
Output: JSON {fps, frames:[{hips:[x,y,z], head:[..], lw:[..], rw:[..], lf:[..], rf:[..], lean:radians, yaw:radians}, ...]}
        Coordinates are CHARACTER-LOCAL metres, character-height-normalised, x = character's left(+)/right, y up, z forward,
        ready for ctx.Lw(c, x,y,z) -> ctx.arm(c,'Left', ...) (hands) and ctx.hips(c, dy, fwd). Heads sit ~2.2 m up in our cast, so --height 2.0.
Usage : python3 mocap_to_film.py body.npy --out mocap.json [--fps 30] [--src-fps 30] [--up z|y] [--height 2.0] [--smooth 5]
In the film: `const M = await (await fetch('/film/mocap.json')).json()` (put the file in engine/film/), then per frame
        `const f = M.frames[Math.min(M.frames.length-1, (t*M.fps)|0)]; arm(c,'Left', Lw(c,...f.lw))`.
Axes: FreeMoCap output is ground-aligned after calibration (usually Z up); pass --up y if your data is y-up. Check once with --report.
"""
import argparse, json, sys
import numpy as np

NOSE, LSH, RSH, LEL, REL, LWR, RWR, LHIP, RHIP, LKN, RKN, LAN, RAN = 0, 11, 12, 13, 14, 15, 16, 23, 24, 25, 26, 27, 28

def smooth(a, k):
    if k <= 1: return a
    pad = k // 2
    p = np.pad(a, ((pad, pad),) + ((0, 0),) * (a.ndim - 1), mode='edge')
    ker = np.hanning(k + 2)[1:-1]; ker /= ker.sum()
    return np.apply_along_axis(lambda v: np.convolve(v, ker, mode='valid'), 0, p)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('npy'); ap.add_argument('--out', default='mocap.json')
    ap.add_argument('--fps', type=float, default=30); ap.add_argument('--src-fps', type=float, default=30)
    ap.add_argument('--up', choices=['z', 'y'], default='z'); ap.add_argument('--height', type=float, default=2.0)
    ap.add_argument('--smooth', type=int, default=5); ap.add_argument('--report', action='store_true')
    a = ap.parse_args()
    P = np.load(a.npy).astype(float)
    if P.ndim != 3 or P.shape[1] < 29: sys.exit(f'expected (frames, >=29, 3), got {P.shape}')
    P = np.nan_to_num(P, nan=np.nan)
    # fill NaN gaps by linear interpolation per coordinate
    for j in range(P.shape[1]):
        for c in range(3):
            v = P[:, j, c]; bad = np.isnan(v)
            if bad.any() and (~bad).any(): v[bad] = np.interp(np.flatnonzero(bad), np.flatnonzero(~bad), v[~bad])
    if a.up == 'z': P = P[..., [0, 2, 1]] * np.array([1, 1, -1])   # (x, y=up, z=forward-ish)
    P = P / 1000.0                                                 # mm -> m
    P = smooth(P, a.smooth)
    # resample
    n = P.shape[0]; T = np.arange(0, (n - 1) / a.src_fps, 1 / a.fps)
    src = np.arange(n) / a.src_fps
    P = np.stack([np.stack([np.interp(T, src, P[:, j, c]) for c in range(3)], 1) for j in range(P.shape[1])], 1)
    hips = (P[:, LHIP] + P[:, RHIP]) / 2; sh = (P[:, LSH] + P[:, RSH]) / 2
    floor = np.percentile(np.minimum(P[:, LAN, 1], P[:, RAN, 1]), 2)
    body_h = np.median(P[:, NOSE, 1] - floor) * 1.08 or 1.7
    s = a.height / body_h                                           # scale to our character height
    # character-local axes built from the shoulder line, so "left" is always +x whatever the data's handedness:
    # lat = left (right shoulder -> left shoulder, flattened), up = +y, fwd = lat x up (right-handed: x left, y up, z forward)
    lr = P[:, LSH] - P[:, RSH]; lr[:, 1] = 0
    lat = lr / (np.linalg.norm(lr, axis=1, keepdims=True) + 1e-9)
    up = np.tile([0.0, 1.0, 0.0], (len(P), 1)); fwd = np.cross(lat, up)
    yaw = np.arctan2(fwd[:, 0], fwd[:, 2])                           # heading of the body about y (0 = facing +z)
    def local(pt):
        d = (pt - hips) * s
        return np.stack([(d * lat).sum(1), d[:, 1], (d * fwd).sum(1)], 1)
    tr = local(sh); lean = np.arctan2(tr[:, 2], tr[:, 1])      # torso lean forward (+) / back
    frames = [dict(hips=[round(float(v), 4) for v in ((hips[i] - [0, floor, 0]) * s)], head=local(P[:, NOSE])[i].round(4).tolist(),
                   lw=local(P[:, LWR])[i].round(4).tolist(), rw=local(P[:, RWR])[i].round(4).tolist(),
                   lf=local(P[:, LAN])[i].round(4).tolist(), rf=local(P[:, RAN])[i].round(4).tolist(),
                   lean=round(float(lean[i]), 4), yaw=round(float(yaw[i]), 4)) for i in range(len(T))]
    json.dump(dict(fps=a.fps, scale=round(float(s), 4), height=a.height, frames=frames), open(a.out, 'w'))
    print(f'{len(frames)} frames @ {a.fps} fps ({len(frames)/a.fps:.1f} s), scale {s:.3f}, wrote {a.out}')
    if a.report:
        h = np.array([f['head'][1] for f in frames]); print('head y (local) min/med/max', h.min().round(2), np.median(h).round(2), h.max().round(2),
              '(should be ~ +0.6..0.9 above the hips for a standing person; if ~0 or negative, try --up y)')

if __name__ == '__main__':
    main()
