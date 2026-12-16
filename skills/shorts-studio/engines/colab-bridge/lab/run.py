"""Lab entry point.  python run.py selftest | prereg | h1 | status"""
import argparse
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from labcore.core import Lab  # noqa: E402

PREREG_DIR = os.path.join(HERE, "prereg")


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["selftest", "prereg", "h1", "h2", "h3", "status"])
    ap.add_argument("--seeds", type=int, default=5)
    ap.add_argument("--steps", type=int, default=4000)
    ap.add_argument("--device", default="cpu")
    ap.add_argument("--fresh", action="store_true")
    ap.add_argument("--root", default=None)
    ap.add_argument("--runs-dir", default="results/008_h1_sparsity/files/runs")
    a = ap.parse_args(argv)

    import torch
    from experiments import h1, h2, h3
    from labcore.core import check_prereg_file, write_prereg_file
    lab = Lab(a.root)
    print(f"data folder: {lab.root}\n  ({lab.where})")
    print(f"torch {torch.__version__} | cuda available: {torch.cuda.is_available()} | device used: {a.device}")

    if a.cmd == "selftest":
        from labcore import toy
        r = toy.train(20, 5, 0.5, seed=0, steps=200, device=a.device, eval_samples=2000)
        assert r["eval_loss"] == r["eval_loss"] and r["eval_loss"] < 10, "training produced nonsense"
        print(f"selftest OK (tiny training run, loss {r['eval_loss']:.3f})")
    elif a.cmd == "prereg":
        path, new = h1.write_prereg(PREREG_DIR)
        print(("registered: " if new else "already registered (kept original): ") + path)
        for mod in (h2, h3):
            path, new = write_prereg_file(PREREG_DIR, mod.PREREG)
            print(("registered: " if new else "already registered (kept original): ") + path)
    elif a.cmd == "status":
        for rec in lab.read_log()[-10:]:
            print(rec)
    elif a.cmd == "h3":
        print(f"prereg {check_prereg_file(PREREG_DIR, h3.PREREG)} verified")
        t0 = time.time()
        summary = h3.run(lab, a.runs_dir)
        text = h3.report(summary)
        with open(lab.path("notes", "h3_report.txt"), "w") as f:
            f.write(text + "\n")
        print("\n" + text + f"\n\nfinished in {time.time() - t0:.0f}s")
    elif a.cmd == "h2":
        print(f"prereg {check_prereg_file(PREREG_DIR, h2.PREREG)} verified")
        summary = h2.run(lab, a.runs_dir)
        text = h2.report(summary)
        with open(lab.path("notes", "h2_report.txt"), "w") as f:
            f.write(text + "\n")
        print("\n" + text)
    elif a.cmd == "h1":
        h = h1.check_prereg(PREREG_DIR)
        print(f"prereg {h} verified")
        lab.log("session", cmd="h1", torch=torch.__version__, device=a.device, seeds=a.seeds, steps=a.steps)
        t0 = time.time()
        summary, _ = h1.run(lab, a.seeds, a.steps, a.device, a.fresh)
        text = h1.report(summary)
        with open(lab.path("notes", "h1_report.txt"), "w") as f:
            f.write(text + "\n")
        print("\n" + text)
        print(f"\nfinished in {time.time() - t0:.0f}s")


if __name__ == "__main__":
    main()
