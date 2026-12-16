# Colab-GPU: a free Colab GPU for Claude, through GitHub

Claude's sandbox cannot connect to Google Colab directly. This repo works around that with a **GitHub mailbox**:

```
Claude --writes jobs/ --> this repo <-- polls every 10 s -- Colab notebook "Claude integration" (free T4)
Claude <-- reads results/ -- this repo <-- pushes results -- worker.py runs each job
```

Round trip is about 6-14 seconds. Tested: GPU work, error reporting, file return, big-file handling.

## Use it in a new Claude chat
1. Start the Colab notebook (see [docs/COLAB_SETUP.md](docs/COLAB_SETUP.md)); leave the cell running.
2. In a new chat, send:
   > Use my Colab GPU bridge. Repo: https://github.com/joeyanil/Colab-GPU (read CLAUDE.md first). Token: `<your fine-grained token>`
3. Claude reads [CLAUDE.md](CLAUDE.md), checks the worker, and gets to work. The only thing it should need to ask is whether the cell is running.

## Safety
- **Keep this repo private.** The worker runs any script that lands in `jobs/`, and results/logs are visible to anyone who can read the repo.
- Use a fine-grained token limited to this repo (Contents: Read and write). Store it in Colab Secrets as `GITHUB_TOKEN`; never commit it.
- Revoke and recreate the token if you pasted it somewhere you shouldn't have.

## Layout
| Path | What |
|---|---|
| `CLAUDE.md` | Instructions for any Claude session. Start here. |
| `worker.py` | Runs in Colab; polls, runs jobs, pushes results |
| `tools/bridge.py` | Claude's helper: status, run, wait, stop |
| `notebooks/claude_integration.ipynb` | The Colab notebook |
| `jobs/` | Scripts for the GPU, one per job (`NNN_name.py`) |
| `results/<job>/` | `output.txt`, `status.json`, `files/` |
| `status/worker.json` | Worker online/stopped + last heartbeat |
| `control/STOP` | Create this file to stop the worker |
| `docs/` | Setup, protocol, verified facts, video notes, automation research, log |

## Docs
[COLAB_SETUP](docs/COLAB_SETUP.md) | [PROTOCOL](docs/PROTOCOL.md) | [VERIFIED](docs/VERIFIED.md) | [VIDEO_NOTES](docs/VIDEO_NOTES.md) | [AUTOMATION](docs/AUTOMATION.md) | [LOG](docs/LOG.md)
