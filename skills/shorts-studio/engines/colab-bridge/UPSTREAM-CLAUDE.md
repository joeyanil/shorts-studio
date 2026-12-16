# CLAUDE.md - START HERE (any Claude session)

The user (joeyanil) wants to use their **free Google Colab T4 GPU** through you.
This repo is a **working, tested bridge** for that. Read this file, then work.
Do **not** re-test anything listed in `docs/VERIFIED.md`; it was confirmed more than once.

## Trigger
The user says something like "use my Colab GPU bridge" and shares this repo's link.
Your first question is usually just: **"Is your Colab cell running?"**
(Also ask for the GitHub token if they have not pasted one. See "Token" below.)

## What this is
Your sandbox cannot connect to Colab directly: its network blocks tunnel hosts
(ngrok, trycloudflare, ...) and nothing can connect *into* it. GitHub is
allowed, so GitHub is used as a **mailbox**:

```
Claude sandbox --push job--> GitHub repo <--poll every 10 s-- Colab notebook "Claude integration" (T4 GPU)
Claude sandbox <--pull results-- GitHub repo <--push results-- worker.py runs the job
```

- You write Python scripts into `jobs/`.
- `worker.py` (running in the user's Colab notebook) pulls the repo every 10 s, runs each new job once, and pushes `results/<job>/`.
- Round trip is about 6-14 seconds. Only works while the user's Colab cell is running.

Do not look for other ways to reach Colab (tunnels, other hosts). The sandbox allowlist is deliberate; do not probe it.

## Token (needed to push jobs)
- You need a GitHub **fine-grained token** with *Contents: Read and write* on this repo only. The user pastes it in chat.
- If they have none: GitHub -> Settings -> Developer settings -> Fine-grained tokens -> this repo only -> Contents: Read and write.
- Keep it in an **environment variable** only. Never write it into a file, the git remote URL, git config, a commit, or a job. Do not repeat it back to the user. `tools/bridge.py` passes it per command via `http.extraheader`.
- Suggest the user revoke and recreate the token now and then, especially after pasting it in chat.

## Start sequence (do exactly this)
```bash
export GITHUB_TOKEN='<token the user pasted>'
H="AUTHORIZATION: basic $(printf 'x-access-token:%s' "$GITHUB_TOKEN" | base64 -w0)"
git -c http.extraheader="$H" clone https://github.com/joeyanil/Colab-GPU.git
cd Colab-GPU
python3 tools/bridge.py status      # exit 0 = worker alive, 3 = not confirmed
```
- If a git command fails with TLS or proxy errors, read `/root/.ccr/README.md` (the sandbox proxy notes). Never disable TLS verification.
- If `status` says NOT CONFIRMED but the user says the cell is running, wait one minute and run `status` again, then ask them to re-run the cell (`docs/COLAB_SETUP.md`).

## Working
```bash
python3 tools/bridge.py run my_script.py --name short_name   # submit + wait + print output
python3 tools/bridge.py submit my_script.py                  # submit only
python3 tools/bridge.py wait 007_short_name --timeout 900    # wait for a job
python3 tools/bridge.py show 007_short_name                  # print a finished job again
python3 tools/bridge.py stop                                 # ask the worker to exit
```
`bridge.py` numbers jobs automatically (`NNN_name.py`), commits only the job file, pushes, polls, and prints status, log and the file list. Exit codes: 0 ok, 1 job failed, 2 wait timed out, 3 worker not confirmed.

Loop: write script -> `run` -> read output -> fix -> `run` again as a new job.
Scripts you want to look at (images, JSON) come back in `results/<job>/files/`; read or send them to the user.

## Job rules (details in `docs/PROTOCOL.md`)
- A job is one Python script. It runs once, alone, in name order. cwd is the repo root on Colab.
- Write outputs into `os.environ["JOB_OUT"]`. Print progress to stdout; it comes back as `output.txt` (last 200 KB).
- Files over **25 MB stay on Colab** in `/content/outputs_big/<job>/` and are only listed in `status.json`. Small files come back via git.
- Default timeout is **30 minutes** per job. For longer work, split it into resumable chunks that save progress to disk.
- `GITHUB_TOKEN` is **not** visible to jobs. Colab has internet, so `pip install` and model downloads happen *on Colab* (not yet tested; see `docs/VERIFIED.md`).
- Never rerun by deleting results. Submit a new job instead. Results are the history.
- Keep the repo clean: no big files, no secrets, no caches.

## Known facts about the Colab machine (verified 2026-12-16; may change per session)
Tesla T4 15360 MiB, driver 580.82.07 (CUDA 13.0), Python 3.13.18, torch 2.14.1+cu130, ffmpeg 6.1.1, 2 CPUs, 13.3 GB RAM, ~120 GB free disk. Free-tier sessions end after idle time or at most 12 hours. `/content` is wiped when the session ends.

## When something goes wrong
| Symptom | What to do |
|---|---|
| `status` not confirmed | Ask the user to run the Colab cell. Steps are in `docs/COLAB_SETUP.md`. |
| `wait` times out | Run `status`. A job may be long-running; read `docs/PROTOCOL.md`. If the worker is dead, the user must restart the cell. Pending jobs run automatically after restart. |
| Job state `error` | Read the traceback in the output, fix the script, submit a new job. |
| Job state `timeout` | Split the work into smaller chunks. |
| Colab session ended | `/content` is gone (models, caches). The user restarts the cell; jobs must re-download what they need. |

## Context about the user
- Uses the Claude **mobile app on the free plan**: no custom connectors, no browser or computer control, no scheduled tasks. This bridge is how GPU work happens.
- Plans to make **short videos (under a minute, anime style) for TikTok**. See `docs/VIDEO_NOTES.md` for what the free T4 can and cannot do.
- Likes casual, friendly, short replies that read well on a phone. Lead with the answer.
- Wants automation later (starting Colab without manual steps). Research is in `docs/AUTOMATION.md`.

## Keeping this repo useful
- If you verify something new (a model that works, a timing, a limit), add it to `docs/VERIFIED.md` and a dated line to `docs/LOG.md`.
- If you change `worker.py` or the protocol, update `docs/PROTOCOL.md` and this file. The worker only picks up changes when the user restarts the cell.
- Commit messages end with `Co-Authored-By: Claude <noreply@anthropic.com>`.
- Keep this file short enough to read in one go; put detail in `docs/`.

## Map
- `README.md` human overview | `docs/COLAB_SETUP.md` steps for the user | `docs/PROTOCOL.md` exact job/result format
- `docs/VERIFIED.md` what is confirmed vs untested | `docs/VIDEO_NOTES.md` video plan | `docs/AUTOMATION.md` auto-start research | `docs/LOG.md` history
- `worker.py` runs in Colab | `tools/bridge.py` your helper | `notebooks/claude_integration.ipynb` the notebook | `jobs/` and `results/` the mailbox
