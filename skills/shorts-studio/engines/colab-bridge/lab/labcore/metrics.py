"""How well does the network represent each feature?"""
import numpy as np


def feature_norms(W):
    """Length of each feature's direction. ~1 = fully represented, ~0 = ignored."""
    return np.linalg.norm(np.asarray(W), axis=0)


def n_represented(W, thr=0.5):
    return int((feature_norms(W) > thr).sum())


def feature_dimensionality(W):
    """Anthropic's D_i = ||W_i||^2 / sum_j (unit(W_i) . W_j)^2.
    1 = the feature has a dimension all to itself, 0 = ignored,
    in between = it shares space with other features (superposition).
    The sum over features can never exceed n_hidden."""
    W = np.asarray(W, dtype=float)
    norms = np.linalg.norm(W, axis=0)
    Wn = W / np.maximum(norms, 1e-12)
    G = Wn.T @ W                       # G[i, j] = unit(W_i) . W_j
    denom = (G ** 2).sum(axis=1)
    D = norms ** 2 / np.maximum(denom, 1e-12)
    D[norms < 1e-6] = 0.0
    return D


def reference_loss(n_features, n_hidden, p):
    """Loss of a model WITHOUT superposition: it perfectly keeps n_hidden features
    and predicts only the average value for all the others.
    Variance of one feature = p/3 - p^2/4  (x is 0 w.p. 1-p, else uniform 0..1).
    If the trained model beats this, superposition is genuinely helping."""
    return (n_features - n_hidden) * (p / 3.0 - p ** 2 / 4.0)
