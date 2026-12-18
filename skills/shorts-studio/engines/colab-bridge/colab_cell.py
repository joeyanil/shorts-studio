# ===== shorts-studio GPU worker: paste this whole cell into Colab and run it (runtime: T4 GPU) =====
# Colab Secrets (key icon): GITHUB_TOKEN = fine-grained token, Contents read+write on joeyanil/shorts-studio, Notebook access ON.
# It fetches the newest worker from `main` and the mailbox branch `gpu-mailbox` of the SAME repo, then keeps running.
# You never copy files around: re-run this cell and you always get the latest worker.
import os, base64, subprocess, runpy, sys
try:
    from google.colab import userdata
    tok = userdata.get("GITHUB_TOKEN")
except ImportError:
    tok = os.environ["GITHUB_TOKEN"]
URL = os.environ.get("STUDIO_URL", "https://github.com/joeyanil/shorts-studio.git")
BRANCH = "gpu-mailbox"
ROOT = os.environ.get("STUDIO_ROOT", "/content")
code, box = f"{ROOT}/studio-code", f"{ROOT}/gpu-mailbox"
hdr = "AUTHORIZATION: basic " + base64.b64encode(f"x-access-token:{tok}".encode()).decode()

def git(*a, cwd=None):
    r = subprocess.run(["git", "-c", f"http.extraheader={hdr}", *a], cwd=cwd, capture_output=True, text=True)
    if r.returncode:
        raise SystemExit("git " + a[0] + " failed: " + (r.stderr or "").replace(tok, "***").strip()[:400])

W = "skills/shorts-studio/engines/colab-bridge"
if not os.path.isdir(code + "/.git"):                      # worker code: only the small bridge folder of main
    git("clone", "--depth", "1", "--filter=blob:none", "--sparse", URL, code)
    git("sparse-checkout", "set", W, cwd=code)
else:
    git("fetch", "--depth", "1", "origin", "main", cwd=code)
    git("reset", "--hard", "origin/main", cwd=code)
if not os.path.isdir(box + "/.git"):                       # mailbox: orphan branch with jobs/results/status
    try:
        git("clone", "--depth", "1", "--single-branch", "--branch", BRANCH, URL, box)
    except SystemExit as e:
        raise SystemExit("Mailbox branch not found. Ask Claude to connect first (it creates the branch). " + str(e))
else:
    git("pull", "--rebase", "--autostash", "origin", BRANCH, cwd=box)
os.environ.update(GITHUB_TOKEN=tok, MAILBOX_DIR=box, MAILBOX_BRANCH=BRANCH)
runpy.run_path(f"{code}/{W}/worker.py", run_name="__main__")
