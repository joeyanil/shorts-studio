# ===== GPU worker cell (paste into ONE Colab cell and run; runtime = T4 GPU) =====
# Colab Secrets (key icon): GITHUB_TOKEN = fine-grained token with Contents read+write on the repo chosen below, Notebook access ON.
# It downloads the newest worker from `main` and the mailbox branch `gpu-mailbox` of the SAME repo, then keeps running.
# Re-run the cell any time: you always get the latest worker. Nothing to copy by hand.
REPO = "Colab-GPU"          # "Colab-GPU" (experiments) or "shorts-studio" (videos). Token must have access to it.

import os, base64, subprocess, runpy
try:
    from google.colab import userdata
    tok = userdata.get("GITHUB_TOKEN")
except ImportError:
    tok = os.environ["GITHUB_TOKEN"]
FOLDERS = {"Colab-GPU": (["tools", "lab"], ""),
           "shorts-studio": (["skills/shorts-studio/engines/colab-bridge"], "skills/shorts-studio/engines/colab-bridge/")}
sparse, wdir = FOLDERS[REPO]
URL = os.environ.get("STUDIO_URL", f"https://github.com/joeyanil/{REPO}.git")
BRANCH = "gpu-mailbox"
ROOT = os.environ.get("STUDIO_ROOT", "/content")
code, box = f"{ROOT}/gpu-code-{REPO}", f"{ROOT}/gpu-mailbox-{REPO}"
hdr = "AUTHORIZATION: basic " + base64.b64encode(f"x-access-token:{tok}".encode()).decode()

def git(*a, cwd=None):
    r = subprocess.run(["git", "-c", f"http.extraheader={hdr}", *a], cwd=cwd, capture_output=True, text=True)
    if r.returncode:
        raise SystemExit("git " + a[0] + " failed: " + (r.stderr or "").replace(tok, "***").strip()[:400])

if not os.path.isdir(code + "/.git"):                      # worker + helpers from main (small, no old results)
    git("clone", "--depth", "1", "--filter=blob:none", "--sparse", URL, code)
    git("sparse-checkout", "set", *sparse, cwd=code)
else:
    git("fetch", "--depth", "1", "origin", "main", cwd=code)
    git("reset", "--hard", "origin/main", cwd=code)
if not os.path.isdir(box + "/.git"):                       # mailbox: branch with jobs/results/status
    try:
        git("clone", "--depth", "1", "--single-branch", "--branch", BRANCH, URL, box)
    except SystemExit as e:
        raise SystemExit("Mailbox branch not found. Ask Claude to connect first (it creates the branch). " + str(e))
else:
    git("pull", "--rebase", "--autostash", "origin", BRANCH, cwd=box)
os.environ.update(GITHUB_TOKEN=tok, MAILBOX_DIR=box, MAILBOX_BRANCH=BRANCH, CODE_DIR=code + "/" + wdir.rstrip("/"))
runpy.run_path(f"{code}/{wdir}worker.py", run_name="__main__")
