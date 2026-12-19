# Colab setup (for Joey): ONE notebook serves BOTH repos

## One-time
1. Colab: **Runtime > Change runtime type > T4 GPU**.
2. Sidebar key icon (**Secrets**), **Notebook access ON**: either one `GITHUB_TOKEN` that has **Contents: Read and write on both `joeyanil/shorts-studio` and `joeyanil/Colab-GPU`**, or one token per repo to keep them fully separate: `GITHUB_TOKEN_SHORTS_STUDIO` and `GITHUB_TOKEN_COLAB_GPU` (a per-repo secret is used first, then `GITHUB_TOKEN`).
3. ONE cell = the content of `colab_cell.py` (same file in both repos; also inside the notebook in each repo). At its top, `SERVE = ["shorts-studio", "Colab-GPU"]`: delete a name to serve only the other repo. `LOCAL_UTC_OFFSET = 3` only sets the clock shown.
4. Each repo's Claude creates that repo's `gpu-mailbox` branch the first time it connects (`bridge.py status`), so connect once before running the cell. If one repo is not ready, the cell skips it with a red line and still serves the other.

## Every session
Run the cell. It prints which repos are being served and a status line, then keeps running (keep the tab open). Tell Claude "the notebook is running".

## What you see
A header (GPU, repos served, jobs waiting), then for each job: ▶ started, a progress bar with the latest log lines, ✔ finished (or ✘ failed with the last error lines), and what was sent back. When idle one line shows "waiting for jobs".

## Independence
Each repo has its own mailbox branch, jobs, results, status, token and code folder. One GPU means one job at a time; waiting jobs are served in turn, and the other repo's Claude sees the worker as online and busy. Stopping one repo (`bridge.py stop` there) does not stop the other.

---
(Old setup, for reference only: the cell that cloned the repo once and ran `%run worker.py`.)

**Runtime choice (2026-12-19):** Colab is also used for RAM-heavy work without a GPU (the chat sandbox has only ~2 CPUs and 4-8 GB RAM). Claude asks Joey for "the GPU runtime" or "the CPU-only runtime, no GPU needed"; `bridge.py submit/run --gpu|--cpu`, `status --need gpu|cpu` (exit 4 = CPU-only but GPU needed), worker.json reports runtime and RAM. GPU jobs wait on a CPU runtime. Details: docs/GPU.md section 0b. Switching: Runtime > Change runtime type, then run the cell again.
