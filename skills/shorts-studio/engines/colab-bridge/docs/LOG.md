# Log (newest last)

- 2026-12-16: Repo created. `worker.py` and test job `001_hello_gpu` pushed; first run confirmed T4, torch CUDA, ffmpeg.
- 2026-12-16: Four more test jobs (002-005): latency, GPU image, deliberate error, big file. All behaved as designed. Round trips 5.6-13.8 s.
- 2026-12-16: Researched automatic Colab start (`docs/AUTOMATION.md`) and T4 video limits (`docs/VIDEO_NOTES.md`).
- 2026-12-16: Turned the repo into a reusable project: `CLAUDE.md`, `docs/`, `tools/bridge.py`, `notebooks/claude_integration.ipynb`.
- 2026-12-16: `tools/bridge.py` verified with job 006 (status ALIVE; run submitted, picked up, and returned output plus a file; the job itself ran 2.4 s; total time not measured).
- 2026-12-16: Researched starting Colab from a GitHub Action (see docs/AUTOMATION.md follow-up). Not built.
2026-12-16 H1 run on Colab via bridge (job 008_h1_sparsity): lab/ project added, prereg gate, results in lab/NOTES.md. Torch 2.14 + matplotlib work on the worker; 20 tiny trainings = 131 s.
