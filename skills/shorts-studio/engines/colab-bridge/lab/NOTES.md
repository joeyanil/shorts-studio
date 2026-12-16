# Lab notes

## H1 (job 008_h1_sparsity, prereg 143bfacf) - verdict by the registered rule: SUPPORTED
20 features -> 5 dims, 5 seeds x 4 sparsity levels, 4000 steps, ran on Colab in 131 s.

| p | features stored (norm>0.5) | loss / no-superposition reference |
|---|---|---|
| 0.9 | 6.0 ± 0.0 | 1.00 |
| 0.5 | 10.0 ± 0.0 | 0.91 |
| 0.2 | 14.6 ± 0.5 | 0.74 |
| 0.05 | 20.0 ± 0.0 | 0.39 |

Caveats (be honest):
- At p=0.9 the count is 6, not 5. It passed only because the registered bound allowed <= 6.
  Seed 0 shows 5 strong features (~0.85), a 6th at ~0.73 and a faint tail (0.2-0.37). At threshold 0.3 the
  dense case counts ~9.6, so the verdict is INCONCLUSIVE there: the result is threshold-sensitive.
- At p=0.5 the loss barely beats the reference (0.91), but exactly 10 features are stored = 2 x n_hidden.
- Sum of per-feature dimensionality is 5.00 at every p: all 5 dimensions are always fully used; sparsity only changes
  how many features share them. Reproduces known results (Anthropic 2022); nothing new yet.

## Open question raised by the data (not yet registered)
Is the clean "10 features at p=0.5" the network storing 5 antipodal pairs (feature i and j pointing in opposite directions)?
Must be pre-registered before checking the saved weights.
