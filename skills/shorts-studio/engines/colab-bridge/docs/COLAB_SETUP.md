# Colab setup (for Joey): shorts-studio is its own GPU mailbox

## One-time
1. Colab: **Runtime > Change runtime type > T4 GPU**.
2. Left sidebar, key icon (**Secrets**): `GITHUB_TOKEN` = a fine-grained token with **Contents: Read and write on `joeyanil/shorts-studio`**, **Notebook access ON**. (The old token for the Colab-GPU repo will not work here unless it was also granted shorts-studio.)
3. New notebook (or replace the cell in your old one) with ONE cell = the content of `colab_cell.py` (also inside `notebooks/shorts_studio_worker.ipynb`, which you can upload with File > Upload notebook).
4. Claude creates the mailbox branch the first time it connects, so ask Claude to connect once before you run the cell (otherwise the cell says "Mailbox branch not found").

## Every session
Run the cell, wait for `worker v2.0 online. GPU: Tesla T4 ...`, keep the tab open, tell Claude "the notebook is running". Nothing else.

## What the cell does
Clones only `engines/colab-bridge/` from `main` (always the newest worker) and the `gpu-mailbox` branch, sets `MAILBOX_DIR`, and runs `worker.py`. See `../README.md` for the live-progress protocol.

---
(Old setup, for reference only: the separate Colab-GPU repo.)

# Colab setup (for the user)

## One-time setup
1. Open https://colab.research.google.com and open your notebook **Claude integration**. (A copy lives in this repo: `notebooks/claude_integration.ipynb`.)
2. **Runtime -> Change runtime type -> T4 GPU -> Save.**
3. Left sidebar, key icon (**Secrets**) -> add a new secret named `GITHUB_TOKEN`, value = your fine-grained GitHub token (this repo only, Contents: Read and write). Turn **Notebook access** on.
4. Make sure the notebook's worker cell contains the code below (the repo's notebook already has it).

## Every new session
1. Open the notebook, confirm the runtime is **T4 GPU**.
2. Run the worker cell (it keeps running; that is normal).
3. Wait for: `worker online. GPU: Tesla T4 ...`
4. Keep the tab open. Tell Claude "the cell is running".

## The worker cell
```python
import os, base64, subprocess
from google.colab import userdata

tok = userdata.get("GITHUB_TOKEN")
hdr = "AUTHORIZATION: basic " + base64.b64encode(f"x-access-token:{tok}".encode()).decode()
repo = "/content/Colab-GPU"
url = "https://github.com/joeyanil/Colab-GPU.git"
if os.path.exists(repo):
    subprocess.run(["git", "-C", repo, "-c", f"http.extraheader={hdr}", "pull", "--rebase", "--autostash", "origin", "main"], check=False)
else:
    subprocess.run(["git", "-c", f"http.extraheader={hdr}", "clone", url, repo], check=True)
os.environ["GITHUB_TOKEN"] = tok
%run /content/Colab-GPU/worker.py
```
Because the cell keeps running, Colab will not run other cells below it at the same time. Put anything you need (like mounting Drive) in cells **above** it.

## Stopping
Stop the cell (square button), or ask Claude to run `python3 tools/bridge.py stop`.

## Troubleshooting
| You see | Fix |
|---|---|
| `GITHUB_TOKEN is not set` | The secret name must be exactly `GITHUB_TOKEN` and Notebook access must be on. |
| `Authentication failed` / 403 on git | Token expired, wrong repo, or missing Contents read+write. Make a new one and update the secret. |
| `No GPU detected` / not Tesla T4 | Runtime type is not set to T4 GPU, or Colab has no free GPU right now. Try later. |
| Runtime disconnected | Reconnect, then run the worker cell again. Pending jobs run automatically. |
| Claude says worker not confirmed | The cell is not running, or it ended (idle limit, or 12 hours max on free). Re-run it. |

## Optional: open the notebook straight from GitHub
`https://colab.research.google.com/github/joeyanil/Colab-GPU/blob/main/notebooks/claude_integration.ipynb`
(Standard Colab feature; for a private repo Colab must be allowed to read your private GitHub repos. Not yet tested here.)
