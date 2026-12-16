#!/usr/bin/env python3
"""Claude <-> Colab bridge helper (standard library only).

  python3 tools/bridge.py status
  python3 tools/bridge.py run my_script.py [--name short_name] [--timeout 600]
  python3 tools/bridge.py submit my_script.py [--name short_name]
  python3 tools/bridge.py wait 007_short_name [--timeout 600]
  python3 tools/bridge.py show 007_short_name
  python3 tools/bridge.py stop

Needs GITHUB_TOKEN in the environment (fine-grained token, Contents read+write
on this repo). The token is passed per command through http.extraheader and is
never written to disk, to the git config, or to the remote URL.

Exit codes: 0 ok | 1 job failed | 2 wait timed out | 3 worker not confirmed
"""
import argparse
import base64
import datetime
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import time

BRANCH = os.environ.get("MAILBOX_BRANCH", "gpu-mailbox")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JOBS = os.path.join(ROOT, "jobs")
RESULTS = os.path.join(ROOT, "results")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
STALE_MINUTES = 12  # worker heartbeat is every 10 minutes
AUTH = (
    "AUTHORIZATION: basic "
    + base64.b64encode(f"x-access-token:{TOKEN}".encode()).decode()
    if TOKEN
    else ""
)


def redact(text):
    return (text or "").replace(TOKEN, "***") if TOKEN else (text or "")


def git(*args, check=True):
    cmd = ["git", "-C", ROOT]
    if TOKEN:
        cmd += ["-c", f"http.extraheader={AUTH}"]
    cmd += list(args)
    env = dict(os.environ, GIT_TERMINAL_PROMPT="0")
    p = subprocess.run(cmd, capture_output=True, text=True, env=env)
    if check and p.returncode != 0:
        sys.exit(f"git {args[0]} failed: {redact(p.stderr).strip()}")
    return p


def pull():
    git("pull", "-q", "--rebase", "--autostash", "origin", BRANCH, check=False)


def commit_push(message, paths=None):
    if not TOKEN:
        sys.exit("GITHUB_TOKEN is not set. Export it first (never write it into a file).")
    if not git("config", "user.name", check=False).stdout.strip():
        git("config", "user.name", "Claude")
        git("config", "user.email", "noreply@anthropic.com")
    if paths:
        git("add", "--", *paths)
    else:
        git("add", "-A")
    if git("diff", "--cached", "--quiet", check=False).returncode == 0:
        return False  # nothing staged
    git("commit", "-q", "-m", message + "\n\nCo-Authored-By: Claude <noreply@anthropic.com>")
    p = None
    for _ in range(4):
        p = git("push", "origin", "HEAD:" + BRANCH, check=False)
        if p.returncode == 0:
            return True
        pull()
        time.sleep(1.5)
    sys.exit("push failed: " + redact(p.stderr).strip())


def read_json(path):
    try:
        with open(path) as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def parse_time(s):
    return datetime.datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ").replace(
        tzinfo=datetime.timezone.utc
    )


def next_number():
    nums = []
    for d in (JOBS, RESULTS):
        if os.path.isdir(d):
            for name in os.listdir(d):
                m = re.match(r"(\d+)_", name)
                if m:
                    nums.append(int(m.group(1)))
    return (max(nums) if nums else 0) + 1


def show(job, tail=6000):
    d = os.path.join(RESULTS, job)
    st = read_json(os.path.join(d, "status.json"))
    if not st:
        print(f"No result yet for {job}")
        return 2
    print(f"== {job}: state={st['state']} exit={st['exit_code']} ran {st['seconds']}s ==")
    out_path = os.path.join(d, "output.txt")
    if os.path.exists(out_path):
        with open(out_path, errors="replace") as f:
            out = f.read()
        if len(out) > tail:
            out = "...[trimmed]...\n" + out[-tail:]
        print(out)
    files_dir = os.path.join(d, "files")
    listed = []
    for root, _dirs, files in os.walk(files_dir):
        for fname in sorted(files):
            p = os.path.join(root, fname)
            listed.append(f"  {os.path.relpath(p, ROOT)} ({os.path.getsize(p)} bytes)")
    print("files returned:" + ("\n" + "\n".join(listed) if listed else " none"))
    if st.get("large_files_left_on_colab"):
        print("left on Colab (too big for git):", ", ".join(st["large_files_left_on_colab"]))
    return 0 if st["state"] == "ok" else 1


def cmd_status(_args):
    pull()
    worker = read_json(os.path.join(ROOT, "status", "worker.json")) or {}
    seen, recent = [], []
    if worker.get("time"):
        seen.append(parse_time(worker["time"]))
    for p in sorted(glob.glob(os.path.join(RESULTS, "*", "status.json"))):
        s = read_json(p)
        if s and s.get("finished"):
            seen.append(parse_time(s["finished"]))
            recent.append(s)
    now = datetime.datetime.now(datetime.timezone.utc)
    age = (now - max(seen)).total_seconds() / 60 if seen else None
    state = worker.get("state", "unknown")
    alive = state == "online" and age is not None and age <= STALE_MINUTES
    age_txt = f"{age:.1f} min ago" if age is not None else "never"
    print(f"worker state: {state} | last sign of life: {age_txt} | GPU: {worker.get('gpu', '?')}")
    for s in recent[-5:]:
        print(f"  {s['job']}: {s['state']} ({s['seconds']}s)")
    if alive:
        print("VERDICT: ALIVE - go ahead and submit jobs")
        return 0
    print("VERDICT: NOT CONFIRMED - ask the user to run the Colab cell (docs/COLAB_SETUP.md)")
    return 3


def cmd_submit(args):
    pull()
    if not os.path.isfile(args.file):
        sys.exit(f"file not found: {args.file}")
    base = args.name or os.path.splitext(os.path.basename(args.file))[0]
    base = re.sub(r"^\d+_", "", base)
    base = re.sub(r"[^a-z0-9_]+", "_", base.lower()).strip("_") or "job"
    job = f"{next_number():03d}_{base}"
    os.makedirs(JOBS, exist_ok=True)
    shutil.copyfile(args.file, os.path.join(JOBS, job + ".py"))
    commit_push(f"job: {job}", paths=[os.path.join("jobs", job + ".py")])
    print(f"submitted {job}")
    return job


def wait(job, timeout):
    t0 = time.time()
    while time.time() - t0 < timeout:
        pull()
        if os.path.exists(os.path.join(RESULTS, job, "status.json")):
            return show(job)
        time.sleep(3)
    print(
        f"Timed out after {timeout}s waiting for {job}. "
        "Run `python3 tools/bridge.py status` - the Colab cell may have stopped."
    )
    return 2


def cmd_stop(_args):
    os.makedirs(os.path.join(ROOT, "control"), exist_ok=True)
    with open(os.path.join(ROOT, "control", "STOP"), "w") as f:
        f.write("stop\n")
    commit_push("control: stop worker", paths=[os.path.join("control", "STOP")])
    print("stop requested; the worker exits within about 10 seconds")
    return 0


def main():
    ap = argparse.ArgumentParser(description="Claude <-> Colab bridge helper")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("status")
    for name in ("submit", "run"):
        p = sub.add_parser(name)
        p.add_argument("file")
        p.add_argument("--name")
        if name == "run":
            p.add_argument("--timeout", type=int, default=600)
    w = sub.add_parser("wait")
    w.add_argument("job")
    w.add_argument("--timeout", type=int, default=600)
    s = sub.add_parser("show")
    s.add_argument("job")
    sub.add_parser("stop")
    args = ap.parse_args()

    if args.cmd == "status":
        code = cmd_status(args)
    elif args.cmd == "submit":
        cmd_submit(args)
        code = 0
    elif args.cmd == "run":
        job = cmd_submit(args)
        code = wait(job, args.timeout)
    elif args.cmd == "wait":
        code = wait(args.job, args.timeout)
    elif args.cmd == "show":
        pull()
        code = show(args.job)
    else:
        code = cmd_stop(args)
    sys.exit(code)


if __name__ == "__main__":
    main()
