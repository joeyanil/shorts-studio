# GPU.md: the Colab GPU is our render farm (read this before building any video)

Joey's rule (2026-12-16): **the chat sandbox only does the light work. Everything that turns the work into a video runs on his Colab GPU.**
The Tibeb intro was made this way (project `2026-12-16-tibeb-kss-intro`, Colab job 007: 450 frames at 3840x2160 drawn in 200 s, encoded with the T4's NVENC, 15 s file of 20 MB came back through git).

## 0. THE THREE PHASES (Joey's rule, 2026-12-17: the GPU is used once, in a clean order)

1. **Phase 1, in the chat, no GPU.** Claude finishes EVERYTHING that does not need the GPU: idea, script, voice, music, code, small test stills, sound checks. Whenever something would need the GPU to be sure (a model, Whisper, WebGL, NVENC, a long render), Claude does NOT touch the GPU. It writes the check into the queue: `python3 scripts/gpu/gpu_queue.py add PROJECT NAME --why "what this proves" (--file x.py | --lib t10_whisper_words) [--asset file]`. Ready-made checks are in `library/gpu-tests/`.
2. **Phase 2, ONE Colab session for all tests.** Only when Phase 1 is complete and the queue is written, Claude asks Joey ONCE: "Please run the Colab cell." Then `python3 scripts/gpu/gpu_session.py PROJECT` sends all queued tests in one job, reads the PASS/FAIL report, and Claude fixes any failure here in the chat and re-runs only the failed ones. The Colab cell stays on the whole time; Claude does not ask again.
3. **Phase 3, production, same session.** Only when every queued test is PROVEN, `gpu_session.py` continues into the real render (`gpu_run.py`). `pack_job.py` refuses to build the production job while any queued test is unproven (GATE: queued GPU tests are not all proven yet).

Never: use the GPU for production before the tests pass; ask Joey to start the cell while Phase 1 is unfinished; run tests one at a time across many sessions; assume a GPU-model idea works before a PASS is recorded in `notes/gpu_tests/status.json`. What can be tried on the GPU and has not been proven yet is in `docs/GPU-CANDIDATES.md`.

**How the GPU is reached: shorts-studio is its own mailbox (one repo).** The Colab notebook runs `engines/colab-bridge/worker.py`, which it fetches fresh from `main` every session, and watches the `gpu-mailbox` branch of THIS repo (orphan branch: only jobs, results, status, control; disposable). Claude talks to it with `python3 engines/colab-bridge/bridge.py` (`status`, `run`, `watch`, `fetch`, `cancel`, `gc`); the scripts in `scripts/gpu/` call it for you. When a GPU step is ready Claude says: "Please run the Colab notebook now." Joey does nothing else. **Live:** the worker checks the remote every 2-5 s, marks a job `running` at once, and pushes progress + the last log lines every ~8 s (`PROGRESS 42% text` lines or `gpu_progress.progress()`), so `bridge.py watch` shows real-time progress and only new log lines. Per-job timeout up to 3 h (`--timeout`), `cancel`, heartbeat with GPU load/VRAM/disk. Details: `engines/colab-bridge/README.md`. Joey's old experiment repo Colab-GPU is not used any more (he keeps it untouched; useful content was copied here). The whole loop (branch creation, worker started through the real Colab cell, live progress, error, timeout, cancel, gc, and the test-queue session) was run against a local stand-in git server only; the first run on the real Colab is pending, and Joey must paste the new cell once (`engines/colab-bridge/docs/COLAB_SETUP.md`; the SAME cell serves shorts-studio and his Colab-GPU repo, independently) with a token that can write to the repos.

## 0b. COLAB IS ALSO THE RAM, NOT ONLY THE GPU (Joey, 2026-12-19)

The chat sandbox is small: about 2 CPUs and 4-8 GB RAM, it changes from session to session (`sh scripts/probe.sh resources` shows it). A Colab runtime gives about 12.7 GB RAM and 2 CPUs. So **heavy generation goes to Colab even when no GPU is needed**: it is simply a bigger computer.

**Heavy = goes to Colab:** rendering or encoding video (all frames, motion blur, supersampling), Remotion, Blender, Whisper, Demucs, any AI model, big music or voice generation, anything that needs more than about 2 GB RAM or runs longer than about 2 minutes in the sandbox.
**Light = stays in the sandbox:** ideas, scripts, code, tiny stills, sound checks, reading results, saving to GitHub.

**Claude chooses the runtime and tells Joey in one sentence:**

| The job needs | Joey starts Colab with | Claude says |
|---|---|---|
| T4 only: AI models, NVENC encoding, GPU WebGL, Blender GPU | GPU runtime (T4) | "Please start the Colab notebook with the GPU runtime." |
| only RAM/CPU: html or three3d renders (x264 fallback), ffmpeg, Remotion, audio mixing | CPU-only runtime (no GPU, does not spend GPU quota) | "Please start the Colab notebook with the CPU-only runtime, no GPU needed." |
| both kinds in one session | GPU runtime (it runs CPU jobs too) | GPU wording |

How it is wired: the worker reports its runtime (`status/worker.json`: runtime, RAM, CPUs). A job marked GPU (`bridge.py submit/run --gpu`, recipe `"runtime": "gpu"`, queued test default) WAITS while the runtime has no GPU, the other jobs keep running. A job marked `--cpu` (recipe `"runtime": "cpu"`, `gpu_queue.py add ... --cpu`) runs on either runtime. Check with `sh scripts/gpu/gpu_connect.sh --need gpu|cpu`: exit 0 ok, 3 not running (ask Joey to run the notebook), 4 running but CPU-only while a GPU is needed (ask Joey to restart with the GPU runtime). To switch: Runtime > Change runtime type > T4 GPU or CPU, then run the cell again (the machine restarts, files on it are lost, the mailbox keeps everything). Recipe `runtime` default is `either`: use whatever is running, GPU preferred. CPU-only RAM on the free plan is expected to be about the same as the GPU runtime but has NOT been measured yet: the first CPU session records it (the worker prints and stores it).

## 1. Who does what

| Sandbox (light, seconds) | Colab T4 (heavy) |
|---|---|
| ideas, scripts, story, voice lines | drawing every frame (many sub-frames for motion blur, supersampling) |
| writing and fixing the code of the video (html page, three3d film, recipe) | h264 encoding with NVENC, upscaling, frame interpolation, any AI model |
| tiny stills (3 moments, quarter size) to check framing | final-quality renders in 1080x1920 (or 4K if asked) |
| sound: voice, music, mix, loudness check (CPU is fine) | GPU-only audio models once verified (singing, Whisper captions, song generation) |
| gates, checks, reading results, saving to GitHub | long jobs split into resumable chunks |

**Never render a full-length or full-quality video in the sandbox.** Stills and 1-second tests are fine. The sandbox RAM is small (see section 0b), so anything memory-heavy goes to Colab too, with or without a GPU.

## 2. The pipeline (five commands, the gate is built in)

```
projects/<p>/visuals/gpu_recipe.json     <- what to render (copy a template from library/gpu-recipes/)
projects/<p>/visuals/video.html (kind html)  or  <film>.js (kind three3d)
```
1. **Build + test lightly** in the sandbox (stills with `render_farm.cjs --stills` or the html page via Playwright, `analyze.py` for sound).
2. `python3 skills/shorts-studio/scripts/gpu/preflight_gpu.py projects/<p>` : THE GATE. Checks files, syntax, the render contract, three small stills at 3 moments (must differ: not frozen), audio length/loudness/peak. Writes `notes/preflight/contact.jpg`.
3. **Look at that contact sheet with Read**, then `preflight_gpu.py projects/<p> --confirm-looked "<one real sentence: what you saw>"`. Without this the job cannot be built.
4. Ask Joey to start the Colab cell (only now, not before). `export GITHUB_TOKEN=...` (env only), then `python3 skills/shorts-studio/scripts/gpu/gpu_run.py projects/<p>`. It packs the job, checks the worker, submits, waits, re-submits while the job says PARTIAL, fetches and verifies.
5. `gpu_fetch.py` (called by gpu_run) re-joins parts, checks size/fps/length/audio/loudness/black frames/frozen picture, writes `renders/<name>-<job>.mp4`, `-contact.jpg`, `-qa.txt` and `notes/render-<job>.json`. **Read the contact sheet**, report the numbers, tell Joey what to judge by eye and ear. Then `save_project.sh`.

If something fails: read the traceback in the output, fix in the sandbox, run preflight again (the gate re-opens on any change), submit again as a new job. Never delete results to re-run.

## 3. Recipe (kinds and fields)
`library/gpu-recipes/html.recipe.json` and `three3d.recipe.json`. Fields: `name`, `kind` (`html` or `three3d`), `w`,`h` (even numbers), `fps`, `duration` (must equal the film/page length), `runtime` (`cpu`, `gpu` or `either`, default `either`, see section 0b), `audio` (final mix .m4a/.wav, -14 LUFS), optional `captions` (an .ass file made by `scripts/captions.py`, burned in at the end; or draw captions inside the page/film), `quality`, optional `sub`, `ss`, `shutter`, `bitrate`, `workers`, `files` (extra files, paths relative to `visuals/`; for three3d they land inside `engine/`, e.g. `film/words.json`), `fast` (three3d draft), `budget_seconds`.
- **html** (the Tibeb way): one page that defines `seek(t)` and draws exactly the picture for second `t`. Template with rules: `library/gpu-recipes/html-seek-template.html`.
- **three3d**: our 3D character engine. The project's film file goes in `visuals/<film>.js`; the engine is packed from `engines/three3d/engine` (6 MB). Colab installs node deps itself.

## 4. Quality tiers (what they mean, see `docs/QUALITY-AND-CAMERA.md` for camera and motion craft)
| tier | sub-frames (motion blur) | supersampling | bitrate | use |
|---|---|---|---|---|
| draft | 1 | 1x | 8M | checking timing on Colab, not for posting |
| **standard** (default) | 4, 180-degree shutter | 1x | 14M | what we post |
| premium | 8 | 2x (drawn at double size, downscaled) | 20M | hero shots, 15 s pieces, when Joey wants the best |
Cost rule of thumb from the one measured run: html page at 3840x2160 = about 0.44 s per drawn frame on Colab's 2 CPUs. A 1080x1920 frame is a quarter of those pixels, so about 0.1 s per drawn frame for a similar page; draws = frames x sub-frames x (ss x ss). A 30 s standard video is about 3600 draws: roughly 6 minutes. These are estimates: measure with the first real job and write the number into section 7. A job stops itself before the worker's 30 minute limit and says `RESULT: PARTIAL`; `gpu_run.py` re-submits and finished frames are kept (while the Colab session lives).

## 5. Rules for Claude
1. Heavy = Colab. Light = sandbox. If unsure, it is heavy.
2. Never claim the video looks or sounds good: we cannot watch or hear. Report measurements, show the contact sheet, say what Joey must judge.
3. Ask for the Colab cell only at step 4. If the worker is not alive, nothing is lost: wait for Joey, then run `gpu_run.py` again.
4. Colab keeps nothing: the repo (project folder) is the memory. Everything needed to re-render lives in `projects/<p>/` (recipe, page/film, audio). Commit after the gate passes and after the final render.
5. Token only in an environment variable. Never in a file, remote URL, commit or job (the worker removes it from jobs anyway).
6. The mailbox is a branch of shorts-studio (private repo): jobs and results are readable by anyone who can read it.
7. The mailbox branch grows with every result. After fetching what you need into the project, run `python3 engines/colab-bridge/bridge.py gc --yes` (squashes the branch to one commit; main is never touched).

## 6. Ideas that need a GPU but are NOT verified yet (test each with one tiny job first, then record it in section 7)
- `gpu_bench_job.py` (one job, 2-4 min): does headless Chrome use the T4 for WebGL, does NVENC work, can Colab reach Hugging Face. Run it first in the next Colab session.
- Whisper captions (word timing from a real recording), singing voice, ACE-Step songs, a listening model that describes audio, RIFE frame interpolation (30 to 60 fps), Real-ESRGAN upscaling, AnimateDiff / Wan video clips (480p, 5 s, see Colab-GPU `docs/VIDEO_NOTES.md`). All need Hugging Face or similar from Colab.
- Free Colab can disconnect (idle, 12 h cap, quota). Jobs must be resumable; do not promise a time.

## 7. Verified on Colab (add dated lines; this is the real record)
- 2026-12-16 (job 007, Tibeb intro, kind html): Playwright + Chromium installed inside the job (Colab has internet), 450 frames 3840x2160 drawn on 2 CPU workers in 200 s, `h264_nvenc` encode worked, whole job 285.7 s, 15.000 s / 20.3 MB mp4 returned via git.
- 2026-12-16 (`engines/colab-bridge/docs/VERIFIED.md`): T4 15 GB, driver 580, torch 2.14 CUDA works, ffmpeg 6.1.1, 2 CPUs, 13 GB RAM, 120 GB disk, push-to-result 6-14 s, files over 25 MB stay on Colab (that is why our jobs split big videos into 22 MB parts).
- NOT yet run on Colab: this repo's `colab_render_template.py` (tested here with `LOCAL=1`: html kind with motion blur, split + re-join + checksum, partial/resume, three3d kind, ffmpeg fallback), the `three3d` kind with `GPU=1`, `gpu_bench_job.py`.

- 2026-12-17 (earlier sessions' jobs, see `engines/colab-bridge/examples/past-jobs/INDEX.md`): **Blender runs on the T4** (jobs 022-030: apt-get installs libs inside a job, Blender renders the Tibi mascot, 90-frame loop in 784 s); apt-get works (Ubuntu 24.04, Python 3.13); a 1080p video was rendered in 6 jobs of ~4-6 min and joined in a final job; jobs up to ~14 min ran fine within the 30 min limit; Hugging Face downloads (Depth-Anything-V2-Small, Swin2SR) work.

## 8. Files
`scripts/gpu/gpu_queue.py` (queue/bundle/record/status) · `gpu_session.py` (the one-session flow) · `gpu_testbundle_template.py` (runs the tests on Colab) · `library/gpu-tests/` (ready checks) · `engines/colab-bridge/` (worker, bridge, setup docs).

`scripts/gpu/`: `gpu_lib.py` (shared), `preflight_gpu.py` (gate), `pack_job.py`, `colab_render_template.py` (runs on Colab), `gpu_connect.sh`, `gpu_run.py`, `gpu_fetch.py`, `gpu_bench_job.py`. `library/gpu-recipes/`: templates. Bridge docs (Joey's repo): `CLAUDE.md`, `docs/PROTOCOL.md`, `docs/VERIFIED.md`.
