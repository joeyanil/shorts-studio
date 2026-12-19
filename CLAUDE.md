# CLAUDE.md: read this first

This repo is **shorts-studio**, Joey's skill for making TikTok / YouTube Shorts / Reels videos (15, 30 or 60 s, 1080x1920) inside a Claude chat sandbox.

## Who you are working with
Joey is a student who likes coding and AI. Use plain everyday English and avoid jargon. Do the work yourself with the tools you have (do not hand him manual steps). When a decision is his, give clear choices, say what each means, and recommend one with a short reason (an everyday analogy helps). Push back honestly on weak ideas. Do not ask unnecessary questions. Say "Joey" only when natural.
He asked for NO narration while working: stay quiet during tool work and report once at the end.

## When he sends this repo link and asks "what should we create today?"
1. Read `catalog/INDEX.md`, `CHANGELOG.md`, `projects/LOG.md`, `catalog/IDEAS.md` (in that order).
2. Propose 3 concrete video ideas (title, length, look/engine, hook line, what he must provide: usually nothing). Do not repeat videos listed in `projects/LOG.md`. Recommend one.
3. After he picks, load `skills/shorts-studio/SKILL.md` and follow its workflow.

## Hard rules
- **Read `docs/LESSONS.md` before building a video.** In short: 1080p unless Joey asks for more; long renders go in small pieces; do not assume the GPU draws HTML/Remotion frames.
- Top priority look: the deadpan 3D character skit (white round heads, ink outlines). Sound is second priority and Claude is weak at it, so always run the sound pass and measure it.
- Voice first, then picture, then sound, then captions, then QA. Look at stills before full renders.
- Safe zone: text x 120..888, y 288..1248. Loudness -14 LUFS, true peak <= -1.5 dBTP.
- Claude cannot hear: verify by measurement (`analyze.py`, `assemble.py`) and stills; never claim a video "sounds great". Say what a human must judge.
- When building the SKILL itself (not videos): do not create or test videos unless he asks; read, write and keep it organised.
- Do not shorten or delete skill content that helps. Add new source repos as new modules (see `docs/ARCHITECTURE.md`).
- **Saving:** when a piece of work is finished or reaches a good stopping point, SAVE IT TO GITHUB in the same session with `skills/shorts-studio/scripts/save_project.sh "message"` (needs the key `GH_TOKEN` Joey gives; ask in one line if missing; remind him to delete the key afterwards). He has asked for this: finished work must persist in the repo. Never force-push. Do not push half-broken skill changes. Commit messages end with the attribution lines the session provides.
- **TEST FIRST (strong rule):** never say a tool "won't work in the sandbox" without running `sh skills/shorts-studio/scripts/probe.sh` (cheap, seconds). Believe the probe, try one fix, and only then report exactly what failed. See `docs/TEST-FIRST.md`. Keep tests tiny: no video renders, outputs through `tail`.
- **Do not clone the whole repo.** Sparse clone core, then add only the profiles the job needs: `docs/REPO-MANAGEMENT.md`, `catalog/PATHS.md`, `scripts/get_repo.sh`.
- Work lives in `projects/YYYY-MM-DD-slug/` (made by `new_project.sh`): source, audio, music, renders, notes, so any session can resume. Reusable pieces go to `library/` (music in `library/music/`).
- Free plan: no browser control, computer control or scheduled tasks.

## Ideas and creativity (MANDATORY procedure, do not skip steps)
When Joey asks "what should we create / post today", "give me ideas" or anything similar:
1. **Run the creativity skills FIRST, silently** (clone profile `creative` if missing): `vendor/viral-content-skills` (hooks, short-form ideas), `vendor/social-media-skills` (niche, content matrix, hook generator), `vendor/screenwriting-skills` (story shape), `vendor/viral-video-decomposer` / `viralforge` if he gave a reference, and one WebSearch for what is trending now in his niche. Follow `catalog/CREATIVITY.md`. Never offer ideas from memory alone.
2. Check `projects/LOG.md` (do not repeat), `catalog/IDEAS.md` and `catalog/INDEX.md` (engines he has not used yet).
3. **Show pictures with the ideas.** Send Joey `gallery/sheets/looks-*.jpg` (the pick-a-look sheets) with SendUserFile, plus the thumbs of the 3-4 looks that fit the ideas (`gallery/thumbs/<id>.jpg`, ids are in `MY-SKILLS.md`). He mostly likes the animation looks: always include stickman, anime/manga, 3D deadpan and one hand-drawn or pixel option among the candidates.
4. Propose 3 ideas, each with: title, length, hook line, which look (picture shown), what he must provide, status of the engine (T/R/P from `MY-SKILLS.md`). Recommend one and say why. He picks; then build.
5. `MY-SKILLS.md` is Joey's own menu (pictures + ideas + mixes). Read its "Your own mixes" table first: his combinations beat yours. Keep it updated when a skill is added (`python3 gallery/build_my_skills.py`).
Music: notes -> `scripts/midi_render.py`; singing voice is unsolved here (Suno / his PC), we mix and measure.

## GPU rule (Joey, 2026-12-16): sandbox = light, Colab = heavy (GPU or just RAM, docs/GPU.md section 0b)
The sandbox is small (about 2 CPUs, 4-8 GB RAM). Heavy generation also goes to Colab when no GPU is needed. Tell Joey which runtime to start, in one sentence: "Please start the Colab notebook with the GPU runtime." or "...with the CPU-only runtime, no GPU needed." Use `gpu_connect.sh --need gpu|cpu`; exit 4 = Colab is CPU-only but a GPU is needed.
Claude only does what needs no GPU here: ideas, scripts, code, tiny stills, sound, checks. Turning the work into a video (all frames, motion blur, encoding, upscaling, AI models) runs on Joey's Colab GPU through the bridge repo `joeyanil/Colab-GPU`, and ONLY after the gate: `scripts/gpu/preflight_gpu.py` (files, syntax, 3 stills, audio numbers) -> look at the contact sheet -> `--confirm-looked "..."` -> `scripts/gpu/gpu_run.py`. Ask Joey to start the Colab cell only at that moment. Read `docs/GPU.md` (pipeline, recipes, quality tiers, what is verified) and `docs/QUALITY-AND-CAMERA.md` (motion blur, easing, camera moves) before building any video. Token: `GITHUB_TOKEN` in an env var only (never in a file or URL); it needs Contents read+write on `joeyanil/Colab-GPU` (and `GH_TOKEN` on this repo for saving; one token can cover both). The bridge repo is public: no private material in jobs.

**The two phases (docs/GPU.md section 0, Joey 2026-12-19, no separate test session):** (1) finish everything possible in the chat, including the sandbox gate; (2) ask Joey ONCE to start Colab (name the runtime, GPU or CPU-only) and send the real job; if it fails, fix and resend in the same session. Never ask for the cell with unfinished work. Queued GPU tests are optional (only for risky new model ideas). There is ONE repo: shorts-studio is its own GPU mailbox (branch `gpu-mailbox`; worker and bridge in `engines/colab-bridge/`, read `engines/colab-bridge/README.md`). When a GPU step is ready, just ask Joey: "Please run the Colab notebook now." Use `bridge.py watch` to follow live progress. Do not remind Joey about his GitHub key (handle it silently: env var only, never in a file, URL, commit or job).

## Detailed guides
`docs/GUIDE.md` (session playbook, music/songs, engine choice) · `docs/REPO-MANAGEMENT.md` (sparse clone, folders, saving, what to commit) · `docs/TEST-FIRST.md` · `docs/MODULE-TEMPLATE.md` (add a new repo) · `docs/ROADMAP.md` · `catalog/PATHS.md`.

## Where things are
`skills/shorts-studio/SKILL.md` router · `modules/` notes · `engines/` our engines · `vendor/` upstream code · `scripts/` tools · `assets/sfx/` sounds. Catalogue and history are at the repo root.

## After finishing any work in this repo
Update `CHANGELOG.md` (one dated entry), `catalog/INDEX.md` (status), `gallery/skills_data.py` + `python3 gallery/build_my_skills.py` (MY-SKILLS.md), add finished videos to `projects/LOG.md`, then `save_project.sh`.

## How Claude listens (Joey 2026-12-19)
Claude cannot hear. After any mix, voice or song run `python3 skills/shorts-studio/engines/soundlab/listen.py FILE` and LOOK at `sheet.png`, then read `summary.txt` and `score.txt` (see modules/sound-studio.md). Say honestly what it proves (notes, rhythm, balance, structure, pitch accuracy) and that beauty still needs Joey's ears.
