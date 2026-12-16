"""Toy model of superposition (after Anthropic, 'Toy Models of Superposition', 2022).

n_features hidden "ideas", each active with probability p (value uniform 0..1).
The network must squeeze them through n_hidden < n_features dimensions and rebuild them:
    h = W x          (compress)
    x' = ReLU(W^T h + b)   (rebuild)
Column i of W is the direction the network uses for feature i.
"""
import random

import numpy as np
import torch


def set_seed(s):
    random.seed(s)
    np.random.seed(s)
    torch.manual_seed(s)
    torch.cuda.manual_seed_all(s)


class ToyModel(torch.nn.Module):
    def __init__(self, n_features=20, n_hidden=5):
        super().__init__()
        W = torch.empty(n_hidden, n_features)
        torch.nn.init.xavier_normal_(W)
        self.W = torch.nn.Parameter(W)
        self.b = torch.nn.Parameter(torch.zeros(n_features))

    def forward(self, x):
        h = x @ self.W.T                      # (batch, n_hidden)
        return torch.relu(h @ self.W + self.b)  # (batch, n_features)


def make_batch(batch, n_features, p, device="cpu"):
    active = (torch.rand(batch, n_features, device=device) < p).float()
    values = torch.rand(batch, n_features, device=device)
    return active * values


def recon_loss(out, x):
    """Mean over samples of the summed squared error over features."""
    return ((out - x) ** 2).sum(dim=1).mean()


def train(n_features=20, n_hidden=5, p=0.5, seed=0, steps=4000, batch=1024,
          lr=1e-2, device="cpu", eval_samples=100_000):
    set_seed(seed)
    model = ToyModel(n_features, n_hidden).to(device)
    opt = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=0.0)
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, T_max=steps)
    curve = []
    for step in range(steps):
        x = make_batch(batch, n_features, p, device)
        loss = recon_loss(model(x), x)
        opt.zero_grad(set_to_none=True)
        loss.backward()
        opt.step()
        sched.step()
        if step % 100 == 0 or step == steps - 1:
            curve.append((step, loss.item()))
    # Fresh evaluation data (different seed from training) for an honest final loss
    set_seed(seed + 10_000)
    with torch.no_grad():
        x = make_batch(eval_samples, n_features, p, device)
        eval_loss = float(recon_loss(model(x), x))
    return {
        "n_features": n_features, "n_hidden": n_hidden, "p": p, "seed": seed,
        "steps": steps, "batch": batch, "lr": lr,
        "W": model.W.detach().cpu().numpy().tolist(),
        "b": model.b.detach().cpu().numpy().tolist(),
        "eval_loss": eval_loss,
        "curve": curve,
    }
