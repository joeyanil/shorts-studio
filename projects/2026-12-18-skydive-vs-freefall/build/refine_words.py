#!/usr/bin/env python3
"""refine_words.py - verification + refinement of word start times against the real audio.
Kokoro gives exact LINE times (each line is its own clip) but word times inside a line are estimates.
Here we look for a real energy dip near each estimated word boundary and snap to the rise after it.
Words with no clear dip (continuous speech) keep their estimate; both numbers are reported.
Writes audio/voice/timeline.refined.json and qa/sync_report.json."""
import json, os, sys, numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.abspath(os.path.join(ROOT, "../../skills/shorts-studio/engines/soundlab")))
from dsp import read_wav
tl = json.load(open(f"{ROOT}/audio/voice/timeline.json"))
y, sr = read_wav(f"{ROOT}/audio/voice/voice.wav"); y = y.mean(0) if y.ndim > 1 else y
hop = int(sr * .004); win = int(sr * .012)
n = (len(y) - win) // hop
env = np.array([np.sqrt(np.mean(y[i*hop:i*hop+win]**2) + 1e-12) for i in range(n)])
db = 20 * np.log10(env + 1e-9); k = np.ones(3) / 3; dbs = np.convolve(db, k, 'same')
T = lambda i: i * hop / sr
idx = lambda t: int(max(0, min(n - 1, round(t * sr / hop))))
report = dict(lines=[], words=[]); shifts = []
# 1) line starts: where does the energy actually rise?
for l in tl["lines"]:
    a, b = idx(l["start"] - .08), idx(l["start"] + .20); seg = dbs[a:b]; peak = dbs[idx(l["start"]):idx(l["start"] + .3)].max()
    thr = peak - 26; on = next((a + j for j, v in enumerate(seg) if v > thr), None)
    report["lines"].append(dict(id=l["id"], start=l["start"], onset=round(T(on), 3) if on is not None else None, diff_ms=round((T(on) - l["start"]) * 1000) if on is not None else None))
# the first word of each line starts where the voice is actually heard
onset = {r["id"]: r["onset"] for r in report["lines"] if r["onset"] is not None}
for l in tl["lines"]:
    if l["id"] in onset: l["start_clip"] = l["start"]; l["start"] = round(onset[l["id"]], 3)
# 2) word boundaries inside each line
words = tl["words"]; out = []
for w in words:
    w = dict(w); w["start_est"] = w["start"]; out.append(w)
by = {}
for w in out: by.setdefault(w["line"], []).append(w)
for lid, ws in by.items():
    if lid in onset: ws[0]["start"] = round(onset[lid], 3)
for lid, ws in by.items():
    for i in range(1, len(ws)):
        est = ws[i]["start_est"]; a, b = idx(est - .085), idx(est + .085); seg = dbs[a:b + 1]
        if len(seg) < 4: continue
        j = int(np.argmin(seg)); lo = a + j; ref = dbs[max(0, a - 20):b + 20]; depth = np.percentile(ref, 80) - seg[j]
        if depth >= 6.0:
            r = lo
            while r < n - 1 and dbs[r + 1] < dbs[lo] + 4 and (r - lo) * hop / sr < .06: r += 1
            new = T(r)
            if i > 0 and new <= ws[i - 1]["start"] + .05: continue
            shifts.append((new - est) * 1000); ws[i]["start"] = round(new, 3); ws[i]["refined"] = True
        report["words"].append(dict(line=lid, word=ws[i]["w"], est=round(est, 3), final=ws[i]["start"], depth_db=round(float(depth), 1), refined=bool(ws[i].get("refined"))))
    for i in range(len(ws) - 1): ws[i]["end"] = round(max(ws[i]["start"] + .05, ws[i + 1]["start"] - .02), 3)
tl["words"] = out; json.dump(tl, open(f"{ROOT}/audio/voice/timeline.refined.json", "w"), indent=1)
os.makedirs(f"{ROOT}/qa", exist_ok=True)
report["summary"] = dict(words_checked=len(report["words"]), words_snapped=len(shifts), mean_abs_shift_ms=round(float(np.mean(np.abs(shifts))), 1) if shifts else 0, max_abs_shift_ms=round(float(np.max(np.abs(shifts))), 1) if shifts else 0,
                         line_onset_max_abs_ms=max(abs(l["diff_ms"]) for l in report["lines"] if l["diff_ms"] is not None))
json.dump(report, open(f"{ROOT}/qa/sync_report.json", "w"), indent=1); print(json.dumps(report["summary"]))
