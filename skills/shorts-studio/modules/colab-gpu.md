# MODULE: colab-gpu (the render farm: Joey's free Colab T4 reached through the gpu-mailbox branch of shorts-studio itself, live progress, one repo)

## PURPOSE
Everything that needs real compute: drawing all frames with motion blur and supersampling, NVENC encoding, upscaling, frame interpolation, AI models (singing, Whisper, song generation: unverified). The sandbox stays light.

## WHEN TO USE
Every finished video (rule from Joey, 2026-12-16). Not for ideas, code, stills, sound mixing, checks.

## SETUP
1. Joey runs the Colab worker notebook (`engines/colab-bridge/docs/COLAB_SETUP.md`) only when Claude says the GPU step is ready.
2. `export GITHUB_TOKEN=<token with Contents read+write on joeyanil/shorts-studio>` (env var only).
3. `sh skills/shorts-studio/scripts/gpu/gpu_connect.sh` (exit 0 = alive, 3 = ask Joey to run the cell, 2 = no token).

## RECIPES
- Full flow: `docs/GPU.md` section 2 (preflight gate, look, confirm, gpu_run, fetch). Recipes: `library/gpu-recipes/`. Craft: `docs/QUALITY-AND-CAMERA.md`.
- First thing in a new Colab session, once: submit `scripts/gpu/gpu_bench_job.py` through `python3 engines/colab-bridge/bridge.py run` in the mailbox clone and write its answers into `docs/GPU.md` section 7 (GPU WebGL in headless Chrome, NVENC, Hugging Face / npm / PyPI reach, node).
- Tibeb intro (kind html) is the reference run: `projects/2026-12-16-tibeb-kss-intro/visuals/mkjob.py` is the one-off ancestor of `pack_job.py`.

## GOTCHAS
- Worker timeout 30 min per job: the template stops at 23 min (`budget_seconds`) and prints `RESULT: PARTIAL`; resubmit continues (frames kept while the session lives, gone when Colab resets).
- Files over 25 MB never reach git: videos over 24 MB are split into 22 MB parts with a sha256 and re-joined by `gpu_fetch.py`.
- `w` and `h` must be even (h264). `duration` must equal the page/film length. The html page must be deterministic (`seek(t)` only).
- `GPU=1` for three3d on Colab is untested: if the render fails with a WebGL error, set env `GPU=0` (software WebGL, slower, same picture) in the recipe-run and note it in GPU.md.
- The bridge repo is public. No private material. Results accumulate in git history.
- Token: env var only, never in a file, URL, commit or job.

## SKIPPED
Starting Colab automatically (research in `engines/colab-bridge/docs/AUTOMATION.md`, not built). Google Drive for outputs over 25 MB (untested; we split instead).

## CREDIT
Mailbox = branch `gpu-mailbox` of shorts-studio; worker + bridge in `engines/colab-bridge/` (README there). Old Colab-GPU repo retired by Joey (kept untouched); its useful content was copied into shorts-studio.


## Three phases + self-contained bridge (2026-12-17)
No mandatory test session (Joey 2026-12-19): finish in the chat, ask Joey ONCE for the Colab cell (GPU or CPU-only runtime), send the real job with `gpu_run.py`, fix and resend on failure. The queue tools are optional for risky new model ideas. Worker/bridge/docs are vendored in `engines/colab-bridge/`; ready tests in `library/gpu-tests/`; candidates in `docs/GPU-CANDIDATES.md`. See docs/GPU.md section 0.

**Runtime choice (2026-12-19):** Colab is also used for RAM-heavy work without a GPU (the chat sandbox has only ~2 CPUs and 4-8 GB RAM). Claude asks Joey for "the GPU runtime" or "the CPU-only runtime, no GPU needed"; `bridge.py submit/run --gpu|--cpu`, `status --need gpu|cpu` (exit 4 = CPU-only but GPU needed), worker.json reports runtime and RAM. GPU jobs wait on a CPU runtime. Details: docs/GPU.md section 0b. Switching: Runtime > Change runtime type, then run the cell again.
