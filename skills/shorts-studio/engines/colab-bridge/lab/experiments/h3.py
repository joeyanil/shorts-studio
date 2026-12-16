"""H3: can a sparse autoencoder (SAE) recover the true feature directions from the network's hidden activations?

We know the answer key (columns of W). Baselines: neuron axes, PCA directions, random directions.
Plan registered BEFORE running. The SAE L1 strength is chosen by the answer key itself ("oracle"),
which is generous to the SAE; every L1 value is reported.
"""
import glob
import json
import os

import numpy as np
import torch

from labcore import toy

PS = [0.05, 0.2, 0.5]
MODEL_SEEDS = [0, 1, 2]
L1S = [1e-3, 3e-3, 1e-2, 3e-2]
N_LATENT = 20
N_SAMPLES = 100_000
SAE_STEPS, SAE_BATCH, SAE_LR = 8000, 1024, 3e-3
CONTROL_MIN = 0.95
STORED_THR = 0.5

PREREG = {
    "id": "H3",
    "claim": ("An SAE with 20 latents trained on the 5-dim hidden activations recovers the true feature "
              "directions at high sparsity (p=0.05) but recovers fewer of them at p=0.5, where features "
              "sit in antipodal pairs whose contributions cancel on a shared axis."),
    "setup": {"models": "H1 weights, p in [0.05, 0.2, 0.5], model seeds 0-2", "sae": "ReLU encoder, unit-norm decoder, L1",
              "l1_values": L1S, "n_latent": N_LATENT, "score": "mean over stored true features of best signed cosine "
              "to any SAE decoder column (baselines may use either sign: generous to them)",
              "baselines": ["neuron axes (5)", "PCA directions (5)", "20 random directions"],
              "l1_selection": "oracle (best score over L1 values), reported with all L1 values",
              "positive_control": f"same SAE on 5 orthogonal features (no superposition, p=0.05) must score >= {CONTROL_MIN}, "
                                  "otherwise the SAE is not working and H3 is INVALID"},
    "prediction": ("H3a: at p=0.05 the SAE score is >= 0.9 and at least 0.1 above the best baseline. "
                   "H3b: the SAE score at p=0.5 is at least 0.15 lower than at p=0.05."),
    "falsifier": ("H3a FALSIFIED if SAE score at p=0.05 <= best baseline + 0.05 (INCONCLUSIVE in between). "
                  "H3b FALSIFIED if score(p=0.5) >= score(p=0.05) - 0.05 (INCONCLUSIVE in between)."),
}


def unit(M):
    return M / np.maximum(np.linalg.norm(M, axis=0, keepdims=True), 1e-12)


def score_dirs(true_dirs, atoms, signed=True):
    C = unit(true_dirs).T @ unit(atoms)
    if not signed:
        C = np.abs(C)
    return float(C.max(axis=1).mean())


def score_acts(x, z):
    """mean over true features of best correlation between true value x_i and any latent z_j."""
    xs = (x - x.mean(0)) / (x.std(0) + 1e-9)
    zs = (z - z.mean(0)) / (z.std(0) + 1e-9)
    C = xs.T @ zs / len(x)
    return float(np.nan_to_num(C).max(axis=1).mean())


def sae_train(h, n_latent, l1, seed, steps=SAE_STEPS, batch=SAE_BATCH, lr=SAE_LR):
    toy.set_seed(seed)
    d = h.shape[1]
    D0 = torch.randn(d, n_latent)
    D0 = D0 / D0.norm(dim=0, keepdim=True)
    dec = torch.nn.Parameter(D0.clone())
    enc_w = torch.nn.Parameter(D0.clone().T.contiguous())
    enc_b = torch.nn.Parameter(torch.zeros(n_latent))
    dec_b = torch.nn.Parameter(torch.zeros(d))
    opt = torch.optim.Adam([dec, enc_w, enc_b, dec_b], lr=lr)
    n = h.shape[0]
    for _ in range(steps):
        hb = h[torch.randint(0, n, (batch,))]
        z = torch.relu(hb @ enc_w.T + enc_b)
        loss = ((z @ dec.T + dec_b - hb) ** 2).sum(1).mean() + l1 * z.sum(1).mean()
        opt.zero_grad(set_to_none=True)
        loss.backward()
        opt.step()
        with torch.no_grad():
            dec /= dec.norm(dim=0, keepdim=True).clamp_min(1e-8)
    with torch.no_grad():
        z = torch.relu(h @ enc_w.T + enc_b)
        mse = float(((z @ dec.T + dec_b - h) ** 2).sum(1).mean())
        l0 = float((z > 1e-3).float().sum(1).mean())
    return dec.detach().numpy(), z.numpy(), mse, l0


def load_models(runs_dir):
    out = {}
    for f in sorted(glob.glob(os.path.join(runs_dir, "h1_*.json"))):
        d = json.load(open(f))
        if isinstance(d, dict) and "W" in d and d["p"] in PS and d["seed"] in MODEL_SEEDS:
            out[(d["p"], d["seed"])] = np.array(d["W"])
    return out


def evaluate_model(W, p, seed, n_samples=N_SAMPLES, steps=SAE_STEPS, l1s=L1S):
    toy.set_seed(777 + seed)
    x = toy.make_batch(n_samples, W.shape[1], p)
    h = x @ torch.tensor(W, dtype=torch.float32).T
    stored = np.where(np.linalg.norm(W, axis=0) > STORED_THR)[0]
    true = W[:, stored]
    xs = x.numpy()[:, stored]
    rng = np.random.default_rng(seed)
    hn = h.numpy()
    _, _, Vt = np.linalg.svd(hn - hn.mean(0), full_matrices=False)
    res = {"n_stored": int(len(stored)),
           "baseline_neurons": score_dirs(true, np.eye(W.shape[0]), signed=False),
           "baseline_pca": score_dirs(true, Vt.T, signed=False),
           "baseline_random20": score_dirs(true, rng.normal(size=(W.shape[0], N_LATENT)), signed=False),
           "sae": {}}
    for l1 in l1s:
        dec, z, mse, l0 = sae_train(h, N_LATENT, l1, seed, steps=steps)
        res["sae"][str(l1)] = {"dir_score": score_dirs(true, dec, signed=True),
                               "act_score": score_acts(xs, z), "mse": mse, "l0": l0}
    return res


def verdict_a(sae, base):
    if sae >= 0.9 and sae >= base + 0.1:
        return "SUPPORTED"
    return "FALSIFIED" if sae <= base + 0.05 else "INCONCLUSIVE"


def verdict_b(s_dense, s_sparse):
    if s_dense <= s_sparse - 0.15:
        return "SUPPORTED"
    return "FALSIFIED" if s_dense >= s_sparse - 0.05 else "INCONCLUSIVE"


def positive_control(steps=SAE_STEPS, n_samples=N_SAMPLES, l1s=L1S):
    """Easy case with a known answer: 5 orthogonal features, nothing to untangle."""
    W = np.zeros((5, 20))
    W[:, :5] = np.eye(5)
    r = evaluate_model(W, 0.05, 0, n_samples, steps, l1s)
    return max(v["dir_score"] for v in r["sae"].values())


def run(lab, runs_dir, steps=SAE_STEPS, n_samples=N_SAMPLES, l1s=L1S, seeds=MODEL_SEEDS, quiet=False):
    ctrl, _ = lab.cached("h3_control", dict(steps=steps, n=n_samples, l1s=l1s),
                         lambda: {"score": positive_control(steps, n_samples, l1s)})
    if not quiet:
        print(f"  positive control (no superposition) SAE score = {ctrl['score']:.2f}", flush=True)
    models = {k: v for k, v in load_models(runs_dir).items() if k[1] in seeds}
    if not models:
        raise SystemExit(f"no H1 weights in {runs_dir}")
    per = {}
    for (p, seed), W in sorted(models.items(), reverse=True):
        r, hit = lab.cached("h3", dict(p=p, seed=seed, steps=steps, n=n_samples, l1s=l1s),
                            lambda: evaluate_model(W, p, seed, n_samples, steps, l1s))
        per.setdefault(p, []).append(r)
        if not quiet:
            best = max(v["dir_score"] for v in r["sae"].values())
            print(f"  p={p:<5} model_seed={seed} stored={r['n_stored']} best_sae={best:.2f} "
                  f"neurons={r['baseline_neurons']:.2f} pca={r['baseline_pca']:.2f} "
                  f"rand20={r['baseline_random20']:.2f}", flush=True)
    summary = {"per_p": {}, "control_score": ctrl["score"]}
    for p, lst in per.items():
        by_l1 = {str(l): float(np.mean([r["sae"][str(l)]["dir_score"] for r in lst])) for l in l1s}
        act_l1 = {str(l): float(np.mean([r["sae"][str(l)]["act_score"] for r in lst])) for l in l1s}
        l0_l1 = {str(l): float(np.mean([r["sae"][str(l)]["l0"] for r in lst])) for l in l1s}
        base = {k: float(np.mean([r[f"baseline_{k}"] for r in lst])) for k in ["neurons", "pca", "random20"]}
        summary["per_p"][str(p)] = {"n_stored": float(np.mean([r["n_stored"] for r in lst])),
                                    "sae_dir_by_l1": by_l1, "sae_act_by_l1": act_l1, "sae_l0_by_l1": l0_l1,
                                    "sae_best": max(by_l1.values()), "baselines": base,
                                    "best_baseline": max(base.values())}
    a = summary["per_p"]["0.05"]
    summary["H3a"] = verdict_a(a["sae_best"], a["best_baseline"])
    summary["H3b"] = verdict_b(summary["per_p"]["0.5"]["sae_best"], a["sae_best"])
    if ctrl["score"] < CONTROL_MIN:
        summary["H3a"] = summary["H3b"] = "INVALID (SAE failed the positive control)"
    lab.save_json("runs", "h3_summary.json", summary)
    lab.log("verdict", id="H3", H3a=summary["H3a"], H3b=summary["H3b"])
    return summary


def report(s):
    lines = ["H3 report: SAE recovery of true feature directions (mean best cosine, stored features)",
             "p      stored  SAE(best)  neurons  PCA   rand20  | SAE by L1 (dir) | L0"]
    for p, e in sorted(s["per_p"].items(), key=lambda kv: -float(kv[0])):
        b = e["baselines"]
        bl = " ".join(f"{v:.2f}" for v in e["sae_dir_by_l1"].values())
        l0 = " ".join(f"{v:.1f}" for v in e["sae_l0_by_l1"].values())
        lines.append(f"{p:<6} {e['n_stored']:<7.1f} {e['sae_best']:.2f}       {b['neurons']:.2f}     "
                     f"{b['pca']:.2f}  {b['random20']:.2f}   | {bl} | {l0}")
    lines.append(f"L1 values in order: {L1S}")
    lines.append(f"positive control (no superposition): {s['control_score']:.2f} (must be >= {CONTROL_MIN})")
    lines += [f"H3a (SAE >=0.9 and >=0.1 over best baseline at p=0.05): {s['H3a']}",
              f"H3b (score at p=0.5 >= 0.15 lower than at p=0.05): {s['H3b']}"]
    return "\n".join(lines)
