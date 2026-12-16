"""H1: sparse features get packed into fewer dimensions (superposition); dense ones do not.

Thresholds below are fixed BEFORE the experiment is run and committed as prereg/H1.json.
"""
import hashlib
import json
import os

import numpy as np

from labcore import metrics, toy

N_FEATURES, N_HIDDEN = 20, 5
PS = [0.9, 0.5, 0.2, 0.05]          # probability that a feature is active
THRS = [0.3, 0.5, 0.7]              # "represented" = column norm above threshold
PRIMARY_THR = 0.5
DENSE_MAX = 6.0                     # supported needs: mean represented at p=0.9 <= this
SPARSE_MIN = 8.0                    # ... and mean represented at p=0.05 >= this
FALSIFY_SPARSE_MAX = 6.0            # falsified if mean represented at p=0.05 <= this

PREREG = {
    "id": "H1",
    "claim": ("With sparse features a network packs more features than it has dimensions "
              "(superposition). With dense features it does not."),
    "setup": {"n_features": N_FEATURES, "n_hidden": N_HIDDEN, "p_values": PS,
              "equal_importance": True, "represented_threshold": PRIMARY_THR,
              "robustness_thresholds": THRS},
    "prediction": (f"Mean number of represented features (column norm > {PRIMARY_THR}) is "
                   f"<= {DENSE_MAX} at p=0.9 and >= {SPARSE_MIN} at p=0.05, and does not "
                   "decrease as p decreases. Secondary: at p=0.05 the trained loss is below "
                   "0.9 x the no-superposition reference loss."),
    "falsifier": (f"H1 is FALSIFIED if mean represented features at p=0.05 is <= "
                  f"{FALSIFY_SPARSE_MAX}. Between the two bounds the result is INCONCLUSIVE. "
                  "If the verdict changes with the threshold (0.3/0.5/0.7) it is flagged "
                  "threshold-sensitive."),
}


def prereg_hash():
    return hashlib.md5(json.dumps(PREREG, sort_keys=True).encode()).hexdigest()[:8]


def write_prereg(directory):
    os.makedirs(directory, exist_ok=True)
    path = os.path.join(directory, "H1.json")
    if os.path.exists(path):
        return path, False                      # never overwrite a registered plan
    with open(path, "w") as f:
        json.dump({**PREREG, "hash": prereg_hash()}, f, indent=1)
    return path, True


def check_prereg(directory):
    """Refuse to run unless the plan was registered first and still matches the code."""
    path = os.path.join(directory, "H1.json")
    if not os.path.exists(path):
        raise SystemExit("No pre-registration found (prereg/H1.json). Register first: python run.py prereg")
    saved = json.load(open(path))
    if saved.get("hash") != prereg_hash():
        raise SystemExit("Code thresholds differ from the registered plan. Do not edit after registering.")
    return saved["hash"]


def verdict_for(mean_reps):
    dense, sparse = mean_reps[0.9], mean_reps[0.05]
    if sparse <= FALSIFY_SPARSE_MAX:
        return "FALSIFIED"
    if dense <= DENSE_MAX and sparse >= SPARSE_MIN:
        return "SUPPORTED"
    return "INCONCLUSIVE"


def run(lab, seeds=5, steps=4000, device="cpu", fresh=False, quiet=False):
    rows = []
    for p in PS:
        for seed in range(seeds):
            cfg = dict(n=N_FEATURES, m=N_HIDDEN, p=p, seed=seed, steps=steps,
                       batch=1024, lr=1e-2)
            res, was_cached = lab.cached(
                "h1", cfg,
                lambda: toy.train(N_FEATURES, N_HIDDEN, p, seed, steps=steps, device=device),
                fresh=fresh)
            W = np.array(res["W"])
            ref = metrics.reference_loss(N_FEATURES, N_HIDDEN, p)
            rows.append({
                "p": p, "seed": seed, "eval_loss": res["eval_loss"], "ref_loss": ref,
                "ratio": res["eval_loss"] / ref,
                "reps": {str(t): metrics.n_represented(W, t) for t in THRS},
                "sumD": float(metrics.feature_dimensionality(W).sum()),
                "norms_sorted": sorted(metrics.feature_norms(W).tolist(), reverse=True),
            })
            if not quiet:
                print(f"  p={p:<5} seed={seed} loss={res['eval_loss']:.4f} "
                      f"reps@0.5={rows[-1]['reps']['0.5']} {'(cached)' if was_cached else ''}", flush=True)

    summary = {"prereg_hash": prereg_hash(), "seeds": seeds, "steps": steps, "per_p": {}}
    for p in PS:
        r = [x for x in rows if x["p"] == p]
        entry = {"loss": float(np.mean([x["eval_loss"] for x in r])),
                 "ref_loss": r[0]["ref_loss"],
                 "ratio": float(np.mean([x["ratio"] for x in r])),
                 "sumD": float(np.mean([x["sumD"] for x in r]))}
        for t in THRS:
            v = [x["reps"][str(t)] for x in r]
            entry[f"reps_{t}_mean"] = float(np.mean(v))
            entry[f"reps_{t}_std"] = float(np.std(v))
        summary["per_p"][str(p)] = entry
    verdicts = {}
    for t in THRS:
        mr = {p: summary["per_p"][str(p)][f"reps_{t}_mean"] for p in PS}
        verdicts[str(t)] = verdict_for(mr)
    mr = {p: summary["per_p"][str(p)][f"reps_{PRIMARY_THR}_mean"] for p in PS}
    means = [mr[p] for p in PS]                  # PS goes dense -> sparse
    summary["verdict"] = verdicts[str(PRIMARY_THR)]
    summary["verdict_by_threshold"] = verdicts
    summary["threshold_sensitive"] = len(set(verdicts.values())) > 1
    summary["monotonic_non_decreasing_with_sparsity"] = bool(
        all(means[i] <= means[i + 1] + 0.5 for i in range(len(means) - 1)))
    summary["secondary_loss_check"] = bool(summary["per_p"]["0.05"]["ratio"] < 0.9)
    lab.save_json("runs", "h1_summary.json", summary)
    lab.save_json("runs", "h1_rows.json", rows)
    lab.log("verdict", id="H1", verdict=summary["verdict"], by_threshold=verdicts,
            threshold_sensitive=summary["threshold_sensitive"])
    make_figure(lab, rows, summary)
    return summary, rows


def make_figure(lab, rows, summary):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(1, 2, figsize=(11, 4))
    for p in PS:
        r = [x for x in rows if x["p"] == p and x["seed"] == 0][0]
        ax[0].plot(range(1, N_FEATURES + 1), r["norms_sorted"], marker="o", label=f"p={p}")
    ax[0].axhline(PRIMARY_THR, color="gray", ls="--", lw=1)
    ax[0].axvline(N_HIDDEN + 0.5, color="red", ls=":", lw=1)
    ax[0].set_xlabel("feature rank (sorted)"); ax[0].set_ylabel("direction length ||W_i||")
    ax[0].set_title("How strongly each feature is stored (seed 0)"); ax[0].legend()
    xs = PS
    for t in THRS:
        m = [summary["per_p"][str(p)][f"reps_{t}_mean"] for p in PS]
        s = [summary["per_p"][str(p)][f"reps_{t}_std"] for p in PS]
        ax[1].errorbar(xs, m, yerr=s, marker="o", capsize=3, label=f"threshold {t}")
    ax[1].axhline(N_HIDDEN, color="red", ls=":", lw=1, label="n_hidden = 5")
    ax[1].set_xscale("log"); ax[1].invert_xaxis()
    ax[1].set_xlabel("feature probability p (sparser →)"); ax[1].set_ylabel("features represented")
    ax[1].set_title("Superposition vs sparsity"); ax[1].legend()
    fig.tight_layout()
    fig.savefig(lab.path("figures", "h1.png"), dpi=110)
    plt.close(fig)


def report(summary):
    lines = [f"H1 report  (prereg {summary['prereg_hash']}, {summary['seeds']} seeds, {summary['steps']} steps)",
             "p      reps@.3    reps@.5    reps@.7    loss    ref     loss/ref  sumD"]
    for p in PS:
        e = summary["per_p"][str(p)]
        f = lambda t: f"{e[f'reps_{t}_mean']:.1f}±{e[f'reps_{t}_std']:.1f}"
        lines.append(f"{p:<6} {f(0.3):<10} {f(0.5):<10} {f(0.7):<10} {e['loss']:.3f}  {e['ref_loss']:.3f}  "
                     f"{e['ratio']:.2f}      {e['sumD']:.2f}")
    lines += [f"verdict (thr 0.5): {summary['verdict']}",
              f"verdict by threshold: {summary['verdict_by_threshold']}  sensitive={summary['threshold_sensitive']}",
              f"monotonic with sparsity: {summary['monotonic_non_decreasing_with_sparsity']}",
              f"secondary (loss<0.9*ref at p=0.05): {summary['secondary_loss_check']}"]
    return "\n".join(lines)
