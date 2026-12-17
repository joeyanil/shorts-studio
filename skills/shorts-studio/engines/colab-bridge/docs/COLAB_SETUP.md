> UPDATED 2026-12-17: the mailbox is now the `gpu-mailbox` branch of shorts-studio (one repo). If your old notebook cell still points at Colab-GPU, replace it with the cell below and make sure the `GITHUB_TOKEN` secret can write to shorts-studio.

# Colab setup (for the user)

Ready-made notebook for shorts-studio only: `notebooks/shorts_studio_worker.ipynb`. Open it in Colab: https://colab.research.google.com/github/joeyanil/shorts-studio/blob/main/skills/shorts-studio/engines/colab-bridge/notebooks/shorts_studio_worker.ipynb (private repo: use File > Upload notebook, or Open notebook > GitHub tab with the repo connected).

## One-time setup
1. Open https://colab.research.google.com and open your notebook **Claude integration**. (A copy lives here: `engines/colab-bridge/notebooks/claude_integration.ipynb`.)
2. **Runtime -> Change runtime type -> T4 GPU -> Save.**
3. Left sidebar, key icon (**Secrets**) -> add a new secret named `GITHUB_TOKEN`, value = your fine-grained GitHub token (Contents: Read and write on the shorts-studio repo; this is the ONLY repo now). Turn **Notebook access** on.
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

tok = userdata.get("GITHUB_TOKEN")   # fine-grained token: Contents read+write on joeyanil/shorts-studio
hdr = "AUTHORIZATION: basic " + base64.b64encode(f"x-access-token:{tok}".encode()).decode()
repo = "/content/gpu-mailbox"
url = "https://github.com/joeyanil/shorts-studio.git"
branch = "gpu-mailbox"
if os.path.exists(repo):
    subprocess.run(["git", "-C", repo, "-c", f"http.extraheader={hdr}", "pull", "--rebase", "--autostash", "origin", branch], check=False)
else:
    subprocess.run(["git", "-c", f"http.extraheader={hdr}", "clone", "--depth", "1", "--single-branch", "--branch", branch, url, repo], check=True)
subprocess.run(["git", "-C", repo, "config", "user.name", "colab-worker"]); subprocess.run(["git", "-C", repo, "config", "user.email", "colab@example.com"])
os.environ["GITHUB_TOKEN"] = tok
os.environ["MAILBOX_BRANCH"] = branch
%run /content/gpu-mailbox/worker.py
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
`https://colab.research.google.com/github/joeyanil/shorts-studio/blob/main/skills/shorts-studio/engines/colab-bridge/notebooks/claude_integration.ipynb`
(Standard Colab feature; for a private repo Colab must be allowed to read your private GitHub repos. Not yet tested here.)
