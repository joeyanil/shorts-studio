# Verified facts (do not re-test these)

All tests on 2026-12-16 using the real bridge. The connection was confirmed twice
(first the GPU-check job, then a four-job batch).

## Confirmed working
| Test | Result |
|---|---|
| Clone, commit, push to this repo from the Claude sandbox with a fine-grained token | Works. Token is never stored on disk. |
| Colab worker starts from the notebook cell and reports GPU | Tesla T4, 15360 MiB, driver 580.82.07 |
| Job pickup and return | Push -> result visible to Claude in 5.6 s (tiny job) to 13.8 s; pickup delay 3-11 s |
| GPU compute | torch 2.14.1+cu130, CUDA works; 4096x4096 matmul 39 ms (T4); same-size CPU run is far slower |
| Image output returned through git | 1024x1024 PNG (453 KB) made on the GPU in 0.6 s, received intact |
| Error handling | A job that raises returns `state=error`, exit 1, full traceback; worker continues with the next job |
| Big files | A 30 MB file stayed on Colab (`/content/outputs_big/<job>/`) and was listed in `status.json`; small file came back |
| ffmpeg | Installed on Colab: 6.1.1 |
| Machine | 2 CPUs, 13.3 GB RAM, ~120 GB free disk, Python 3.13.18 |
| `tools/bridge.py` | `status` and `run` verified against the live worker (job 006: submitted, picked up, result printed, exit 0). `wait`, `show`, `stop` share the same code but were not run separately. |
| Sandbox network | Tunnel hosts (ngrok, trycloudflare) are blocked from the Claude sandbox (HTTP 403 from the proxy); GitHub and PyPI work. Free plan cannot add hosts. Do not look for workarounds. |

## Not yet tested (test only when needed, then record here)
- `pip install` inside a job, and model downloads (e.g. Hugging Face) on Colab
- Image-model generation, any video generation or timing on the T4
- Jobs that hit `JOB_TIMEOUT` (the `timeout` state)
- Mounting Google Drive for big outputs (must be done in a cell above the worker cell)
- Re-running the worker cell in the same session (the `git pull` branch of the cell)
- Worker recovery after a Colab disconnect (expected: user re-runs the cell; pending jobs then run)
- Opening the notebook through the `colab.research.google.com/github/...` link
