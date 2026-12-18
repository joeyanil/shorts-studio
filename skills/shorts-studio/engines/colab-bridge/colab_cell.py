# ===================== GPU WORKER CELL: paste into ONE Colab cell and run (runtime = T4 GPU) =====================
# One notebook serves BOTH of your repos at once. They stay independent: own branch, own jobs, own results, own token.
SERVE = ["shorts-studio", "Colab-GPU"]   # repos to serve. Delete one name to serve only the other.
LOCAL_UTC_OFFSET = 3                     # only changes the clock shown here (Addis Ababa = 3)
# Colab Secrets (key icon, Notebook access ON): GITHUB_TOKEN (works for all), or one per repo to keep them separate:
#   GITHUB_TOKEN_SHORTS_STUDIO and GITHUB_TOKEN_COLAB_GPU. Each token needs Contents read+write on its repo.
# Every run downloads the newest worker from each repo's `main`, so nothing is ever copied by hand.
# ====================================================================================================================
import os, base64, json, subprocess, runpy, time

G, R, Y, D = "\033[32m", "\033[31m", "\033[33m", "\033[2m"
E = "\033[0m"
FOLDERS = {"Colab-GPU": (["tools", "lab"], ""),
           "shorts-studio": (["skills/shorts-studio/engines/colab-bridge"], "skills/shorts-studio/engines/colab-bridge/")}
ROOT = os.environ.get("STUDIO_ROOT", "/content")
BRANCH = "gpu-mailbox"
print(f"{D}Setting up the GPU worker for: {', '.join(SERVE)} ...{E}")

def get_token(repo):
    names = ["GITHUB_TOKEN_" + repo.upper().replace("-", "_"), "GITHUB_TOKEN"]
    for n in names:
        try:
            from google.colab import userdata
            return userdata.get(n), n
        except ImportError:
            if os.environ.get(n):
                return os.environ[n], n
        except Exception:
            pass
    return None, names[-1]

boxes, codes = [], []
for repo in SERVE:
    try:
        if repo not in FOLDERS:
            raise SystemExit(f"unknown repo name (allowed: {', '.join(FOLDERS)})")
        tok, secret = get_token(repo)
        if not tok:
            raise SystemExit(f"no Colab secret found (add GITHUB_TOKEN or {secret}) and switch Notebook access ON")
        sparse, wdir = FOLDERS[repo]
        url = os.environ.get("STUDIO_URL_" + repo.upper().replace("-", "_"), f"https://github.com/joeyanil/{repo}.git")
        code, box = f"{ROOT}/gpu-code-{repo}", f"{ROOT}/gpu-mailbox-{repo}"
        hdr = "AUTHORIZATION: basic " + base64.b64encode(f"x-access-token:{tok}".encode()).decode()
        def git(*a, cwd=None):
            for attempt in range(3):                     # a network hiccup should not kill the setup
                r = subprocess.run(["git", "-c", f"http.extraheader={hdr}", *a], cwd=cwd, capture_output=True, text=True)
                if not r.returncode:
                    return
                time.sleep(2)
            raise SystemExit("git " + a[0] + " failed: " + (r.stderr or "").replace(tok, "***").strip()[:300])
        if not os.path.isdir(code + "/.git"):
            git("clone", "--depth", "1", "--filter=blob:none", "--sparse", url, code)
            git("sparse-checkout", "set", *sparse, cwd=code)
        else:
            git("fetch", "--depth", "1", "origin", "main", cwd=code)
            git("reset", "--hard", "origin/main", cwd=code)
        if not os.path.isdir(box + "/.git"):
            try:
                git("clone", "--depth", "1", "--single-branch", "--branch", BRANCH, url, box)
            except SystemExit as e:
                raise SystemExit("mailbox branch not found: ask Claude to connect once (it creates it). " + str(e)[:150])
        else:
            git("pull", "--rebase", "--autostash", "origin", BRANCH, cwd=box)
        sha = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=code, capture_output=True, text=True).stdout.strip()
        wp = f"{code}/{wdir}worker.py"
        boxes.append({"name": repo, "dir": box, "branch": BRANCH, "token": tok, "code_dir": code + "/" + wdir.rstrip("/")})
        codes.append((repo, wp))
        print(f" {G}✔{E} {repo:<14} worker code {sha} · mailbox ready · token from {secret}")
    except SystemExit as e:
        print(f" {R}✘{E} {repo:<14} {R}skipped: {e}{E}")

if not boxes:
    raise SystemExit(f"{R}Nothing to serve. Fix the red lines above and run the cell again.{E}")
multi = [wp for (_r, wp) in codes if "MAILBOXES" in open(wp).read()]
if multi:
    worker = multi[0]
    os.environ["MAILBOXES"] = json.dumps(boxes)
else:
    worker = codes[0][1]
    print(f" {Y}⚠ this worker version serves one repo only: serving {boxes[0]['name']}{E}")
    b = boxes[0]
    os.environ.update(GITHUB_TOKEN=b["token"], MAILBOX_DIR=b["dir"], MAILBOX_BRANCH=BRANCH, CODE_DIR=b["code_dir"], MAILBOX_NAME=b["name"])
os.environ["LOCAL_UTC_OFFSET"] = str(LOCAL_UTC_OFFSET)
runpy.run_path(worker, run_name="__main__")
