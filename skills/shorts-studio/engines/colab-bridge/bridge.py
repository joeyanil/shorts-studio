#!/usr/bin/env python3
"""bridge.py : Claude's side of the GPU mailbox (the `gpu-mailbox` branch of shorts-studio itself).

  python3 bridge.py init                       clone the mailbox branch (creates it the first time)
  python3 bridge.py status [--need gpu|cpu]    is the worker alive? which runtime (GPU or CPU-only)? (exit 0 ok, 3 not alive, 4 alive but wrong runtime)
  python3 bridge.py submit FILE [--name N] [--project P] [--timeout S]
  python3 bridge.py run FILE ...               submit, then watch live until it finishes
  python3 bridge.py watch JOB [--timeout S]    live view: progress line + only the NEW log lines
  python3 bridge.py show JOB                   final status + log tail + files
  python3 bridge.py fetch JOB DEST             copy the job's returned files into DEST
  python3 bridge.py cancel JOB                 stop a running job
  python3 bridge.py stop                       ask the worker to exit
  python3 bridge.py gc --yes                   forget old results (mailbox is disposable; fetch what you need first)

Env: GITHUB_TOKEN (never written anywhere), MAILBOX_DIR (default /tmp/gpu-mailbox), MAILBOX_URL (override), MAILBOX_BRANCH.
"""
import argparse, base64, datetime, glob, json, os, re, shutil, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
CFG = json.load(open(os.path.join(HERE, "config.json")))
BRANCH = os.environ.get("MAILBOX_BRANCH", CFG["branch"])
ROOT = os.path.abspath(os.environ.get("MAILBOX_DIR") or os.environ.get("COLAB_BRIDGE_DIR") or "/tmp/gpu-mailbox")
URL = os.environ.get("MAILBOX_URL") or f"https://github.com/{CFG['mailbox_repo']}.git"
JOBS, RESULTS = os.path.join(ROOT, "jobs"), os.path.join(ROOT, "results")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
STALE_MIN = 6  # heartbeat is every 2 min
AUTH = "AUTHORIZATION: basic " + base64.b64encode(f"x-access-token:{TOKEN or 'none'}".encode()).decode()
TERMINAL = {"ok", "error", "timeout", "cancelled", "worker_error"}


def redact(t):
    return (t or "").replace(TOKEN, "***") if TOKEN else (t or "")


def git(*args, check=True, cwd=None):
    cmd = ["git", "-C", cwd or ROOT, "-c", f"http.extraheader={AUTH}", *args]
    p = subprocess.run(cmd, capture_output=True, text=True, env=dict(os.environ, GIT_TERMINAL_PROMPT="0"))
    if check and p.returncode != 0:
        sys.exit(f"git {args[0]} failed: {redact(p.stderr).strip()}")
    return p


def need_token():
    if not TOKEN and not os.environ.get("MAILBOX_URL"):
        sys.exit("NEED: GITHUB_TOKEN in the environment (env var only, never a file). Exit 2.")


def remote_head():
    p = git("ls-remote", "origin", f"refs/heads/{BRANCH}", check=False)
    return p.stdout.split()[0] if p.returncode == 0 and p.stdout.strip() else None


def pull():
    p = git("pull", "-q", "--rebase", "--autostash", "origin", BRANCH, check=False)
    if p.returncode != 0:  # history was reset by gc
        git("rebase", "--abort", check=False)
        git("fetch", "-q", "origin", BRANCH, check=False)
        git("reset", "-q", "--hard", f"origin/{BRANCH}", check=False)


def sync():
    """Pull only if the remote moved (cheap)."""
    rh = remote_head()
    lh = git("rev-parse", "HEAD", check=False).stdout.strip()
    if rh and rh != lh:
        pull()


def commit_push(message, paths=None):
    if not git("config", "user.name", check=False).stdout.strip():
        git("config", "user.name", "Claude")
        git("config", "user.email", "noreply@anthropic.com")
    git("add", "--", *paths) if paths else git("add", "-A")
    if git("diff", "--cached", "--quiet", check=False).returncode == 0:
        return False
    git("commit", "-q", "-m", message + "\n\nCo-Authored-By: Claude <noreply@anthropic.com>")
    p = None
    for _ in range(5):
        p = git("push", "-q", "origin", f"HEAD:{BRANCH}", check=False)
        if p.returncode == 0:
            return True
        pull()
        time.sleep(1.2)
    sys.exit("push failed: " + redact(p.stderr).strip())


def read_json(path):
    try:
        return json.load(open(path))
    except (OSError, ValueError):
        return None


def parse_time(s):
    return datetime.datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=datetime.timezone.utc)


def cmd_init(_a):
    need_token()
    if os.path.isdir(os.path.join(ROOT, ".git")):
        pull()
        return 0
    h = subprocess.run(["git", "-c", f"http.extraheader={AUTH}", "ls-remote", "--exit-code", "--heads", URL, BRANCH],
                       capture_output=True, text=True, env=dict(os.environ, GIT_TERMINAL_PROMPT="0"))
    if h.returncode == 0:
        r = subprocess.run(["git", "-c", f"http.extraheader={AUTH}", "clone", "-q", "--depth", "1", "--single-branch",
                            "--branch", BRANCH, URL, ROOT], capture_output=True, text=True, env=dict(os.environ, GIT_TERMINAL_PROMPT="0"))
        if r.returncode:
            sys.exit("clone failed: " + redact(r.stderr).strip())
    else:
        print(f"mailbox branch '{BRANCH}' does not exist yet: creating it (orphan branch, holds only jobs/results/status)")
        shutil.rmtree(ROOT, ignore_errors=True)
        os.makedirs(ROOT)
        subprocess.run(["git", "-C", ROOT, "init", "-q", "-b", BRANCH], check=True)
        subprocess.run(["git", "-C", ROOT, "remote", "add", "origin", URL], check=True)
        for d in ("jobs", "results", "status", "control"):
            os.makedirs(os.path.join(ROOT, d))
            open(os.path.join(ROOT, d, ".keep"), "w").close()
        open(os.path.join(ROOT, "README.md"), "w").write(
            "# gpu-mailbox\nPost box between Claude and the Colab T4 worker. DISPOSABLE: no code lives here.\n"
            "The worker (skills/shorts-studio/engines/colab-bridge/worker.py) is read from `main`.\n")
        git("config", "user.name", "Claude")
        git("config", "user.email", "noreply@anthropic.com")
        git("add", "-A")
        git("commit", "-q", "-m", "gpu-mailbox: create")
        p = git("push", "-q", "origin", f"HEAD:{BRANCH}", check=False)
        if p.returncode:
            sys.exit("could not create the mailbox branch: " + redact(p.stderr).strip())
    git("config", "user.name", "Claude")
    git("config", "user.email", "noreply@anthropic.com")
    return 0


def next_number():
    nums = []
    for d in (JOBS, RESULTS):
        if os.path.isdir(d):
            for n in os.listdir(d):
                m = re.match(r"(\d+)_", n)
                if m:
                    nums.append(int(m.group(1)))
    keep = os.path.join(ROOT, "status", "next_job_number")
    if os.path.exists(keep):
        try:
            nums.append(int(open(keep).read().strip()) - 1)
        except ValueError:
            pass
    return (max(nums) if nums else 0) + 1


def worker_age(w):
    if not w.get("time"):
        return None
    return (datetime.datetime.now(datetime.timezone.utc) - parse_time(w["time"])).total_seconds() / 60


def cmd_status(a):
    cmd_init(None)
    sync()
    w = read_json(os.path.join(ROOT, "status", "worker.json")) or {}
    age = worker_age(w)
    alive = w.get("state") == "online" and age is not None and age <= STALE_MIN
    gpu = w.get("gpu", "?")
    extra = ""
    if w.get("vram_used_mb") not in (None, "?"):
        extra = f" | util {w.get('gpu_util_pct')}% vram {w.get('vram_used_mb')}/{w.get('vram_total_mb')} MB, disk free {w.get('disk_free_gb')} GB"
    rt = w.get("runtime") or ("gpu" if gpu not in ("?", None, "no GPU detected") else "cpu")
    print(f"worker: {w.get('state', 'unknown')} v{w.get('worker_version', '?')} | last sign of life: "
          f"{'%.1f min ago' % age if age is not None else 'never'} | runtime: {rt.upper()} | GPU: {gpu}{extra}")
    if w.get("ram_total_gb"):
        print(f"  machine: {w.get('ram_total_gb')} GB RAM ({w.get('ram_free_gb')} free), {w.get('cpus')} CPUs")
    if w.get("waiting_for_gpu"):
        print(f"  WAITING FOR A GPU RUNTIME: {', '.join(w['waiting_for_gpu'])}")
    if w.get("current_job"):
        pr = read_json(os.path.join(RESULTS, w["current_job"], "progress.json")) or {}
        print(f"  running: {w['current_job']} {pr.get('pct', 0):g}% {pr.get('msg', '')} ({pr.get('elapsed', 0)}s)")
    recent = []
    for p in sorted(glob.glob(os.path.join(RESULTS, "*", "status.json")))[-4:]:
        s = read_json(p) or {}
        recent.append(f"  {s.get('job')}: {s.get('state')} ({s.get('seconds')}s)")
    print("\n".join(recent))
    need = getattr(a, "need", None) if a is not None else None
    if alive and need == "gpu" and rt != "gpu":
        print('VERDICT: ALIVE but CPU-ONLY - ask Joey: "Please restart the Colab notebook with the GPU runtime '
              '(Runtime > Change runtime type > T4 GPU), then run the cell again"')
        return 4
    if alive and need == "cpu" and rt == "gpu":
        print("VERDICT: ALIVE on a GPU runtime - fine, CPU/RAM-only jobs run there too (no need to switch)")
        return 0
    if alive:
        print(f"VERDICT: ALIVE ({rt.upper()} runtime) - go ahead and submit jobs")
        return 0
    want = {"gpu": "with the GPU runtime (T4)", "cpu": "with the CPU-only runtime (no GPU needed)"}.get(need or "", "")
    print(f'VERDICT: NOT CONFIRMED - ask Joey: "Please run the Colab notebook now {want}".'.replace(" .", ".") + " (see COLAB_SETUP.md in the repo docs)")
    return 3


def cmd_submit(a):
    cmd_init(None)
    sync()
    if not os.path.isfile(a.file):
        sys.exit(f"file not found: {a.file}")
    base = a.name or os.path.splitext(os.path.basename(a.file))[0]
    base = re.sub(r"[^a-z0-9_]+", "_", re.sub(r"^\d+_", "", base).lower()).strip("_") or "job"
    job = f"{next_number():03d}_{base}"
    os.makedirs(JOBS, exist_ok=True)
    shutil.copyfile(a.file, os.path.join(JOBS, job + ".py"))
    meta = {"project": getattr(a, "project", None), "timeout": getattr(a, "timeout_s", None),
            "needs_gpu": True if getattr(a, "gpu", False) else (False if getattr(a, "cpu", False) else None),
            "submitted": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}
    json.dump(meta, open(os.path.join(JOBS, job + ".meta.json"), "w"))
    commit_push(f"job: {job}", paths=[os.path.join("jobs", job + ".py"), os.path.join("jobs", job + ".meta.json")])
    print(f"submitted {job}" + (" [needs GPU]" if meta["needs_gpu"] else " [CPU/RAM job]" if meta["needs_gpu"] is False else ""))
    w = read_json(os.path.join(ROOT, "status", "worker.json")) or {}
    if meta["needs_gpu"] and w.get("runtime") == "cpu":
        print("WARNING: the worker is on a CPU-only runtime; this job will wait until Joey restarts with the GPU runtime")
    return job


def show(job, tail=6000):
    d = os.path.join(RESULTS, job)
    st = read_json(os.path.join(d, "status.json"))
    if not st:
        print(f"No result yet for {job}")
        return 2
    print(f"== {job}: state={st['state']} exit={st.get('exit_code')} ran {st.get('seconds')}s ==")
    op = os.path.join(d, "output.txt")
    if os.path.exists(op):
        out = open(op, errors="replace").read()
        print(("...[trimmed]...\n" + out[-tail:]) if len(out) > tail else out)
    listed = []
    for root, _d, fs in os.walk(os.path.join(d, "files")):
        for fn in sorted(fs):
            p = os.path.join(root, fn)
            listed.append(f"  {os.path.relpath(p, ROOT)} ({os.path.getsize(p)} bytes)")
    print("files returned:" + ("\n" + "\n".join(listed) if listed else " none"))
    if st.get("large_files_left_on_colab"):
        print("left on Colab (too big for git):", ", ".join(st["large_files_left_on_colab"]))
    return 0 if st["state"] == "ok" else 1


def watch(job, timeout, quiet=False):
    """Live view. Prints a progress line when it changes and only NEW log lines (token-cheap)."""
    t0, seen_lines, last_prog, last_note = time.time(), 0, None, 0
    while time.time() - t0 < timeout:
        sync()
        d = os.path.join(RESULTS, job)
        st = read_json(os.path.join(d, "status.json"))
        if st:
            pr = read_json(os.path.join(d, "progress.json")) or {}
            key = (pr.get("pct"), pr.get("msg"))
            if key != last_prog and st["state"] == "running":
                print(f"[{int(time.time() - t0):>4}s] {pr.get('pct', 0):g}% {pr.get('msg', '')}", flush=True)
                last_prog = key
            lv = os.path.join(d, "live.txt")
            if os.path.exists(lv) and not quiet:
                lines = open(lv, errors="replace").read().splitlines()
                new = lines[seen_lines:] if seen_lines <= len(lines) else lines
                for ln in new[-25:]:
                    if not ln.startswith("PROGRESS "):
                        print("  | " + ln[:200])
                seen_lines = len(lines)
            if st["state"] in TERMINAL:
                return show(job)
        elif time.time() - last_note > 60:
            w = read_json(os.path.join(ROOT, "status", "worker.json")) or {}
            age = worker_age(w)
            if age is None or age > STALE_MIN or w.get("state") != "online":
                print("  (worker not confirmed alive; ask Joey to run the Colab notebook)", flush=True)
            last_note = time.time()
        time.sleep(2)
    print(f"Timed out after {timeout}s waiting for {job}. Run `status`; the job may still be running on Colab (watch again).")
    return 2


def cmd_fetch(a):
    cmd_init(None)
    sync()
    src = os.path.join(RESULTS, a.job, "files")
    if not os.path.isdir(src):
        sys.exit(f"no files for {a.job}")
    os.makedirs(a.dest, exist_ok=True)
    n = 0
    for root, _d, fs in os.walk(src):
        for fn in fs:
            rel = os.path.relpath(os.path.join(root, fn), src)
            out = os.path.join(a.dest, rel)
            os.makedirs(os.path.dirname(out), exist_ok=True)
            shutil.copyfile(os.path.join(root, fn), out)
            n += 1
    print(f"copied {n} files to {a.dest}")
    return 0


def cmd_cancel(a):
    cmd_init(None)
    sync()
    os.makedirs(os.path.join(ROOT, "control", "cancel"), exist_ok=True)
    open(os.path.join(ROOT, "control", "cancel", a.job), "w").write("cancel\n")
    commit_push(f"control: cancel {a.job}", paths=[os.path.join("control", "cancel", a.job)])
    print(f"cancel requested for {a.job}")
    return 0


def cmd_stop(_a):
    cmd_init(None)
    sync()
    os.makedirs(os.path.join(ROOT, "control"), exist_ok=True)
    open(os.path.join(ROOT, "control", "STOP"), "w").write("stop\n")
    commit_push("control: stop worker", paths=[os.path.join("control", "STOP")])
    print("stop requested; the worker exits within a few seconds")
    return 0


def cmd_gc(a):
    """Reset the mailbox to one fresh commit (disposable branch; the only force-push we ever do, and only here)."""
    if not a.yes:
        sys.exit("gc forgets all results in the mailbox. Fetch what you need first, then run: bridge.py gc --yes")
    cmd_init(None)
    sync()
    n = next_number()
    keep = {"README.md"}
    for d in ("jobs", "results", "control"):
        shutil.rmtree(os.path.join(ROOT, d), ignore_errors=True)
        os.makedirs(os.path.join(ROOT, d))
        open(os.path.join(ROOT, d, ".keep"), "w").close()
    os.makedirs(os.path.join(ROOT, "status"), exist_ok=True)
    open(os.path.join(ROOT, "status", "next_job_number"), "w").write(str(n))
    git("checkout", "-q", "--orphan", "gc_tmp")
    git("add", "-A")
    git("commit", "-q", "-m", "gpu-mailbox: reset (gc)")
    p = git("push", "-q", "--force", "origin", f"HEAD:{BRANCH}", check=False)
    git("branch", "-q", "-M", BRANCH, check=False)
    if p.returncode:
        sys.exit("gc push failed: " + redact(p.stderr).strip())
    print(f"mailbox reset; job numbers continue from {n:03d}. A running worker resyncs by itself.")
    return 0


def main():
    ap = argparse.ArgumentParser(description="Claude <-> Colab GPU bridge")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("init")
    st = sub.add_parser("status"); st.add_argument("--need", choices=["gpu", "cpu"], help="which runtime the next job needs")
    for nm in ("submit", "run"):
        p = sub.add_parser(nm)
        p.add_argument("file")
        p.add_argument("--name")
        p.add_argument("--project")
        p.add_argument("--gpu", action="store_true", help="job needs a GPU: waits while the worker has none")
        p.add_argument("--cpu", action="store_true", help="job only needs CPU/RAM: runs on either runtime")
        p.add_argument("--timeout", type=int, default=None, help="seconds the job may run (worker max 10800); watch limit for run")
    w = sub.add_parser("watch"); w.add_argument("job"); w.add_argument("--timeout", type=int, default=1900)
    s = sub.add_parser("show"); s.add_argument("job")
    f = sub.add_parser("fetch"); f.add_argument("job"); f.add_argument("dest")
    c = sub.add_parser("cancel"); c.add_argument("job")
    sub.add_parser("stop")
    g = sub.add_parser("gc"); g.add_argument("--yes", action="store_true")
    a = ap.parse_args()
    if a.cmd in ("submit", "run"):
        a.timeout_s = a.timeout
    code = {"init": cmd_init, "status": cmd_status, "fetch": cmd_fetch, "cancel": cmd_cancel, "stop": cmd_stop, "gc": cmd_gc}.get(a.cmd)
    if code:
        sys.exit(code(a) or 0)
    if a.cmd == "submit":
        cmd_submit(a); sys.exit(0)
    if a.cmd == "run":
        job = cmd_submit(a); sys.exit(watch(job, (a.timeout or 1800) + 120))
    if a.cmd == "watch":
        cmd_init(None); sys.exit(watch(a.job, a.timeout))
    cmd_init(None); sync(); sys.exit(show(a.job))


if __name__ == "__main__":
    main()
