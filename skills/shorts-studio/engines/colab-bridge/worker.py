#!/usr/bin/env python3
"""Colab GPU bridge worker.

Runs inside a Google Colab notebook. Every few seconds it pulls this private
GitHub repo, runs any new script in jobs/ that has no results yet, and pushes
the output back to results/<job-name>/.

Needs the environment variable GITHUB_TOKEN (set from Colab Secrets).
To stop it remotely, create a file named control/STOP in the repo.
"""
import base64
import datetime
import json
import os
import shutil
import subprocess
import sys
import time
import traceback

REPO_DIR = os.path.dirname(os.path.abspath(__file__))
BRANCH = os.environ.get("MAILBOX_BRANCH", "gpu-mailbox")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
POLL_SECONDS = int(os.environ.get("POLL_SECONDS", "10"))
HEARTBEAT_SECONDS = int(os.environ.get("HEARTBEAT_SECONDS", "600"))
JOB_TIMEOUT = int(os.environ.get("JOB_TIMEOUT", "1800"))
BIG_FILE_BYTES = 25 * 1024 * 1024  # bigger files stay on Colab, not in git
MAX_LOG_BYTES = 200 * 1024
BIG_DIR = "/content/outputs_big"

if not TOKEN:
    sys.exit("GITHUB_TOKEN is not set. Add it in Colab Secrets (key icon) and enable notebook access.")

AUTH = "AUTHORIZATION: basic " + base64.b64encode(
    f"x-access-token:{TOKEN}".encode()
).decode()


def now():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def redact(text):
    return (text or "").replace(TOKEN, "***")


def to_text(value):
    if value is None:
        return ""
    if isinstance(value, bytes):
        return value.decode("utf-8", errors="replace")
    return value


def git(*args, check=True):
    cmd = ["git", "-C", REPO_DIR, "-c", f"http.extraheader={AUTH}", *args]
    env = dict(os.environ, GIT_TERMINAL_PROMPT="0")
    p = subprocess.run(cmd, capture_output=True, text=True, env=env)
    if check and p.returncode != 0:
        raise RuntimeError(f"git {args[0]} failed: {redact(p.stderr).strip()}")
    return p


def pull():
    git("pull", "--rebase", "--autostash", "origin", BRANCH, check=False)


def commit_and_push(message):
    git("add", "-A")
    if not git("status", "--porcelain").stdout.strip():
        return
    git("commit", "-m", message)
    for _ in range(4):
        p = git("push", "origin", "HEAD:" + BRANCH, check=False)
        if p.returncode == 0:
            return
        pull()
        time.sleep(2)
    print(f"[{now()}] push failed after retries: {redact(p.stderr).strip()}")


def gpu_info():
    try:
        out = subprocess.run(
            ["nvidia-smi", "--query-gpu=name,memory.total,driver_version",
             "--format=csv,noheader"],
            capture_output=True, text=True, timeout=20,
        ).stdout.strip()
        return out or "no GPU detected"
    except Exception as e:  # noqa: BLE001
        return f"nvidia-smi unavailable: {e}"


def write_worker_status(state):
    os.makedirs(os.path.join(REPO_DIR, "status"), exist_ok=True)
    with open(os.path.join(REPO_DIR, "status", "worker.json"), "w") as f:
        json.dump({"state": state, "time": now(), "gpu": gpu_info()}, f, indent=2)


def pending_jobs():
    jobs_dir = os.path.join(REPO_DIR, "jobs")
    if not os.path.isdir(jobs_dir):
        return []
    names = []
    for fname in sorted(os.listdir(jobs_dir)):
        if fname.endswith(".py"):
            name = fname[:-3]
            if not os.path.exists(os.path.join(REPO_DIR, "results", name, "status.json")):
                names.append(name)
    return names


def run_job(name):
    script = os.path.join(REPO_DIR, "jobs", name + ".py")
    out_dir = os.path.join(REPO_DIR, "results", name)
    files_dir = os.path.join(out_dir, "files")
    os.makedirs(files_dir, exist_ok=True)

    env = dict(os.environ, JOB_OUT=files_dir, PYTHONUNBUFFERED="1")
    env.pop("GITHUB_TOKEN", None)  # jobs never need the token

    started, t0 = now(), time.time()
    try:
        p = subprocess.run(
            [sys.executable, script], cwd=REPO_DIR, env=env,
            capture_output=True, text=True, timeout=JOB_TIMEOUT,
        )
        code = p.returncode
        state = "ok" if code == 0 else "error"
        log = p.stdout + (("\n--- stderr ---\n" + p.stderr) if p.stderr else "")
    except subprocess.TimeoutExpired as e:
        code, state = -1, "timeout"
        log = to_text(e.stdout) + "\n--- stderr ---\n" + to_text(e.stderr)
        log += f"\n[worker] killed after {JOB_TIMEOUT}s"
    except Exception as e:  # noqa: BLE001
        code, state, log = -2, "worker_error", f"[worker] {e!r}"

    # Big files stay on Colab (git rejects > 100 MB and gets slow long before).
    left_on_colab = []
    for root, _dirs, files in os.walk(files_dir):
        for fname in files:
            path = os.path.join(root, fname)
            if os.path.getsize(path) > BIG_FILE_BYTES:
                dest_dir = os.path.join(BIG_DIR, name)
                os.makedirs(dest_dir, exist_ok=True)
                dest = os.path.join(dest_dir, fname)
                shutil.move(path, dest)
                left_on_colab.append(dest)

    with open(os.path.join(out_dir, "output.txt"), "w") as f:
        f.write(log[-MAX_LOG_BYTES:])
    with open(os.path.join(out_dir, "status.json"), "w") as f:
        json.dump({
            "job": name, "state": state, "exit_code": code,
            "started": started, "finished": now(),
            "seconds": round(time.time() - t0, 1),
            "gpu": gpu_info(), "large_files_left_on_colab": left_on_colab,
        }, f, indent=2)
    print(f"[{now()}] {name}: {state} in {round(time.time() - t0, 1)}s")


def main():
    git("config", "user.name", "colab-worker")
    git("config", "user.email", "colab-worker@users.noreply.github.com")
    pull()

    stop_file = os.path.join(REPO_DIR, "control", "STOP")
    if os.path.exists(stop_file):  # clear an old stop request from a past run
        os.remove(stop_file)

    write_worker_status("online")
    commit_and_push("worker online")
    print(f"[{now()}] worker online. GPU: {gpu_info()}")
    print(f"Polling every {POLL_SECONDS}s. Stop the cell, or add control/STOP to the repo, to end it.")

    last_heartbeat = time.time()
    while True:
        try:
            pull()
            if os.path.exists(stop_file):
                write_worker_status("stopped")
                commit_and_push("worker stopped")
                print(f"[{now()}] stop requested, exiting")
                return
            for name in pending_jobs():
                print(f"[{now()}] running {name}")
                run_job(name)
                commit_and_push(f"results: {name}")
            if time.time() - last_heartbeat > HEARTBEAT_SECONDS:
                write_worker_status("online")
                commit_and_push("heartbeat")
                last_heartbeat = time.time()
        except Exception as e:  # noqa: BLE001
            print(f"[{now()}] loop error: {redact(str(e))}")
            traceback.print_exc()
        time.sleep(POLL_SECONDS)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        try:
            write_worker_status("stopped")
            commit_and_push("worker stopped")
        except Exception:  # noqa: BLE001
            pass
        print("worker stopped")
