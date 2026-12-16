"""H2: at p=0.5 the 10 stored features are 5 antipodal pairs (two features sharing one axis, opposite signs).

Analyses the weights already saved by H1 - no new training. Plan registered BEFORE opening those weights.
"""
import glob
import json
import os

import numpy as np

SUPPORT_MIN = 0.9      # mean fraction of stored features with an antipodal partner at p=0.5
FALSIFY_MAX = 0.5
COS_THR = -0.9         # "antipodal" = cosine between directions below this

PREREG = {
    "id": "H2",
    "claim": ("At p=0.5 (10 features stored in 5 dims) the network stores 5 antipodal pairs: "
              "each stored feature has exactly one partner pointing in the opposite direction."),
    "setup": {"data": "weights saved by H1 (job 008_h1_sparsity)", "p": 0.5, "stored_threshold": 0.5,
              "antipodal_cosine_below": COS_THR, "partner_must_be_mutual": True,
              "baseline": "10 random unit directions in 5 dims"},
    "prediction": (f"Mean over seeds of the fraction of stored features that have a mutual partner with "
                   f"cosine < {COS_THR} is >= {SUPPORT_MIN}, and far above the random-direction baseline."),
    "falsifier": (f"FALSIFIED if that mean fraction is < {FALSIFY_MAX}; INCONCLUSIVE in between. "
                  "Other p values are reported as exploratory only and do not decide the verdict."),
}


def analyse_W(W, thr=0.5, cos_thr=COS_THR):
    W = np.asarray(W, dtype=float)
    norms = np.linalg.norm(W, axis=0)
    idx = np.where(norms > thr)[0]
    if len(idx) < 2:
        return {"n_stored": int(len(idx)), "frac_antipodal": 0.0, "max_abs_cos_mean": 0.0}
    U = W[:, idx] / norms[idx]
    C = U.T @ U
    np.fill_diagonal(C, 0.0)
    partner = C.argmin(axis=1)                          # most opposite direction
    ok = (C[np.arange(len(idx)), partner] < cos_thr) & (partner[partner] == np.arange(len(idx)))
    return {"n_stored": int(len(idx)), "frac_antipodal": float(ok.mean()),
            "max_abs_cos_mean": float(np.abs(C).max(axis=1).mean())}


def random_baseline(n_vec, dim=5, trials=2000, seed=0):
    rng = np.random.default_rng(seed)
    fr = []
    for _ in range(trials):
        W = rng.normal(size=(dim, n_vec))
        fr.append(analyse_W(W / np.linalg.norm(W, axis=0), thr=0.5)["frac_antipodal"])
    return float(np.mean(fr))


def load_runs(runs_dir):
    out = []
    for f in sorted(glob.glob(os.path.join(runs_dir, "h1_*.json"))):
        d = json.load(open(f))
        if isinstance(d, dict) and "W" in d and "p" in d:
            out.append(d)
    return out


def run(lab, runs_dir):
    runs = load_runs(runs_dir)
    if not runs:
        raise SystemExit(f"no saved H1 weights found in {runs_dir}")
    per_p = {}
    for r in runs:
        per_p.setdefault(r["p"], []).append(analyse_W(r["W"]))
    summary = {"n_runs": len(runs), "per_p": {}}
    for p, lst in sorted(per_p.items(), reverse=True):
        n_stored = float(np.mean([x["n_stored"] for x in lst]))
        summary["per_p"][str(p)] = {
            "n_stored": n_stored,
            "frac_antipodal_mean": float(np.mean([x["frac_antipodal"] for x in lst])),
            "frac_antipodal_min": float(np.min([x["frac_antipodal"] for x in lst])),
            "mean_max_abs_cos": float(np.mean([x["max_abs_cos_mean"] for x in lst])),
            "random_baseline": random_baseline(int(round(n_stored))),
        }
    m = summary["per_p"]["0.5"]["frac_antipodal_mean"]
    summary["verdict"] = ("SUPPORTED" if m >= SUPPORT_MIN else "FALSIFIED" if m < FALSIFY_MAX else "INCONCLUSIVE")
    lab.save_json("runs", "h2_summary.json", summary)
    lab.log("verdict", id="H2", verdict=summary["verdict"], frac=m)
    return summary


def report(s):
    lines = [f"H2 report ({s['n_runs']} saved runs)",
             "p      stored  antipodal(mean/min)  random-baseline  mean max|cos|"]
    for p, e in s["per_p"].items():
        tag = "" if p == "0.5" else "  (exploratory)"
        lines.append(f"{p:<6} {e['n_stored']:<7.1f} {e['frac_antipodal_mean']:.2f} / {e['frac_antipodal_min']:.2f}"
                     f"          {e['random_baseline']:.3f}            {e['mean_max_abs_cos']:.2f}{tag}")
    lines.append(f"verdict (decided on p=0.5 only): {s['verdict']}")
    return "\n".join(lines)
