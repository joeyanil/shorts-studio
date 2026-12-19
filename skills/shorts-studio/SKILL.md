---
name: shorts-studio
description: Make finished 15 s / 30 s / 60 s vertical (1080x1920) videos for TikTok, YouTube Shorts and Reels with the light work (ideas, code, tests, sound) in the chat sandbox and the heavy rendering on Joey's Colab T4 GPU, with real voice-over, music, sound effects, captions and a measured loudness master. Covers the viral deadpan 3D-character skit look (white-head ink-outline characters), 2D cartoon stories, painted storybook animation, kinetic typography and motion-graphics films, product/app promos, talking-head edits, long-video-to-shorts clipping, anime impact effects, pixel-art effects, lyric/music videos, colour grading and video teardown. Use this skill whenever Joey (or anyone) asks what to make for TikTok/Shorts/Reels, wants any short video, animation, motion graphics, cartoon, 3D skit, kinetic text, lyric video, promo, edit, captions, sound design, soundtrack, voice-over or SFX, or wants to recreate or analyse a viral video, even if they never say "skill" or name a tool. Start here, because it picks the right engine and module, runs the workflow, and delivers the mp4.
---

# shorts-studio

One skill, many engines. **Light work runs in the chat sandbox (no GPU), heavy work runs on Joey's Colab T4 GPU** (`docs/GPU.md`): headless Chrome + three.js/HTML engines for pictures, a numpy sound lab for voice/music/SFX, ffmpeg for delivery.

> **RENDER RULE (two phases: finish everything in chat incl. the sandbox gate, then ask for the Colab cell ONCE and send the real job, fix and resend on failure: docs/GPU.md section 0) (Joey, 2026-12-16):** in the sandbox you write code, run checks, make tiny stills and mix sound. Turning the work into a video (every frame, motion blur, encoding, upscaling, AI models) is sent to the Colab GPU only AFTER the gate passes: `scripts/gpu/preflight_gpu.py` -> look at the contact sheet -> `--confirm-looked` -> `scripts/gpu/gpu_run.py`. Quality, motion and camera craft: `docs/QUALITY-AND-CAMERA.md`. Wherever a step below says "render" or "full render", read it as "send to Colab". This file is the ROUTER: it tells you which module to read and what order to work in. Depth lives in `modules/` (one note per source repo/method), `engines/` (our own runnable engines), `vendor/` (full upstream repos' code), `scripts/` and `assets/`.

If this skill sits in a GitHub repo, `CLAUDE.md`, `README.md`, `CHANGELOG.md` and `catalog/INDEX.md` at the repo root describe history and what exists; read them to suggest ideas (see "When asked what to make").

## 0. First 60 seconds of any session

0. **Get only what you need.** If the repo is not on disk, sparse-clone core and add profiles for the chosen route (`sh scripts/get_repo.sh three3d sound`; see `docs/REPO-MANAGEMENT.md`, `catalog/PATHS.md`). Never clone all 120 MB unless a job needs it.
0b. **TEST FIRST.** Never say a tool will not work in the sandbox before running `sh scripts/probe.sh` (seconds, tiny output). Believe it; try one fix; then report exactly what failed (`docs/TEST-FIRST.md`).
0b2. **GPU (shorts-studio is its own mailbox: engines/colab-bridge, branch gpu-mailbox).** Read `docs/GPU.md` once per session before building a video. Ask Joey for the Colab cell ONCE, only after the chat work is finished and GPU checks are queued (section 0 of docs/GPU.md). Needs `GITHUB_TOKEN` (Contents read+write on `joeyanil/Colab-GPU`) in the environment.
0c. **Start a project folder** for any video or song: `sh scripts/new_project.sh <slug> <look>` -> `projects/YYYY-MM-DD-slug/` (source, audio, music, renders, notes). **Save finished work to GitHub** with `sh scripts/save_project.sh "message"` (needs `GH_TOKEN`, the key Joey gives; ask once if missing). Reusable pieces go to `library/` (music in `library/music/`).
1. `bash scripts/setup.sh` (installs Kokoro voice + python packages; ~1-2 min) then `python3 scripts/doctor.py`. Fix what it reports.
2. Environment for engines (set per shell): `CHROME_PATH=/usr/bin/google-chrome`, `CHROME_BIN=/usr/bin/google-chrome REMOTION_GL=swangle` (Remotion), `PLAYWRIGHT_CHROME=/usr/bin/google-chrome LEMO_ANGLE=swiftshader` (lemo), `LEMO_OLD_FFMPEG=1`.
3. Work inside the project folder (scratch frames in its `frames/`), never edit upload originals; install node engines only for the engine you pick: `bash scripts/setup.sh --only <name>`.
4. Sandbox facts: Linux 2 CPUs, ~6 GB RAM, no GPU, ffmpeg 6.1, Node 22, Python 3.13. Reachable: GitHub releases/clone, npm, PyPI, crates.io. Blocked: Hugging Face (so no Whisper), github.com/google/fonts, YouTube/TikTok/IG downloads, most CDNs and Google Fonts, apt. Fonts: `sh vendor/lemo-opuscar/tools/fonts_npm.sh <dir> <fontsource-id>:<weight>`.

## When asked "what should we create today?"

Do this before building anything (full procedure in `CLAUDE.md` "Ideas and creativity"):
1. Read `catalog/INDEX.md`, `CHANGELOG.md`, `projects/LOG.md`, `catalog/IDEAS.md` and Joey's `MY-SKILLS.md` ("Your own mixes").
2. **Run the creativity skills first** (`vendor/viral-content-skills`, `social-media-skills`, `screenwriting-skills`, decomposer if he gave a reference, one WebSearch for trends), per `catalog/CREATIVITY.md`. No ideas from memory alone.
3. **Send pictures with SendUserFile**: `gallery/sheets/looks-*.jpg` plus thumbs of the candidate looks (stickman, anime/manga, 3D deadpan and one drawn or pixel option at least) so Joey can choose a look alongside the idea.
4. Offer 3 concrete options: one-line pitch, length (15/30/60 s), look (picture shown), engine status (T/R/P), what Joey provides. Recommend one and say why. Avoid repeating `projects/LOG.md`.
5. Ask only what truly changes the build. Then go.

## 1. Pick the look (router)

| Goal / look | Engine or module | Read first |
|---|---|---|
| **Deadpan 3D character skit** (white round heads, ink outlines, office/home sets, voice + captions). Joey's top priority | `engines/three3d` | `modules/three3d-shorts.md`, `engines/three3d/FILM-API.md` |
| 3D acting from real motion (webcam mocap on his PC) | `scripts/mocap_to_film.py` + three3d | `modules/freemocap.md` |
| Flat 2D cartoon story with voice, 6 looks (toon, comic, anime, manga, paper, painted) | `vendor/cartoon-shorts` | `modules/cartoon-shorts.md` |
| Painted storybook 2D characters (hand-painted, wobbly ink, 31 emotions) | `vendor/claude-animation-base` | `modules/painted-2d-claude-animation-base.md` |
| Characters in a painted 3D world, flying camera, lens blur (heavier, Remotion) | `vendor/claude-animated-shorts` | `modules/claude-animated-shorts.md`, `modules/style-short.md` |
| 99 ready film styles + director method + real instrument sound | `vendor/lemo-opuscar` | `modules/lemo-opuscar.md` |
| Kinetic typography, lyric/music video, beat-synced word films (true 9:16) | `vendor/scenario-skills` (kinetic-music-video / kinetic-film) | `modules/scenario-skills.md` |
| Motion-graphics films: launch teaser, product/app promo, UI demo, cards, counters, charts | `vendor/hyperframes`, `vendor/motionmaxxing`, `vendor/onetake` | `modules/hyperframes.md`, `modules/motionmaxxing.md`, `modules/onetake.md`, `modules/motion-graphics-pdf.md` |
| Chat-story / text-message video, explainers, b-roll, retention craft | `vendor/iart-motion-skills/packs/*` | `modules/iart-motion-skills.md` |
| Motion feel (squash, anticipation, stagger, easing numbers) | any engine | `modules/lottie-motion-design.md`, `vendor/friction-reference/easings.js`, `modules/theatre.md` |
| Anime impact/effects overlays; pixel-art effects/retro looks | `vendor/sakuga-vfx`, `vendor/pixelfx` | `modules/sakuga-vfx.md`, `modules/pixelfx.md` |
| Talking-head phone video edit (takes, captions, sfx vs voice, b-roll) | `vendor/ghost-editor` | `modules/ghost-editor.md` |
| Long video (podcast/stream) to 15-55 s vertical clips with hook + captions | `vendor/claude-shorts` | `modules/claude-shorts-clipper.md` |
| **Render / encode / upscale any finished video, quality + camera motion** | `scripts/gpu/*` on Joey's Colab T4 | `modules/colab-gpu.md`, `docs/GPU.md`, `docs/QUALITY-AND-CAMERA.md` |
| Any edit/delivery job: cut, join, reframe 9:16, speed ramp, LUT, denoise, stabilise, loudness | ffmpeg toolkit | `modules/ffmpeg-skill.md` |
| Teardown/recreate a viral video (cuts, camera, palette, loudness, captions) | `vendor/reverse-video`, `vendor/style-short` | `modules/reverse-video.md`, `modules/style-short.md` |
| Tracking-box "AI thinking" HUD micro-videos | `vendor/ff-tracking` | `modules/ff-tracking.md` |
| Colour grade / film look / loops / text cards | scenario-skills (color-grade, motion-loops, text-overlay) | `modules/scenario-skills.md` |
| **Hand-drawn / illustrated look** (32 styles: crayon, chalk, watercolour, woodcut, risograph; picture draws itself; storybook) | `vendor/anidoodle` (tested), `vendor/claude-drawing-skill` (83 painted styles, tested), `vendor/huashu-art-motion`, `vendor/handdraw-skill`, `vendor/line-art-animation` | `modules/anidoodle.md`, `modules/claude-drawing-skill.md`, `modules/huashu-art-motion.md` |
| Whiteboard / chalk-talk / stickman explainers | `vendor/khan-explainer`, `vendor/handdraw-skill`, `vendor/stickman-video-director`, `vendor/stick-figure-shorts` | `modules/khan-explainer.md`, `modules/stickman-video-director.md` |
| Pixel-art video and sprites | `vendor/pixel-art-studio` (tested), `vendor/codixel` (tested), rules in `vendor/pixel-art-engine-skill` | `modules/pixel-art-studio.md`, `modules/codixel.md`, `modules/pixel-art-engine-skill.md` |
| Maths / algorithm / physics animation (3Blue1Brown style) | Manim Community (`sh scripts/setup_manim.sh`, tested) | `modules/manim-community.md`, `modules/manim-skill.md` |
| Cut-paper reels, faceless explainers, niche shorts pipelines | `vendor/papercut-explainer`, `vendor/paper-reel`, `vendor/claude-faceless-shorts-creator`, `vendor/explainroo` | `modules/papercut-explainer.md`, `modules/claude-faceless-shorts-creator.md` |
| Remotion work (any React video route) | `vendor/remotion-skills` | `modules/remotion-skills.md` |
| **MUSIC: write notes, hear real instruments, make a backing track** | `scripts/midi_render.py` (tested), `vendor/music-gen-skill`, `vendor/claude-skills-base` (electronic renderer, tested) | `modules/music-gen-skill.md`, `modules/claude-skills-base.md`, `modules/sound-studio.md` |
| Music thinking: chords, melody, structure, lyrics, hooks, prompts for Suno etc., mix feedback | `vendor/music-skills`, `vendor/claude-ai-music-skills` | `modules/music-skills-vocaler.md`, `modules/claude-ai-music-skills.md` |
| Music videos / lyric videos / painted MV | `vendor/lyric-mv-kit`, `vendor/paint-mv-skills`, `vendor/claude-mv-skill`, `vendor/wish-motion-skills`, `vendor/dancing-notes` | `modules/lyric-mv-kit.md`, `modules/paint-mv-skills.md` |
| **IDEAS / CREATIVITY / SOCIAL (what to post, hooks, scripts, niche, strategy)** | `vendor/viral-content-skills`, `vendor/social-media-skills`, `vendor/screenwriting-skills`, `vendor/make-the-film`, `vendor/anthropic-creative-skills` | `catalog/CREATIVITY.md`, `modules/viral-content-skills.md`, `modules/social-media-skills.md` |
| Reverse-engineer a viral video into reusable structure | `vendor/viral-video-decomposer`, `vendor/viralforge`, `vendor/video-agent-skills` | `modules/viral-video-decomposer.md`, `modules/viralforge.md` |
| Sound for anything: voice, music, SFX, mix, analysis | `engines/soundlab`, `assets/sfx` | `modules/sound-studio.md` |
| Motion-vector flipbook sprites for effects | `vendor/motionframe` | `modules/motionframe.md` |
| Only on Joey's own PC/GPU (documented, not runnable here) | Friction app, FreeMoCap, MotionClone | `modules/friction.md`, `modules/freemocap.md`, `modules/motionclone.md` |

If two looks fit, pick the lighter one (render time matters: 3D software GL is slow; HTML/canvas/SVG engines are fast).

## 2. The workflow (every video)

1. **Brief** (one line): topic, length, look, where it will post. Default 1080x1920, 30 fps, H.264, AAC.
2. **Story/script** before pictures. Count words: ~4 words per second (15 s ~ 55 words, 30 s ~ 110, 60 s ~ 220; shorter for gags). Structure for retention: hook in the first 1-2 s (state the odd claim as a fact, or a visual shock), one idea per beat, a turn near 70%, a payoff, last line cut mid-sentence or a callback so it loops. Nothing important in the first 3 s except the hook. Details: `modules/three3d-shorts.md` (deadpan formula), `modules/iart-motion-skills.md` (retention craft).
3. **Voice first** (it fixes timing): `engines/soundlab/voice.py` (Kokoro) writes `voice.wav` + `voice.words.json` (word times). With a real recording ask for a transcript or SRT (no Whisper here) and run `scripts/srt_to_words.py`.
4. **Shot plan**: list beats with time, picture, sound event. Every beat has a size, angle and a motivated move; 2-3.5 s per shot in skits; a cut or change every 1-3 s in 15-30 s shorts.
5. **Build the pictures in the chosen engine**. Draft small and cheap (540x960, `--fast`), LOOK at 3 stills with Read (framing, safe zone, faces, contrast). Write `visuals/gpu_recipe.json` (`library/gpu-recipes/`), run the gate (`scripts/gpu/preflight_gpu.py`), then send to Colab with `scripts/gpu/gpu_run.py` (resumable; `RESULT: PARTIAL` is re-submitted automatically). Do not render full-length video in the sandbox.
6. **Sound pass** (`modules/sound-studio.md`): music bed (style + drop on the turn), effects on every visible action (whoosh before, impact on, tick for UI), room tone, silence before the punch line. Mix with `soundlab.py mix` cue sheet; run `analyze.py` and look at its PNG.
7. **Captions**: `scripts/captions.py voice.words.json --out captions.ass` (pop style, 1-3 words, active word highlighted, bottom edge above y 1248).
8. **Assemble + QA**: the Colab job already encodes picture + audio (+ burned `.ass` captions) and `gpu_fetch.py` verifies the file (size, fps, length, loudness, black/frozen frames) and writes a contact sheet to Read. Sandbox-only fallback for engines that cannot go to Colab: `scripts/assemble.py --frames work/frames --audio work/audio.wav --captions work/captions.ass --out final.mp4` (checks picture/sound length within 40 ms, -14 LUFS +/- 1, true peak, size). For engines that output mp4 directly, mux the soundtrack with ffmpeg and run the same measurements.
9. **Deliver**: `SendUserFile` with the mp4, one line of context, what Claude could not judge (taste, laughs) and one next-step idea. Log it in `projects/LOG.md` if the repo has one.

## 3. Format specs

| | 15 s | 30 s | 60 s |
|---|---|---|---|
| Use | one gag/fact, loop | mini story or tip list | full story/explainer |
| Words | 40-55 | 90-115 | 190-230 |
| Cuts | 6-10 | 12-20 | 25-40 |
| Music | one loop, drop at 60-70% | intro + drop | two sections |
| Render cost (3D, software GL) | smallest | medium | long: plan background render |

Canvas 1080x1920 (9:16), 30 fps (60 fps only for kinetic type/motion-graphics engines), H.264 High, yuv420p, AAC 48 kHz 192k, `+faststart`, under 250 MB. Loudness -14 LUFS integrated, true peak <= -1.5 dBTP.

**Safe zone** (platform UI covers the rest): text x 120..888, y 288..1248; captions' bottom edge <= y 1248; faces x 90..990, y 260..1560; nothing important in the first 3 s except the hook; no text under the bottom 20%, nothing on the right 120 px (buttons).

## 4. Quality bar (what "good" means here)

- One look per video; consistent palette, font and motion language. Heads/faces the brightest thing in frame; frame luma around 100-130/255.
- Readable at phone size: captions at least ~5% of the height, high contrast, never covering faces.
- Every cut or move has a reason; no static shot longer than ~3.5 s in skits; whips and punch-ins are real moves, not fades.
- Sound matches picture within 3 frames; no clipping; voice always intelligible over music.
- No fabricated numbers: use the user's real figures or label examples as examples.
- Loop-friendly ending when possible.

## 5. Check the work (do not self-certify)

- Stills: view them (Read) at start, middle, end, and at every text card; check safe zone and typos.
- Measurements: `analyze.py` for audio, `assemble.py` verdict for the file, ffprobe for duration/size/codec; run `reverse-video`'s `measure.py` for cut rhythm when imitating a reference.
- State plainly what was measured and what only a human ear/eye can judge (humour, taste, voice emotion).

## 6. Honest limits (say these when relevant)

- Claude cannot hear or watch video: verification is by measurement + stills; Joey judges taste.
- No transcription of real recordings (Whisper blocked): need transcript/SRT, or use Kokoro voice with estimated word times (~60-80 ms accurate).
- No downloads from YouTube/TikTok/IG: Joey uploads reference files.
- No GPU: no diffusion/AI video (MotionClone), no heavy path tracing; 3D films render in software (budget minutes, use drafts).
- No ElevenLabs/Gemini/OpenAI image or video generation (the Scenario skills that need their cloud are skipped).
- Desktop-only tools (Friction, FreeMoCap GUI) run on Joey's own PC; we only consume their output.
- Joey is on a free plan: no browser/computer control or scheduled tasks; everything stays inside the sandbox.

## 7. Licences (tell Joey before shipping publicly)

Most code is MIT/Apache. Exceptions: `onetake` is PolyForm Noncommercial (ask before commercial use of its code); `motionframe`, `friction-reference` (GPL-3.0) and `freemocap-reference` (AGPL) stay in their own folders with their LICENSE files; lemo-opuscar docs are CC BY-NC with an explicit permission to make your own films. Audio: all bundled SFX are CC0 or credited in `assets/sfx/LICENSES.md`; sampler piano (CC BY 3.0) and drum_kit (CC BY 4.0) need a credit line in the post description. Kenney/KayKit props are CC0.

## 8. Map of the folders

```
SKILL.md              this router
modules/              one note per source repo / method: PURPOSE, WHEN, RECIPES, KNOBS, GOTCHAS, SKIPPED, CREDIT (read the one you need)
engines/three3d/      our 3D character engine (three.js) + FILM-API.md + films/ + render_farm.cjs
engines/soundlab/     voice (Kokoro), music (8 styles), 60+ SFX, mixer, analyzer
vendor/<name>/        full upstream code + docs of each source repo (heavy media removed)
library/              reusable blocks: 18 character presets + sheet, prop catalogue, cue-sheet templates, story template, music/ (see library/INDEX.md)
scripts/gpu/          preflight_gpu.py (gate), pack_job.py, gpu_run.py, gpu_fetch.py, gpu_connect.sh, colab_render_template.py, gpu_bench_job.py (Colab GPU render pipeline, docs/GPU.md)
scripts/              setup.sh, doctor.py, probe.sh (test first), get_repo.sh (sparse clone), new_project.sh, save_project.sh, assemble.py, captions.py, srt_to_words.py, mocap_to_film.py
assets/sfx/           CC0 + credited sound effects with manifest
```

NOTE on `UPSTREAM-SKILL.md`: a skill may contain only one `SKILL.md`, so every upstream repo's own SKILL.md is stored as `vendor/<name>/.../UPSTREAM-SKILL.md`. Whenever a module says "SKILL.md" about a vendored repo, read that `UPSTREAM-SKILL.md`.

BEFORE making anything new (a character, prop, cue sheet, script), look in `library/INDEX.md`: reuse first, and add new good pieces there.

Rule of thumb for reading: SKILL.md (this) -> the module row from the router -> the engine's own SKILL.md/README under `vendor/<name>/` only for details you need. Our conventions (safe zone, loudness, caption position, voice first) override any upstream default.

**Runtime choice (2026-12-19):** Colab is also used for RAM-heavy work without a GPU (the chat sandbox has only ~2 CPUs and 4-8 GB RAM). Claude asks Joey for "the GPU runtime" or "the CPU-only runtime, no GPU needed"; `bridge.py submit/run --gpu|--cpu`, `status --need gpu|cpu` (exit 4 = CPU-only but GPU needed), worker.json reports runtime and RAM. GPU jobs wait on a CPU runtime. Details: docs/GPU.md section 0b. Switching: Runtime > Change runtime type, then run the cell again.
