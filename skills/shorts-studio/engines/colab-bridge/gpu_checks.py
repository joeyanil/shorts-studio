"""Run several GPU checks inside ONE job and get a clear PASS/FAIL report (use it for the 'test everything in one
Colab session' step). Put it in a job script:

    from gpu_checks import check, summary
    with check("torch sees the GPU"):
        import torch; assert torch.cuda.is_available()
    with check("model downloads", timeout=300):
        ...
    summary()      # prints  RESULT: DONE tests N pass P fail F , writes $JOB_OUT/report.json, exit code 1 if any failed

Each check has a time limit (default 600 s, main thread only), records seconds and the GPU memory peak, and one failing
check never stops the others."""
import contextlib, json, os, signal, sys, time, traceback

_results = []


class _Timeout(Exception):
    pass


def _vram_gb():
    try:
        import torch
        return round(torch.cuda.max_memory_allocated() / 1e9, 2) if torch.cuda.is_available() else 0.0
    except Exception:  # noqa: BLE001
        return 0.0


@contextlib.contextmanager
def check(name, timeout=600):
    t0 = time.time()
    rec = {"name": name, "ok": False, "seconds": 0, "vram_gb": 0.0, "error": ""}

    def _alarm(_s, _f):
        raise _Timeout(f"timeout after {timeout}s")
    try:
        signal.signal(signal.SIGALRM, _alarm)
        signal.alarm(int(timeout))
    except Exception:  # noqa: BLE001
        pass
    try:
        yield rec
        rec["ok"] = True
    except BaseException as e:  # noqa: BLE001
        if isinstance(e, KeyboardInterrupt):
            raise
        rec["error"] = "".join(traceback.format_exception_only(type(e), e)).strip()[-600:]
        traceback.print_exc()
    finally:
        try:
            signal.alarm(0)
        except Exception:  # noqa: BLE001
            pass
        rec["seconds"] = round(time.time() - t0, 1)
        rec["vram_gb"] = _vram_gb()
        _results.append(rec)
        print(("PASS " if rec["ok"] else "FAIL ") + f"{name}  {rec['seconds']}s  vram {rec['vram_gb']}GB" + ("" if rec["ok"] else "\n   " + rec["error"]), flush=True)


def summary():
    p = sum(1 for r in _results if r["ok"])
    f = len(_results) - p
    out = os.environ.get("JOB_OUT")
    if out:
        os.makedirs(out, exist_ok=True)
        json.dump(_results, open(os.path.join(out, "report.json"), "w"), indent=1)
    print(f"RESULT: DONE tests {len(_results)} pass {p} fail {f}", flush=True)
    if f:
        sys.exit(1)
