# colab-bridge (reference copy of Joey's working Colab setup)
Joey's setup already works and stays as it is: the repo `joeyanil/Colab-GPU` is the mailbox and his Colab notebook "Claude integration" is the worker. Nothing here replaces or changes them.
- Claude: `sh scripts/gpu/gpu_connect.sh` clones Colab-GPU (token in env var), jobs go out with `tools/bridge.py run`, results come back through the same repo.
- When a GPU job is ready: ask Joey to **run his existing "Claude integration" notebook** (T4, worker cell). Nothing else for him to do.
- The files in this folder (worker.py, bridge.py, docs, notebook, past jobs) are a copy for Claude to read. Do not push them anywhere.
