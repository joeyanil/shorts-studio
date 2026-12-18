#!/usr/bin/env python3
"""shorts-studio GPU worker v2 (runs inside Google Colab; standard library only).

The mailbox is the `gpu-mailbox` branch of the SAME repo (a git clone in MAILBOX_DIR).
This file lives on `main`, and the Colab cell clones main fresh every session,
so the worker is always the latest version and never has to be copied anywhere.

Loop: look at the remote branch cheaply (git ls-remote), pull only when it changed, run new jobs in
number order, and push live progress while a job runs so Claude can watch in near real time.

Job protocol (jobs/NNN_name.py, optional jobs/NNN_name.meta.json {"project","timeout","note"}):
  results/<job>/status.json    state: running | ok | error | timeout | cancelled | worker_error
  results/<job>/progress.json  {"pct", "msg", "elapsed", "updated"}   (live, while running)
  results/<job>/live.txt       last ~120 log lines                    (live, while running)
  results/<job>/output.txt     full log tail (200 KB), written at the end
  results/<job>/files/         everything the job wrote to $JOB_OUT (files > 25 MB stay on Colab)
A job also gets $JOB_NAME and $CODE_DIR (the folder with the repo code from main, e.g. to import project code).
A job reports progress by printing a line like  `PROGRESS 42% drawing frame 380/900`  (or gpu_progress.progress()).
Cancel a running job: create control/cancel/<job>.  Stop the worker: create control/STOP.
Needs env GITHUB_TOKEN (Colab secret). Never passed to jobs.
"""
import base64, datetime, json, os, re, shutil, signal, subprocess, sys, time, traceback

VERSION = "2.0"
HERE = os.path.dirname(os.path.abspath(__file__))
REPO_DIR = os.path.abspath(os.environ.get("MAILBOX_DIR", "/content/gpu-mailbox"))
BRANCH = os.environ.get("MAILBOX_BRANCH", "gpu-mailbox")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
POLL_BUSY = float(os.environ.get("POLL_BUSY", "2"))      # seconds between checks right after activity
POLL_IDLE = float(os.environ.get("POLL_IDLE", "5"))      # seconds between checks when quiet
HEARTBEAT_SECONDS = int(os.environ.get("HEARTBEAT_SECONDS", "120"))
PROGRESS_PUSH = float(os.environ.get("PROGRESS_PUSH", "8"))  # min seconds between live pushes
JOB_TIMEOUT = int(os.environ.get("JOB_TIMEOUT", "1800"))     # default per job; a job may ask for up to MAX_TIMEOUT
MAX_TIMEOUT = int(os.environ.get("MAX_TIMEOUT", "10800"))
BIG_FILE_BYTES = 25 * 1024 * 1024
MAX_LOG_BYTES = 200 * 1024
LIVE_LINES = 120
BIG_DIR = os.environ.get("BIG_DIR", "/content/outputs_big")
LOG_DIR = os.environ.get("LOG_DIR", "/content/joblogs")

if not TOKEN and not os.environ.get("ALLOW_NO_TOKEN"):
    sys.exit("GITHUB_TOKEN is not set. Add it in Colab Secrets (key icon) and enable notebook access.")
AUTH = "AUTHORIZATION: basic " + base64.b64encode(f"x-access-token:{TOKEN or 'none'}".encode()).decode()
PROG_RE = re.compile(r"^PROGRESS\s+([0-9]+(?:\.[0-9]+)?)\s*%?\s*(.*)$")


def now():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def redact(t):
    t = t or ""
    return t.replace(TOKEN, "***") if TOKEN else t


def git(*args, check=True):
    cmd = ["git", "-C", REPO_DIR, "-c", f"http.extraheader={AUTH}", *args]
    p = subprocess.run(cmd, capture_output=True, text=True, env=dict(os.environ, GIT_TERMINAL_PROMPT="0"))
    if check and p.returncode != 0:
        raise RuntimeError(f"git {args[0]} failed: {redact(p.stderr).strip()}")
    return p


def remote_head():
    p = git("ls-remote", "origin", f"refs/heads/{BRANCH}", check=False)
    return p.stdout.split()[0] if p.returncode == 0 and p.stdout.strip() else None


def local_head():
    p = git("rev-parse", "HEAD", check=False)
    return p.stdout.strip() if p.returncode == 0 else None


def pull():
    """Bring in new commits. If history was rewritten (Claude ran gc) the mailbox is disposable: just reset to the remote."""
    p = git("pull", "--rebase", "--autostash", "origin", BRANCH, check=False)
    if p.returncode != 0:
        git("rebase", "--abort", check=False)
        git("fetch", "origin", BRANCH, check=False)
        git("reset", "--hard", f"origin/{BRANCH}", check=False)
        print(f"[{now()}] mailbox resynced (history was reset)")


def commit_and_push(message):
    git("add", "-A")
    if not git("status", "--porcelain").stdout.strip():
        return True
    git("commit", "-q", "-m", message)
    p = None
    for _ in range(5):
        p = git("push", "origin", f"HEAD:{BRANCH}", check=False)
        if p.returncode == 0:
            return True
        pull()
        time.sleep(1.5)
    print(f"[{now()}] push failed after retries: {redact(p.stderr).strip()[:300]}")
    return False


def smi(fields):
    try:
        out = subprocess.run(["nvidia-smi", f"--query-gpu={fields}", "--format=csv,noheader,nounits"],
                             capture_output=True, text=True, timeout=15).stdout.strip()
        return [x.strip() for x in out.split(",")] if out else None
    except Exception:  # noqa: BLE001
        return None


def gpu_info():
    v = smi("name,memory.total,driver_version")
    return ", ".join(v) if v else "no GPU detected"


def worker_state(state, current=None, queue=0, done=0):
    g = smi("utilization.gpu,memory.used,memory.total,temperature.gpu") or ["?", "?", "?", "?"]
    try:
        du = shutil.disk_usage("/content" if os.path.isdir("/content") else "/")
        free_gb = round(du.free / 1e9, 1)
    except Exception:  # noqa: BLE001
        free_gb = None
    os.makedirs(os.path.join(REPO_DIR, "status"), exist_ok=True)
    with open(os.path.join(REPO_DIR, "status", "worker.json"), "w") as f:
        json.dump({"state": state, "time": now(), "gpu": gpu_info(), "worker_version": VERSION,
                   "gpu_util_pct": g[0], "vram_used_mb": g[1], "vram_total_mb": g[2], "temp_c": g[3],
                   "disk_free_gb": free_gb, "current_job": current, "queue": queue, "jobs_done": done}, f, indent=2)


def pending_jobs():
    jd = os.path.join(REPO_DIR, "jobs")
    if not os.path.isdir(jd):
        return []
    return [f[:-3] for f in sorted(os.listdir(jd)) if f.endswith(".py")
            and not os.path.exists(os.path.join(REPO_DIR, "results", f[:-3], "status.json"))]


def job_meta(name):
    try:
        return json.load(open(os.path.join(REPO_DIR, "jobs", name + ".meta.json")))
    except Exception:  # noqa: BLE001
        return {}


def write_json(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w") as f:
        json.dump(obj, f, indent=2)
    os.replace(tmp, path)


def kill_tree(proc):
    try:
        os.killpg(os.getpgid(proc.pid), signal.SIGTERM)
        for _ in range(20):
            if proc.poll() is not None:
                return
            time.sleep(0.25)
        os.killpg(os.getpgid(proc.pid), signal.SIGKILL)
    except Exception:  # noqa: BLE001
        try:
            proc.kill()
        except Exception:  # noqa: BLE001
            pass


def run_job(name, done_count):
    meta = job_meta(name)
    try:
        timeout = min(int(meta.get("timeout") or JOB_TIMEOUT), MAX_TIMEOUT)
    except (TypeError, ValueError):
        timeout = JOB_TIMEOUT
    script = os.path.join(REPO_DIR, "jobs", name + ".py")
    out_dir = os.path.join(REPO_DIR, "results", name)
    files_dir = os.path.join(out_dir, "files")
    os.makedirs(files_dir, exist_ok=True)
    os.makedirs(LOG_DIR, exist_ok=True)
    log_path = os.path.join(LOG_DIR, name + ".log")
    started, t0 = now(), time.time()
    base = {"job": name, "project": meta.get("project"), "started": started, "timeout_s": timeout}
    write_json(os.path.join(out_dir, "status.json"), dict(base, state="running", exit_code=None, seconds=0))
    write_json(os.path.join(out_dir, "progress.json"), {"pct": 0, "msg": "started", "elapsed": 0, "updated": now()})
    worker_state("online", current=name, queue=len(pending_jobs()), done=done_count)
    commit_and_push(f"running: {name}")

    CODE_DIR = os.environ.get("CODE_DIR", HERE)
    env = dict(os.environ, JOB_OUT=files_dir, JOB_NAME=name, CODE_DIR=CODE_DIR, PYTHONUNBUFFERED="1",
               PYTHONPATH=HERE + os.pathsep + os.environ.get("PYTHONPATH", ""))
    env.pop("GITHUB_TOKEN", None)
    logf = open(log_path, "wb")
    proc = subprocess.Popen([sys.executable, script], cwd=REPO_DIR, env=env, stdout=logf, stderr=subprocess.STDOUT,
                            start_new_session=True)
    state, code, note = None, None, ""
    pos, pct, msg, last_push, last_sig = 0, 0.0, "running", 0.0, None
    cancel_file = os.path.join(REPO_DIR, "control", "cancel", name)
    while True:
        rc = proc.poll()
        try:
            with open(log_path, "rb") as lf:
                lf.seek(pos)
                chunk = lf.read()
                pos += len(chunk)
            for line in chunk.decode("utf-8", errors="replace").splitlines():
                m = PROG_RE.match(line.strip())
                if m:
                    pct, msg = min(100.0, float(m.group(1))), m.group(2)[:200]
        except OSError:
            pass
        el = time.time() - t0
        if rc is not None:
            code = rc
            break
        if el > timeout:
            kill_tree(proc)
            state, code, note = "timeout", -1, f"[worker] killed after {timeout}s"
            break
        if os.path.exists(cancel_file):
            kill_tree(proc)
            state, code, note = "cancelled", -3, "[worker] cancelled by request"
            break
        if time.time() - last_push >= PROGRESS_PUSH:
            try:
                txt = open(log_path, "rb").read().decode("utf-8", errors="replace").splitlines()[-LIVE_LINES:]
            except OSError:
                txt = []
            sig = (len(txt), pct, msg, txt[-1] if txt else "")
            if sig != last_sig:
                open(os.path.join(out_dir, "live.txt"), "w").write("\n".join(txt)[-20000:])
                write_json(os.path.join(out_dir, "progress.json"), {"pct": pct, "msg": msg, "elapsed": round(el), "updated": now()})
                write_json(os.path.join(out_dir, "status.json"), dict(base, state="running", exit_code=None, seconds=round(el, 1)))
                worker_state("online", current=name, queue=len(pending_jobs()), done=done_count)
                commit_and_push(f"live: {name} {pct:.0f}%")
                last_sig = sig
            last_push = time.time()
            pull()  # also brings in cancel requests and newly queued jobs
        time.sleep(0.5)
    logf.close()
    if state is None:
        state = "ok" if code == 0 else "error"
    try:
        log = open(log_path, "rb").read().decode("utf-8", errors="replace")
    except OSError:
        log = ""
    log = log + (("\n" + note) if note else "")

    left_on_colab = []
    for root, _d, fs in os.walk(files_dir):
        for fn in fs:
            p = os.path.join(root, fn)
            if os.path.getsize(p) > BIG_FILE_BYTES:
                dd = os.path.join(BIG_DIR, name)
                os.makedirs(dd, exist_ok=True)
                dest = os.path.join(dd, fn)
                shutil.move(p, dest)
                left_on_colab.append(dest)
    with open(os.path.join(out_dir, "output.txt"), "w") as f:
        f.write(log[-MAX_LOG_BYTES:])
    try:
        os.remove(os.path.join(out_dir, "live.txt"))
    except OSError:
        pass
    write_json(os.path.join(out_dir, "progress.json"), {"pct": 100 if state == "ok" else pct, "msg": state,
                                                         "elapsed": round(time.time() - t0), "updated": now()})
    write_json(os.path.join(out_dir, "status.json"), dict(base, state=state, exit_code=code, finished=now(),
               seconds=round(time.time() - t0, 1), gpu=gpu_info(), large_files_left_on_colab=left_on_colab))
    print(f"[{now()}] {name}: {state} in {round(time.time() - t0, 1)}s")
    return state


def main():
    if not os.path.isdir(os.path.join(REPO_DIR, ".git")):
        sys.exit(f"MAILBOX_DIR {REPO_DIR} is not a git clone of the mailbox branch. If you see this from an OLD notebook cell, replace the cell with the new one (colab_cell.py, see docs/COLAB_SETUP.md).")
    git("config", "user.name", "colab-worker")
    git("config", "user.email", "colab-worker@users.noreply.github.com")
    pull()
    stop_file = os.path.join(REPO_DIR, "control", "STOP")
    if os.path.exists(stop_file):
        os.remove(stop_file)
    worker_state("online")
    commit_and_push("worker online")
    print(f"[{now()}] worker v{VERSION} online. GPU: {gpu_info()}")
    print(f"Mailbox: branch {BRANCH}. Checks every {POLL_BUSY:g}-{POLL_IDLE:g}s. Stop the cell, or create control/STOP, to end it.")
    done, last_hb, busy_until = 0, time.time(), 0.0
    while True:
        try:
            rh = remote_head()
            if rh and rh != local_head():
                pull()
            if os.path.exists(stop_file):
                worker_state("stopped")
                commit_and_push("worker stopped")
                print(f"[{now()}] stop requested, exiting")
                return
            for name in pending_jobs():
                print(f"[{now()}] running {name}")
                run_job(name, done)
                done += 1
                commit_and_push(f"results: {name}")
                busy_until = time.time() + 30
            if time.time() - last_hb > HEARTBEAT_SECONDS:
                worker_state("online", queue=len(pending_jobs()), done=done)
                commit_and_push("heartbeat")
                last_hb = time.time()
        except Exception as e:  # noqa: BLE001
            print(f"[{now()}] loop error: {redact(str(e))}")
            traceback.print_exc()
        time.sleep(POLL_BUSY if time.time() < busy_until else POLL_IDLE)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        try:
            worker_state("stopped")
            commit_and_push("worker stopped")
        except Exception:  # noqa: BLE001
            pass
        print("worker stopped")
