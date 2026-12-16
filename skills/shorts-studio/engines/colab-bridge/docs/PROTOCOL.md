# Protocol: exact job and result format

## Files
```
jobs/NNN_name.py            written by Claude (tools/bridge.py numbers them)
results/NNN_name/
    status.json             written by the worker when the job ends; its existence means "done"
    output.txt              stdout, plus "--- stderr ---" and stderr if any (last 200 KB)
    files/                  whatever the job wrote to $JOB_OUT (small files only)
status/worker.json          {"state": "online"|"stopped", "time": UTC, "gpu": "..."}
control/STOP                create to make the worker exit (it deletes a stale STOP at start-up)
```

## Worker behavior (worker.py)
1. On start: pulls, clears an old `control/STOP`, writes `status/worker.json` (online), pushes.
2. Loop every `POLL_SECONDS` (default 10): `git pull --rebase --autostash`.
   - `control/STOP` exists -> writes state `stopped`, pushes, exits.
   - Any `jobs/*.py` without `results/<name>/status.json` is pending. Pending jobs run **one at a time, sorted by name**. Each finishes and is committed and pushed before the next starts.
   - Every `HEARTBEAT_SECONDS` (default 600) it pushes a heartbeat commit that refreshes `status/worker.json`.
3. Pushes retry up to 4 times with `pull --rebase` in between (you and the worker both push).
4. Ctrl-C / stopping the cell writes state `stopped` (best effort).

Environment (set before starting the cell): `POLL_SECONDS`, `HEARTBEAT_SECONDS`, `JOB_TIMEOUT` (seconds, default 1800).

## Job environment
- Run as `python <job>.py` with the notebook's interpreter, cwd = repo root on Colab (`/content/Colab-GPU`).
- `JOB_OUT` = directory for output files. `PYTHONUNBUFFERED=1`.
- `GITHUB_TOKEN` is removed from the job's environment.
- stdout and stderr are captured and returned only when the job ends (no live streaming). For long jobs, also write small progress files into `$JOB_OUT`; they only come back at the end too, so keep jobs short enough to finish, or split them.

## status.json
```json
{"job": "003_gpu_image", "state": "ok", "exit_code": 0,
 "started": "UTC", "finished": "UTC", "seconds": 3.4,
 "gpu": "Tesla T4, 15360 MiB, 580.82.07",
 "large_files_left_on_colab": []}
```
`state` is one of: `ok` (exit 0), `error` (non-zero exit), `timeout` (killed after `JOB_TIMEOUT`), `worker_error` (worker could not launch it).

## Big files
Anything over 25 MB in `$JOB_OUT` is **moved** to `/content/outputs_big/<job>/` on Colab and listed in `large_files_left_on_colab`. It does not reach git. To get big outputs (videos) to the user, plan to save them to Google Drive (see `docs/VERIFIED.md`: untested) or have the user download them from Colab's file panel.

## Re-running and cleanup
- A job runs once. To run again, submit a new job (new number). Never delete a results folder to force a re-run.
- The worker only reloads `worker.py` when the cell is restarted.
- Colab's `/content` disappears with the session; the repo is the only persistent history.

## Latency (measured)
Push -> worker pickup 3-11 s (10 s polling), result visible to Claude 6-14 s after push for small jobs.
