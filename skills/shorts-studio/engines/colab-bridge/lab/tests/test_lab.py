import os
import sys

import numpy as np
import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from labcore import metrics, toy  # noqa: E402
from labcore.core import Lab, default_root  # noqa: E402
from experiments import h1  # noqa: E402


def test_batch_sparsity_and_range():
    toy.set_seed(0)
    x = toy.make_batch(200_000, 20, 0.2)
    assert x.shape == (200_000, 20)
    assert abs((x > 0).float().mean().item() - 0.2) < 0.01
    assert x.min() >= 0 and x.max() <= 1


def test_model_shapes_and_nonneg():
    m = toy.ToyModel(20, 5)
    out = m(toy.make_batch(7, 20, 0.5))
    assert out.shape == (7, 20) and (out >= 0).all()


def test_training_reduces_loss():
    r = toy.train(p=0.5, seed=0, steps=400, eval_samples=5000)
    first, last = r["curve"][0][1], r["curve"][-1][1]
    assert last < first * 0.8


def test_training_is_deterministic():
    a = toy.train(p=0.2, seed=3, steps=150, eval_samples=2000)
    b = toy.train(p=0.2, seed=3, steps=150, eval_samples=2000)
    assert a["W"] == b["W"] and a["eval_loss"] == b["eval_loss"]
    c = toy.train(p=0.2, seed=4, steps=150, eval_samples=2000)
    assert a["W"] != c["W"]


def test_metrics_known_cases():
    W = np.zeros((5, 20)); W[:, :5] = np.eye(5)          # 5 perfect, orthogonal features
    assert metrics.n_represented(W) == 5
    D = metrics.feature_dimensionality(W)
    assert np.allclose(D[:5], 1) and np.allclose(D[5:], 0)
    # 2 features sharing 1 dimension (antipodal pair): each gets half a dimension
    W2 = np.zeros((1, 2)); W2[0] = [1, -1]
    assert np.allclose(metrics.feature_dimensionality(W2), [0.5, 0.5])
    # sum of dimensionalities never exceeds n_hidden
    rng = np.random.default_rng(0)
    for _ in range(20):
        Wr = rng.normal(size=(5, 20))
        assert metrics.feature_dimensionality(Wr).sum() <= 5 + 1e-6


def test_reference_loss_matches_simulation():
    toy.set_seed(1)
    x = toy.make_batch(400_000, 20, 0.5)
    sim = ((x[:, 5:] - x[:, 5:].mean(0)) ** 2).sum(1).mean().item()
    assert abs(sim - metrics.reference_loss(20, 5, 0.5)) < 0.02


def test_lab_log_prereg_cache(tmp_path):
    lab = Lab(str(tmp_path))
    assert lab.prereg("X", "c", "p", "f") is True
    assert lab.prereg("X", "other", "other", "other") is False       # never overwritten
    assert [r["claim"] for r in lab.read_log() if r["kind"] == "prereg"] == ["c"]
    calls = []
    cfg = {"a": 1}
    r1, c1 = lab.cached("t", cfg, lambda: calls.append(1) or {"v": 1})
    r2, c2 = lab.cached("t", cfg, lambda: calls.append(1) or {"v": 2})
    assert (c1, c2) == (False, True) and r2 == {"v": 1} and len(calls) == 1
    r3, c3 = lab.cached("t", {"a": 2}, lambda: {"v": 3})               # new config -> recompute
    assert c3 is False and r3 == {"v": 3}
    # corrupt cache file is recomputed, not crashed on
    from labcore.core import config_hash
    (tmp_path / "runs" / f"t_{config_hash(cfg)}.json").write_text("{broken")
    r4, c4 = lab.cached("t", cfg, lambda: {"v": 9})
    assert c4 is False and r4 == {"v": 9}


def test_default_root_priority(monkeypatch, tmp_path):
    monkeypatch.setenv("JOB_OUT", str(tmp_path / "job"))
    monkeypatch.delenv("LAB_DATA", raising=False)
    assert default_root()[0] == str(tmp_path / "job")
    monkeypatch.setenv("LAB_DATA", str(tmp_path / "data"))
    assert default_root()[0] == str(tmp_path / "data")


def test_prereg_gate(tmp_path):
    with pytest.raises(SystemExit):
        h1.check_prereg(str(tmp_path))                                  # no plan -> refuse to run
    h1.write_prereg(str(tmp_path))
    assert h1.check_prereg(str(tmp_path)) == h1.prereg_hash()
    path, new = h1.write_prereg(str(tmp_path))
    assert new is False


def test_verdict_logic():
    assert h1.verdict_for({0.9: 5.0, 0.05: 15.0}) == "SUPPORTED"
    assert h1.verdict_for({0.9: 5.0, 0.05: 5.0}) == "FALSIFIED"
    assert h1.verdict_for({0.9: 5.0, 0.05: 7.0}) == "INCONCLUSIVE"
    assert h1.verdict_for({0.9: 12.0, 0.05: 15.0}) == "INCONCLUSIVE"   # dense also packs: not the claim


def test_h1_end_to_end_tiny(tmp_path):
    lab = Lab(str(tmp_path))
    summary, rows = h1.run(lab, seeds=2, steps=150, quiet=True)
    assert len(rows) == 2 * len(h1.PS)
    assert summary["verdict"] in {"SUPPORTED", "FALSIFIED", "INCONCLUSIVE"}
    for f in ["runs/h1_summary.json", "runs/h1_rows.json", "figures/h1.png"]:
        assert (tmp_path / f).exists()
    assert "H1 report" in h1.report(summary)
    # second call must be served from cache (resume after a disconnect)
    _, rows2 = h1.run(lab, seeds=2, steps=150, quiet=True)
    assert rows2 == rows


def test_h2_analysis_known_geometry():
    from experiments import h2
    W = np.zeros((5, 20))
    for k in range(5):                      # 5 perfect antipodal pairs
        W[k, 2 * k], W[k, 2 * k + 1] = 1, -1
    r = h2.analyse_W(W)
    assert r["n_stored"] == 10 and r["frac_antipodal"] == 1.0
    Wo = np.zeros((5, 20)); Wo[:, :5] = np.eye(5)   # orthogonal, no pairs
    assert h2.analyse_W(Wo)["frac_antipodal"] == 0.0
    assert h2.random_baseline(10, trials=200) < 0.15  # chance level is small (~0.07)


def test_h2_prereg_gate(tmp_path):
    from experiments import h2
    from labcore.core import check_prereg_file, write_prereg_file
    with pytest.raises(SystemExit):
        check_prereg_file(str(tmp_path), h2.PREREG)
    write_prereg_file(str(tmp_path), h2.PREREG)
    assert check_prereg_file(str(tmp_path), h2.PREREG)


def test_h3_scores_known_cases():
    from experiments import h3
    W = np.eye(5)[:, :4]                                  # 4 orthogonal true directions
    assert h3.score_dirs(W, np.eye(5)) == 1.0             # atoms == truth -> perfect
    assert h3.score_dirs(W, -np.eye(5), signed=True) == 0.0 or h3.score_dirs(W, -np.eye(5), signed=True) <= 0
    assert h3.score_dirs(W, -np.eye(5), signed=False) == 1.0
    x = np.random.default_rng(0).random((500, 3))
    assert h3.score_acts(x, x) > 0.99                     # latents == true values -> perfect
    assert h3.verdict_a(0.95, 0.7) == "SUPPORTED" and h3.verdict_a(0.7, 0.7) == "FALSIFIED"
    assert h3.verdict_b(0.6, 0.95) == "SUPPORTED" and h3.verdict_b(0.93, 0.95) == "FALSIFIED"


def test_h3_sae_smoke_and_learns_easy_case():
    import torch
    from experiments import h3
    toy.set_seed(0)
    W = np.eye(5)                                          # no superposition: SAE should find the 5 axes
    x = toy.make_batch(20000, 5, 0.1)
    h = x @ torch.tensor(W, dtype=torch.float32).T
    dec, z, mse, l0 = h3.sae_train(h, 10, 1e-2, seed=0, steps=5000)
    assert dec.shape == (5, 10) and np.isfinite(mse)
    assert h3.score_dirs(W, dec, signed=True) > 0.95
