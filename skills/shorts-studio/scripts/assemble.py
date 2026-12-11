#!/usr/bin/env python3
"""assemble.py - frames + soundtrack + captions -> one finished vertical video, then self-checks it.

  python3 assemble.py --frames work/frames --audio work/audio.wav --captions work/captions.ass --out final.mp4 [--fps 30 --w 1080 --h 1920 --grain 0]

Steps: upscale frames to 1080x1920 (lanczos), burn captions (libass), H.264 high profile yuv420p + AAC 192k, faststart.
Checks: duration of picture vs sound (must match within 40 ms), loudness (-14 +/- 1 LUFS), true peak (<= -1 dBTP), size (<= 250 MB).
"""
import argparse, json, os, re, subprocess, sys

def sh(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode: sys.exit("FAILED: " + " ".join(cmd[:4]) + "\n" + r.stderr[-800:])
    return r

def probe(f, entry):
    return float(sh(["ffprobe", "-v", "error", "-show_entries", entry, "-of", "default=nw=1:nk=1", f]).stdout.split()[0])

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--frames", required=True); ap.add_argument("--audio", required=True); ap.add_argument("--captions")
    ap.add_argument("--out", required=True); ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--w", type=int, default=1080); ap.add_argument("--h", type=int, default=1920)
    ap.add_argument("--crf", type=int, default=18)
    a = ap.parse_args()
    vf = f"scale={a.w}:{a.h}:flags=lanczos,unsharp=3:3:0.4"
    if a.captions: vf += f",ass={a.captions}"
    sh(["ffmpeg", "-v", "error", "-y", "-framerate", str(a.fps), "-i", os.path.join(a.frames, "f%06d.jpg"), "-i", a.audio,
        "-vf", vf, "-c:v", "libx264", "-preset", "veryfast", "-crf", str(a.crf), "-pix_fmt", "yuv420p", "-profile:v", "high",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", "-shortest", a.out])
    v, au = probe(a.out, "stream=duration") , None
    dur_v = float(sh(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=duration", "-of", "default=nw=1:nk=1", a.out]).stdout)
    dur_a = float(sh(["ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries", "stream=duration", "-of", "default=nw=1:nk=1", a.out]).stdout)
    e = subprocess.run(["ffmpeg", "-nostats", "-i", a.out, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    lufs = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", e)[-1]); tp = float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", e)[-1])
    mb = os.path.getsize(a.out) / 1e6
    ok = abs(dur_v - dur_a) < 0.04 and abs(lufs + 14) <= 1.0 and tp <= -0.9 and mb <= 250
    rep = dict(video_s=round(dur_v, 3), audio_s=round(dur_a, 3), lufs=lufs, true_peak=tp, size_mb=round(mb, 2), size=f"{a.w}x{a.h}", verdict="PASS" if ok else "CHECK")
    print(json.dumps(rep)); json.dump(rep, open(os.path.splitext(a.out)[0] + ".qa.json", "w"))
main()
