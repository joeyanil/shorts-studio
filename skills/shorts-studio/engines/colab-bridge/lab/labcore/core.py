"""Lab core: where data lives, logging, pre-registration, result caching.

Everything the lab produces goes into ONE data folder (Google Drive if mounted),
so a Colab disconnect never loses work.
"""
import hashlib
import json
import os
import time

SUBDIRS = ("runs", "figures", "notes")


def default_root():
    """Pick the data folder. Returns (path, human description)."""
    env = os.environ.get("LAB_DATA")
    if env:
        return env, "LAB_DATA environment variable"
    job_out = os.environ.get("JOB_OUT")  # set by the Colab-GPU worker
    if job_out:
        return job_out, "Colab-GPU job output folder (returned through GitHub)"
    if os.path.isdir("/content/drive/MyDrive"):
        return "/content/drive/MyDrive/lab_data", "Google Drive (persistent)"
    if os.path.isdir("/content"):
        return ("/content/lab_data",
                "Colab LOCAL disk - WILL BE LOST when the session ends. Mount Google Drive first!")
    return os.path.join(os.getcwd(), "lab_data"), "local folder"


def config_hash(cfg):
    return hashlib.md5(json.dumps(cfg, sort_keys=True, default=str).encode()).hexdigest()[:8]


class Lab:
    def __init__(self, root=None):
        if root is None:
            root, self.where = default_root()
        else:
            self.where = "given path"
        self.root = root
        for s in SUBDIRS:
            os.makedirs(os.path.join(root, s), exist_ok=True)
        self.log_path = os.path.join(root, "notes", "lab_log.jsonl")

    def path(self, sub, name):
        return os.path.join(self.root, sub, name)

    # ---- logging -------------------------------------------------------
    def log(self, kind, **data):
        rec = {"t": time.strftime("%Y-%m-%d %H:%M:%S"), "kind": kind, **data}
        with open(self.log_path, "a") as f:
            f.write(json.dumps(rec, default=str) + "\n")
        return rec

    def read_log(self):
        if not os.path.exists(self.log_path):
            return []
        out = []
        with open(self.log_path) as f:
            for line in f:
                line = line.strip()
                if line:
                    out.append(json.loads(line))
        return out

    # ---- pre-registration ---------------------------------------------
    def prereg(self, id, claim, prediction, falsifier):
        """Record what we expect and what would prove us wrong BEFORE running.
        Never overwrites: if the id already exists, the original stays.
        Returns True if newly written, False if it already existed."""
        for r in self.read_log():
            if r.get("kind") == "prereg" and r.get("id") == id:
                return False
        self.log("prereg", id=id, claim=claim, prediction=prediction, falsifier=falsifier)
        return True

    # ---- cached runs ---------------------------------------------------
    def cached(self, name, cfg, fn, fresh=False):
        """Run fn() once per (name, cfg). Result is saved as JSON and reused next time.
        Returns (result, was_cached)."""
        key = f"{name}_{config_hash(cfg)}"
        path = self.path("runs", key + ".json")
        if os.path.exists(path) and not fresh:
            try:
                with open(path) as f:
                    return json.load(f), True
            except json.JSONDecodeError:
                pass  # half-written file from a crash: recompute
        result = fn()
        tmp = path + ".tmp"
        with open(tmp, "w") as f:
            json.dump(result, f, default=str)
        os.replace(tmp, path)  # atomic: never leaves a half-written result
        return result, False

    def save_json(self, sub, name, obj):
        path = self.path(sub, name)
        tmp = path + ".tmp"
        with open(tmp, "w") as f:
            json.dump(obj, f, default=str, indent=1)
        os.replace(tmp, path)
        return path


# ---- generic pre-registration files (used by H2 and later experiments) --------
def prereg_hash_of(prereg):
    return hashlib.md5(json.dumps(prereg, sort_keys=True).encode()).hexdigest()[:8]


def write_prereg_file(directory, prereg):
    os.makedirs(directory, exist_ok=True)
    path = os.path.join(directory, prereg["id"] + ".json")
    if os.path.exists(path):
        return path, False                      # never overwrite a registered plan
    with open(path, "w") as f:
        json.dump({**prereg, "hash": prereg_hash_of(prereg)}, f, indent=1)
    return path, True


def check_prereg_file(directory, prereg):
    path = os.path.join(directory, prereg["id"] + ".json")
    if not os.path.exists(path):
        raise SystemExit(f"No pre-registration for {prereg['id']}. Register first: python run.py prereg")
    if json.load(open(path)).get("hash") != prereg_hash_of(prereg):
        raise SystemExit(f"{prereg['id']}: code differs from the registered plan. Do not edit after registering.")
    return prereg_hash_of(prereg)
