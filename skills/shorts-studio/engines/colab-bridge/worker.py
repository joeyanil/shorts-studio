#!/usr/bin/env python3
"""GPU worker v2.1 (runs inside Google Colab, on a GPU runtime OR a CPU-only runtime; standard library only).

One worker serves one OR MORE independent mailboxes (e.g. the `shorts-studio` repo and the `Colab-GPU` repo at the
same time). A mailbox is the `gpu-mailbox` branch of a repo, cloned in its own folder, with its own token. Repos never
see each other: each gets its own status, jobs and results. One job runs at a time (one GPU); waiting jobs of other
repos are served in turn, and their repos see "online, busy with another job".

Config: env MAILBOXES = JSON list of {"name","dir","branch","token","code_dir"}  (the Colab cell builds it),
or the single-mailbox env MAILBOX_DIR / MAILBOX_BRANCH / GITHUB_TOKEN / CODE_DIR / MAILBOX_NAME.

Job protocol (jobs/NNN_name.py, optional jobs/NNN_name.meta.json {"project","timeout","needs_gpu"}):
  needs_gpu true  -> waits while the runtime has no GPU;  false/absent -> runs on either runtime (CPU-only gives ~12 GB RAM too).
  results/<job>/status.json    state: running | ok | error | timeout | cancelled | worker_error
  results/<job>/progress.json  {"pct","msg","elapsed","updated"}   live while running
  results/<job>/live.txt       last ~120 log lines                 live while running
  results/<job>/output.txt     log tail (200 KB) when finished
  results/<job>/files/         everything the job wrote to $JOB_OUT (files > 25 MB stay on Colab)
A job reports progress by printing `PROGRESS 42% text` (or gpu_progress.progress()). It gets $JOB_OUT, $JOB_NAME and
$CODE_DIR. Cancel a running job: create control/cancel/<job>. Stop serving a repo: create control/STOP in its mailbox.
Tokens are never passed to jobs.
"""
import base64, datetime, json, os, re, shutil, signal, subprocess, sys, time, traceback

VERSION = "2.1"
HERE = os.path.dirname(os.path.abspath(__file__))
POLL_BUSY = float(os.environ.get("POLL_BUSY", "2"))
POLL_IDLE = float(os.environ.get("POLL_IDLE", "5"))
HEARTBEAT_SECONDS = int(os.environ.get("HEARTBEAT_SECONDS", "120"))
PROGRESS_PUSH = float(os.environ.get("PROGRESS_PUSH", "8"))
JOB_TIMEOUT = int(os.environ.get("JOB_TIMEOUT", "1800"))
MAX_TIMEOUT = int(os.environ.get("MAX_TIMEOUT", "10800"))
BIG_FILE_BYTES = 25 * 1024 * 1024
MAX_LOG_BYTES = 200 * 1024
LIVE_LINES = 120
SHOW_LINES = 6                      # log lines echoed to the notebook per update
BIG_DIR = os.environ.get("BIG_DIR", "/content/outputs_big")
LOG_DIR = os.environ.get("LOG_DIR", "/content/joblogs")
UTC_OFFSET = float(os.environ.get("LOCAL_UTC_OFFSET", "0"))      # only for the clock shown in the notebook
COLOR = os.environ.get("COLOR", "1") != "0" and not os.environ.get("NO_COLOR")
PROG_RE = re.compile(r"^PROGRESS\s+([0-9]+(?:\.[0-9]+)?)\s*%?\s*(.*)$")


# ---------------------------------------------------------------- pretty output
def c(code, s):
    return f"\033[{code}m{s}\033[0m" if COLOR else s


def GREEN(s): return c("32", s)
def RED(s): return c("31", s)
def YELLOW(s): return c("33", s)
def CYAN(s): return c("36", s)
def DIM(s): return c("2", s)
def BOLD(s): return c("1", s)


_idle = False


def utc_now():
    return datetime.datetime.now(datetime.timezone.utc)


def now():
    return utc_now().strftime("%Y-%m-%dT%H:%M:%SZ")


def clock():
    return (utc_now() + datetime.timedelta(hours=UTC_OFFSET)).strftime("%H:%M:%S")


def say(msg="", stamp=True):
    """print one line; first clears the in-place idle status line"""
    global _idle
    if _idle:
        sys.stdout.write("\r\033[K")
        _idle = False
    print((DIM(f"[{clock()}] ") if stamp else "") + msg, flush=True)


def idle_line(msg):
    global _idle
    if COLOR:
        sys.stdout.write("\r\033[K" + msg)
        sys.stdout.flush()
        _idle = True


def fmt_secs(s):
    s = int(s)
    return f"{s // 3600}h {s % 3600 // 60:02d}m" if s >= 3600 else (f"{s // 60}m {s % 60:02d}s" if s >= 60 else f"{s}s")


def fmt_mb(b):
    return f"{b / 1048576:.1f} MB" if b >= 1048576 else f"{b / 1024:.0f} KB"


def bar(pct, width=12):
    n = int(round(width * pct / 100))
    return "█" * n + "░" * (width - n)


# ---------------------------------------------------------------- hardware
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


def gpu_short():
    v = smi("name,memory.total")
    return f"{v[0]} · {round(int(v[1]) / 1024)} GB" if v and v[1].isdigit() else "no GPU detected"


def has_gpu():
    return os.environ.get("FORCE_NO_GPU") != "1" and smi("name") is not None


def ram_gb():
    """(total, available) in GB from /proc/meminfo"""
    try:
        m = {l.split(":")[0]: int(l.split()[1]) for l in open("/proc/meminfo")}
        return round(m["MemTotal"] / 1048576, 1), round(m.get("MemAvailable", m["MemFree"]) / 1048576, 1)
    except Exception:  # noqa: BLE001
        return None, None


def machine_short():
    tot, _free = ram_gb()
    base = gpu_short() if has_gpu() else "CPU runtime (no GPU)"
    return f"{base} · {tot} GB RAM · {os.cpu_count()} CPUs"


HAS_GPU = has_gpu()


# ---------------------------------------------------------------- mailbox
class Box:
    def __init__(self, name, dir, branch, token, code_dir=None):
        self.name, self.dir, self.branch, self.token = name, os.path.abspath(dir), branch, token or ""
        self.code_dir = code_dir or HERE
        self.auth = "AUTHORIZATION: basic " + base64.b64encode(f"x-access-token:{self.token or 'none'}".encode()).decode()
        self.done, self.last_hb, self.stopped, self.error, self.blocked = 0, 0.0, False, None, []

    def redact(self, t):
        return (t or "").replace(self.token, "***") if self.token else (t or "")

    def git(self, *args, check=True):
        cmd = ["git", "-C", self.dir, "-c", f"http.extraheader={self.auth}", *args]
        p = subprocess.run(cmd, capture_output=True, text=True, env=dict(os.environ, GIT_TERMINAL_PROMPT="0"))
        if check and p.returncode != 0:
            raise RuntimeError(f"git {args[0]} failed: {self.redact(p.stderr).strip()}")
        return p

    def remote_head(self):
        p = self.git("ls-remote", "origin", f"refs/heads/{self.branch}", check=False)
        return p.stdout.split()[0] if p.returncode == 0 and p.stdout.strip() else None

    def local_head(self):
        p = self.git("rev-parse", "HEAD", check=False)
        return p.stdout.strip() if p.returncode == 0 else None

    def pull(self):
        p = self.git("pull", "--rebase", "--autostash", "origin", self.branch, check=False)
        if p.returncode != 0:      # history was reset (gc): the mailbox is disposable, follow the remote
            self.git("rebase", "--abort", check=False)
            self.git("fetch", "origin", self.branch, check=False)
            self.git("reset", "--hard", f"origin/{self.branch}", check=False)
            say(DIM(f"{self.name}: mailbox resynced (history was reset)"))

    def commit_and_push(self, message):
        self.git("add", "-A")
        if not self.git("status", "--porcelain").stdout.strip():
            return True
        self.git("commit", "-q", "-m", message)
        p = None
        for _ in range(5):
            p = self.git("push", "origin", f"HEAD:{self.branch}", check=False)
            if p.returncode == 0:
                return True
            self.pull()
            time.sleep(1.5)
        say(YELLOW(f"⚠ {self.name}: push failed after retries: {self.redact(p.stderr).strip()[:200]}"))
        return False

    def path(self, *p):
        return os.path.join(self.dir, *p)

    def state(self, state, current=None, done=None):
        g = smi("utilization.gpu,memory.used,memory.total,temperature.gpu") or ["?", "?", "?", "?"]
        try:
            free_gb = round(shutil.disk_usage("/content" if os.path.isdir("/content") else "/").free / 1e9, 1)
        except Exception:  # noqa: BLE001
            free_gb = None
        os.makedirs(self.path("status"), exist_ok=True)
        with open(self.path("status", "worker.json"), "w") as f:
            tot, free_ram = ram_gb()
            json.dump({"state": state, "time": now(), "gpu": gpu_info(), "worker_version": VERSION,
                       "runtime": "gpu" if HAS_GPU else "cpu", "ram_total_gb": tot, "ram_free_gb": free_ram, "cpus": os.cpu_count(),
                       "waiting_for_gpu": list(self.blocked),
                       "gpu_util_pct": g[0], "vram_used_mb": g[1], "vram_total_mb": g[2], "temp_c": g[3],
                       "disk_free_gb": free_gb, "current_job": current, "queue": len(self.pending()),
                       "jobs_done": self.done if done is None else done}, f, indent=2)
        self.last_hb = time.time()

    def pending(self):
        jd = self.path("jobs")
        if not os.path.isdir(jd):
            return []
        return [f[:-3] for f in sorted(os.listdir(jd)) if f.endswith(".py")
                and not os.path.exists(self.path("results", f[:-3], "status.json"))]

    def runnable(self):
        """pending jobs this runtime can run now; jobs that need a GPU wait while the runtime has none"""
        out, self.blocked = [], []
        for j in self.pending():
            if self.meta(j).get("needs_gpu") is True and not HAS_GPU:
                self.blocked.append(j)
            else:
                out.append(j)
        return out

    def meta(self, name):
        try:
            return json.load(open(self.path("jobs", name + ".meta.json")))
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


# ---------------------------------------------------------------- running a job
def run_job(box, name, others):
    meta = box.meta(name)
    try:
        timeout = min(int(meta.get("timeout") or JOB_TIMEOUT), MAX_TIMEOUT)
    except (TypeError, ValueError):
        timeout = JOB_TIMEOUT
    script = box.path("jobs", name + ".py")
    out_dir = box.path("results", name)
    files_dir = os.path.join(out_dir, "files")
    os.makedirs(files_dir, exist_ok=True)
    os.makedirs(LOG_DIR, exist_ok=True)
    log_path = os.path.join(LOG_DIR, f"{box.name}__{name}.log")
    started, t0 = now(), time.time()
    base = {"job": name, "project": meta.get("project"), "started": started, "timeout_s": timeout}
    write_json(os.path.join(out_dir, "status.json"), dict(base, state="running", exit_code=None, seconds=0))
    write_json(os.path.join(out_dir, "progress.json"), {"pct": 0, "msg": "started", "elapsed": 0, "updated": now()})
    box.state("online", current=name)
    box.commit_and_push(f"running: {name}")
    proj = f" · project {meta['project']}" if meta.get("project") else ""
    say(CYAN(f"▶ {box.name}  {name}") + DIM(f"  started{proj} · limit {fmt_secs(timeout)}"))

    env = dict(os.environ, JOB_OUT=files_dir, JOB_NAME=name, CODE_DIR=box.code_dir, PYTHONUNBUFFERED="1",
               PYTHONPATH=HERE + os.pathsep + os.environ.get("PYTHONPATH", ""))
    env.pop("GITHUB_TOKEN", None)
    env.pop("MAILBOXES", None)
    logf = open(log_path, "wb")
    proc = subprocess.Popen([sys.executable, script], cwd=box.dir, env=env, stdout=logf, stderr=subprocess.STDOUT,
                            start_new_session=True)
    state, code, note = None, None, ""
    pos, pct, msg, last_push, last_sig, shown, pending_lines = 0, 0.0, "running", 0.0, None, None, []
    cancel_file = box.path("control", "cancel", name)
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
                    pct, msg = min(100.0, float(m.group(1))), m.group(2)[:120]
                elif line.strip():
                    pending_lines.append(line.rstrip()[:130])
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
                box.state("online", current=name)
                box.commit_and_push(f"live: {name} {pct:.0f}%")
                last_sig = sig
                if (pct, msg) != shown:
                    say(f"  {CYAN(bar(pct))} {pct:>3.0f}%  {msg}" + DIM(f"  · {fmt_secs(el)}"))
                    shown = (pct, msg)
                for ln in pending_lines[-SHOW_LINES:]:
                    say(DIM("  │ " + ln), stamp=False)
                if len(pending_lines) > SHOW_LINES:
                    say(DIM(f"  │ … {len(pending_lines) - SHOW_LINES} more lines (full log comes back with the result)"), stamp=False)
                pending_lines = []
            last_push = time.time()
            box.pull()          # also brings in cancel requests and new jobs
            for ob in others:   # keep the other repos' Claude informed: worker alive, busy
                if not ob.stopped and time.time() - ob.last_hb > HEARTBEAT_SECONDS:
                    try:
                        ob.state("online", current="(busy with a job of another repo)")
                        ob.commit_and_push("heartbeat (busy)")
                    except Exception:  # noqa: BLE001
                        pass
        time.sleep(0.5)
    logf.close()
    if state is None:
        state = "ok" if code == 0 else "error"
    try:
        log = open(log_path, "rb").read().decode("utf-8", errors="replace")
    except OSError:
        log = ""
    log = log + (("\n" + note) if note else "")

    left_on_colab, returned = [], []
    for root, _d, fs in os.walk(files_dir):
        for fn in fs:
            p = os.path.join(root, fn)
            if os.path.getsize(p) > BIG_FILE_BYTES:
                dd = os.path.join(BIG_DIR, f"{box.name}__{name}")
                os.makedirs(dd, exist_ok=True)
                dest = os.path.join(dd, fn)
                shutil.move(p, dest)
                left_on_colab.append(dest)
            else:
                returned.append((fn, os.path.getsize(p)))
    with open(os.path.join(out_dir, "output.txt"), "w") as f:
        f.write(log[-MAX_LOG_BYTES:])
    try:
        os.remove(os.path.join(out_dir, "live.txt"))
    except OSError:
        pass
    secs = time.time() - t0
    write_json(os.path.join(out_dir, "progress.json"), {"pct": 100 if state == "ok" else pct, "msg": state,
                                                         "elapsed": round(secs), "updated": now()})
    write_json(os.path.join(out_dir, "status.json"), dict(base, state=state, exit_code=code, finished=now(),
               seconds=round(secs, 1), gpu=gpu_info(), large_files_left_on_colab=left_on_colab))
    if state == "ok":
        say(GREEN(f"✔ {box.name}  {name}") + f"  finished OK in {fmt_secs(secs)}")
    elif state == "error":
        say(RED(f"✘ {box.name}  {name}") + f"  FAILED (exit {code}) after {fmt_secs(secs)}")
        for ln in log.strip().splitlines()[-12:]:
            say(RED("  │ " + ln[:150]), stamp=False)
    else:
        say(YELLOW(f"■ {box.name}  {name}") + f"  {state.upper()} after {fmt_secs(secs)}")
    if returned:
        names = ", ".join(f"{n} ({fmt_mb(s)})" for n, s in returned[:4]) + (f" +{len(returned) - 4} more" if len(returned) > 4 else "")
        say(DIM(f"  sent back: {names}"), stamp=False)
    for p in left_on_colab:
        say(YELLOW(f"  kept on Colab (too big for git): {p} ({fmt_mb(os.path.getsize(p))})"), stamp=False)
    return state


# ---------------------------------------------------------------- setup + main loop
def load_boxes():
    raw = os.environ.get("MAILBOXES")
    if raw:
        return [Box(m["name"], m["dir"], m.get("branch", "gpu-mailbox"), m.get("token", ""), m.get("code_dir")) for m in json.loads(raw)]
    d = os.environ.get("MAILBOX_DIR", "/content/gpu-mailbox")
    return [Box(os.environ.get("MAILBOX_NAME", os.path.basename(d.rstrip("/")) or "mailbox"), d,
                os.environ.get("MAILBOX_BRANCH", "gpu-mailbox"), os.environ.get("GITHUB_TOKEN", ""), os.environ.get("CODE_DIR"))]


def setup_box(b):
    if not b.token and not os.environ.get("ALLOW_NO_TOKEN"):
        raise RuntimeError("no token (Colab secret missing or notebook access off)")
    if not os.path.isdir(b.path(".git")):
        raise RuntimeError(f"{b.dir} is not a git clone of the mailbox branch. If this comes from an OLD notebook cell, replace "
                           "the cell with the new one (colab_cell.py, see docs/COLAB_SETUP.md).")
    b.git("config", "user.name", "colab-worker")
    b.git("config", "user.email", "colab-worker@users.noreply.github.com")
    b.pull()
    stop = b.path("control", "STOP")
    if os.path.exists(stop):
        os.remove(stop)
    b.state("online")
    b.commit_and_push("worker online")


def banner(boxes):
    line = "─" * 54
    say(BOLD(line), stamp=False)
    say(BOLD(f" GPU WORKER v{VERSION}") + f"  ·  {machine_short()}", stamp=False)
    if not HAS_GPU:
        say(YELLOW(" CPU-only runtime: fine for rendering/encoding/RAM-heavy work. Jobs that need a GPU will WAIT;"), stamp=False)
        say(YELLOW(" to run them: Runtime > Change runtime type > T4 GPU, then run this cell again."), stamp=False)
    say(BOLD(line), stamp=False)
    say(f" Serving {len(boxes)} independent repo{'s' if len(boxes) != 1 else ''} (one job at a time):", stamp=False)
    for b in boxes:
        if b.error:
            say(RED(f"   ✘ {b.name:<14} not served: {b.error[:140]}"), stamp=False)
        else:
            n = len(b.pending())
            say(GREEN(f"   ● {b.name:<14}") + f" branch {b.branch}" + DIM(f"  ·  {n} job{'s' if n != 1 else ''} waiting"), stamp=False)
    say(DIM(" Claude sees this worker as ONLINE. Stop the cell (■) to end it."), stamp=False)
    say(DIM(f" Times are shown as local time (UTC{UTC_OFFSET:+g})." if UTC_OFFSET else " Times are UTC."), stamp=False)
    say(BOLD(line), stamp=False)


def main():
    boxes = load_boxes()
    for b in boxes:
        try:
            setup_box(b)
        except Exception as e:  # noqa: BLE001
            b.error = b.redact(str(e))
    live = [b for b in boxes if not b.error]
    banner(boxes)
    if not live:
        sys.exit("No mailbox could be served (see the red lines above).")
    started, last_served, busy_until, warned = time.time(), -1, 0.0, set()
    while True:
        try:
            for b in live:
                if b.stopped:
                    continue
                rh = b.remote_head()
                if rh and rh != b.local_head():
                    b.pull()
                if os.path.exists(b.path("control", "STOP")):
                    b.state("stopped")
                    b.commit_and_push("worker stopped")
                    b.stopped = True
                    say(YELLOW(f"■ {b.name}: stop requested, no longer served"))
            active = [b for b in live if not b.stopped]
            if not active:
                say("All repos stopped. Worker exits.")
                return
            ran = False
            for i in range(len(active)):
                b = active[(last_served + 1 + i) % len(active)]
                jobs = b.runnable()
                for j in b.blocked:
                    if (b.name, j) not in warned:
                        warned.add((b.name, j))
                        say(YELLOW(f"⏸ {b.name}  {j}  needs a GPU, this runtime has none: waiting (Claude will ask you to restart with the GPU runtime)"))
                if jobs:
                    last_served = active.index(b)
                    run_job(b, jobs[0], [o for o in active if o is not b])
                    b.done += 1
                    b.commit_and_push(f"results: {jobs[0]}")
                    busy_until, ran = time.time() + 30, True
                    break
            for b in active:
                if time.time() - b.last_hb > HEARTBEAT_SECONDS:
                    b.state("online")
                    b.commit_and_push("heartbeat")
            if not ran:
                done = sum(b.done for b in boxes)
                nb = sum(len(b.blocked) for b in active)
                idle_line((YELLOW(f"⏸ {nb} job(s) need a GPU runtime · ") if nb else GREEN("● ")) + f"waiting for jobs · up {fmt_secs(time.time() - started)} · {done} done · {clock()}")
        except Exception as e:  # noqa: BLE001
            say(RED(f"loop error: {e}")[:300])
            traceback.print_exc()
        time.sleep(POLL_BUSY if time.time() < busy_until else POLL_IDLE)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        say(YELLOW("worker stopped (cell interrupted)"))
        try:
            for b in load_boxes():
                if os.path.isdir(b.path(".git")):
                    b.state("stopped")
                    b.commit_and_push("worker stopped")
        except Exception:  # noqa: BLE001
            pass
