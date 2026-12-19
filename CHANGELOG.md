# Changelog

All notable work on shorts-studio. Newest first. Format: date, what, why it matters.

## 2026-12-19: Claude can listen
- NEW engines/soundlab/listen.py: sound to a listening sheet (picture) + second-by-second text score + summary (tempo, key, chords, sections, melody, pitch in cents). Tested on a synthetic track. setup.sh installs librosa and matplotlib. VoiceStudio skipped (needs Hugging Face models, generates voices).

## 2026-12-19: no mandatory Colab test phase
- Joey: what works in the sandbox works on Colab, GPU things work on Colab. Rule is now TWO phases: finish in chat (incl. sandbox gate), then ask once for Colab and send the real job; fix and resend on failure in the same session.
- `pack_job.py` only blocks on unproven queued tests if `GPU_REQUIRE_TESTS=1`. Queue tools and library/gpu-tests stay as an optional helper for risky new model ideas.

## 2026-12-19: three more repos
- NEW vendor/animate (cth9191/animate, MIT): 7 drawn styles, story grammar, tools; build + still tested here. module animate.md, Colab test t31.
- NEW vendor/openmotion (nexu-io/openmotion, Apache-2.0): knowledge only (9 skills, 289 Motion.md templates, design systems, motion-package tools). The app is cloud/container based and does not fit a Colab terminal; optional test t30. module openmotion.md.
- EXTENDED vendor/hyperframes (favourite): all 213 registry blocks, full docs, community skills, upstream agent docs. module hyperframes.md.
- MY-SKILLS.md, catalog/INDEX.md, PATHS.md, WHAT-EACH-REPO-DOES.md, get_repo.sh `motion` profile updated.

## 2026-12-19: Colab is the RAM as well as the GPU
- Worker reports runtime (GPU or CPU-only), RAM and CPUs; jobs with `needs_gpu` wait on a CPU runtime, other jobs run.
- `bridge.py`: `--gpu/--cpu` on submit/run, `status --need gpu|cpu` (exit 4 = alive but CPU-only). Scripts ask Joey for the right runtime in one sentence. Recipes get `runtime`, queued tests get `--cpu`.
- `probe.sh resources` shows the sandbox limits. Docs: GPU.md section 0b.

## 2026-12-17 (lessons)
- New `docs/LESSONS.md` (rendering and video lessons from the Tibeb sessions), linked from CLAUDE.md.

## 2026-12-17 - GPU test queue, one-session flow, self-contained Colab bridge
- Three phases (docs/GPU.md section 0): finish in chat and queue GPU checks, ask for the Colab cell ONCE, run all tests then production in the same session.
- New: `scripts/gpu/gpu_queue.py`, `gpu_session.py`, `gpu_testbundle_template.py`; `pack_job.py` refuses production while queued tests are unproven. Tested locally (pass, fail, timeout, asset, record, gate) with stand-ins, not on the real Colab.
- New: `library/gpu-tests/` (8 ready checks, written from memory, unrun), `docs/GPU-CANDIDATES.md`.
- ONE repo (Joey's decision, 2026-12-18): shorts-studio is its own GPU mailbox (`gpu-mailbox` branch; worker v2 is fetched from `main` by the Colab cell, so it is always current). New live bridge: running state at once, progress + log lines every ~8 s, cancel, per-job timeout up to 3 h, rich heartbeat, `gc`. Migrated from Colab-GPU: past jobs, docs, 4 Home Earth segments + 9 images, the We Went Back final, Tibi mascot sheets (library/characters/tibi). Old repo untouched. Tested with a local stand-in server only.
- Removed the key-reminder wording from the docs.

## 2026-12-17
- New project `projects/*-tibeb-app-tour/` (Remotion, real app screens, 39 s). Skill unchanged.

## 2026-12-16 (later) Colab GPU render pipeline
- New rule: sandbox = light work, Joey's Colab T4 (bridge repo `joeyanil/Colab-GPU`) = all rendering. `docs/GPU.md` (pipeline, gate, recipes, tiers, what is verified), `docs/QUALITY-AND-CAMERA.md` (motion blur, easing, camera moves, safe zones), `modules/colab-gpu.md`.
- `scripts/gpu/`: `preflight_gpu.py` (the gate: files, syntax, render contract, 3 stills at 3 moments, audio length/loudness, a recorded 'I looked' note), `pack_job.py`, `colab_render_template.py` (runs on Colab: parallel frame drawing, motion-blur sub-frames, optional 2x supersampling, NVENC with x264 fallback, burned .ass captions, contact sheet + QA, big files split into 22 MB parts, PARTIAL/resume), `gpu_run.py`, `gpu_fetch.py` (re-join + verify), `gpu_connect.sh`, `gpu_bench_job.py` (first job to run on Colab to answer the open questions).
- `library/gpu-recipes/`: html and three3d recipe templates and the html `seek(t)` template.
- Tested here with `LOCAL=1` as a stand-in for Colab: html kind (motion blur visible, captions burned, split + checksum re-join, partial), three3d kind (smoke film). NOT run on the real Colab yet; GPU WebGL in headless Chrome and Hugging Face reach there are unverified.

## 2026-12-16
- New video project `projects/*-tibeb-kss-intro/` (15 s, 4K widescreen school platform intro; first render through the Colab GPU bridge). Skill itself unchanged.

## 2026-12-16 Gallery, MY-SKILLS.md, mandatory idea protocol, repo health check
- `MY-SKILLS.md` (repo root, for Joey): every one of the 86 skills with a sample picture, plain explanation, video ideas, a mix idea and status (T/R/P); pick-a-look sheets on top; a table for his own mixes.
- `gallery/`: 91 small thumbnails (about 2 MB, credits in `gallery/CREDITS.md`), 4 labelled `sheets/looks-*.jpg`, `skills_data.py` + `build_my_skills.py` + `build_sheets.py`. `get_repo.sh` core profile now includes `gallery`.
- Idea protocol is now MANDATORY in `CLAUDE.md`, `SKILL.md` and `catalog/CREATIVITY.md`: run the creativity skills first (+ a trend search), then send look pictures (stickman, anime/manga, 3D deadpan, drawn/pixel) with the ideas so Joey picks.
- New tools: `scripts/check_repo.py` (repo health check: vendor/module/INDEX/profile/MY-SKILLS coverage, paths, secrets, junk, size), `scripts/polish_audio.py` (fade clicks, trim trailing silence, brighten dull highs; tested on a synthetic tone), `scripts/make_gallery.py`.
- `cast-lineup` film now shows all 18 presets in two visible rows (checked by eye: the last five presets look right); new `library/characters/lineup.jpg`.
- HandDraw: plain build works and the example project validates (module note updated). Full render not run.

## 2026-12-14
- Merged 14 repos Joey sent plus the awesome-claude-video-skills list (2 were already in: ClaudeAnimationBase, LottieFiles motion-design-skill): anidoodle, huashu-art-motion, claude-drawing-skill, motion-skill, HandDraw-Skill, manim_skill, 3b1b/manim, ManimCommunity/manim, javascript-animation-skills, codixel, pixel-art-studio, Aseprite-Plugin, plus the pasted pixel-art skill text.
- Music research round: music-gen-skill, claude-skills-base (music skills only), Vocaler music-skills, claude-ai-music-skills. New `scripts/midi_render.py` replaces fluidsynth.
- From the awesome list (video, music, creativity): 33 curated repos (stickman, papercut, faceless shorts, lyric/painted MV, subtle captions, Remotion skills, bang-motion, hypit, lottie...) + creativity set (viral-content-skills, social-media-skills, anthropic-creative-skills). 60 more candidates in `catalog/CANDIDATES.md`.
- 62 new module notes, new sparse-clone profiles (draw, pixel, math, music, creative, explainer, qa), `catalog/CREATIVITY.md`, `catalog/LICENSES.md`.
- Tested: anidoodle still, Manim CE still (conda), pixel-art-studio, codixel core, claude-drawing-skill, midi_render.py, electronic renderer. NOT run: handdraw build (blocked by sandbox safety check in that session), huashu beyond a status probe, most explainer repos (read only).
- Security: Remotion bumped to 4.0.549 in 3 templates; explainroo `tar` override; lockfiles audited.
- Known: manim needs conda-forge (pip fails); no LaTeX; singing voice still unsolved.

## 2026-12-13
- Added working-folder system: `projects/<date-slug>/` via `scripts/new_project.sh`; `scripts/save_project.sh` commits and pushes finished work (size guards, no frames).
- Added `scripts/get_repo.sh` (sparse clone with profiles) and `catalog/PATHS.md` (sizes per job).
- Added TEST-FIRST rule: `scripts/probe.sh`, `docs/TEST-FIRST.md`; rule in CLAUDE.md and SKILL.md.
- Added `docs/GUIDE.md`, `REPO-MANAGEMENT.md`, `MODULE-TEMPLATE.md`, `ROADMAP.md`; `library/music/`.

## 2026-12-12: Audit, security fixes, reusable library
- Security: bumped vulnerable packages (three3d engine puppeteer-core 23 -> 26 with start-check, Remotion 4.0.549 in style-short and claude-shorts, zod 4), removed two old pnpm lockfiles. npm audit now reports 0 on every lockfile.
- New `skills/shorts-studio/library/`: 18 character presets (`characters/cast.json` + `lineup.jpg`), prop catalogue (140 Kenney + 53 KayKit), 15/30/60 s cue-sheet templates (the 15 s one mix-tested), deadpan story template, `library/INDEX.md`.
- New sample film `cast-lineup.js` (character contact sheet). The last 5 presets are new and unchecked visually.
- New `scripts/srt_to_words.py`: transcript/SRT -> word times for captions (no Whisper here); tested with captions.py.
- Docs: `catalog/WHAT-EACH-REPO-DOES.md` (plain English per repo), `catalog/START-HERE.md`; fixed wrong paths and a non-existent `--align` flag in modules.

## 2026-12-11: Repo structure + final sync
- Added root docs: README, CLAUDE.md, catalog (INDEX, IDEAS), projects/LOG.md, docs/ARCHITECTURE.md so any Claude given the repo link can see what exists and suggest ideas.
- Wrote the master `SKILL.md` router (looks table, workflow, specs, safe zone, QA, limits, licences).
- Added `scripts/setup.sh` and `scripts/doctor.py`.
- Modules written: three3d-shorts (+ FILM-API.md), sound-studio, sakuga-vfx, pixelfx, friction, theatre, freemocap, motionclone, scenario-skills, motion-graphics-pdf.
- New helpers: `scripts/mocap_to_film.py`, `vendor/theatre-reference/theatre_sample.cjs`, `vendor/friction-reference/easings.js`, `get_fonts_npm.sh` (kinetic-film).
- Vendored the iart packs and the Lottie repo (media removed).
- Renamed every vendored repo SKILL.md to UPSTREAM-SKILL.md (skill uploads allow only one SKILL.md).

## 2026-12-06 to 2026-12-10: Build-out, one source repo at a time
- Engines: engines/three3d (3D character engine with film layer, render farm), engines/soundlab (Kokoro voice, music, SFX, mixer, analyzer), assemble/captions scripts, CC0 SFX library.
- Modules + vendored code for: onetake, lemo-opuscar (patched mux for ffmpeg 6, fonts from npm), motionmaxxing (+ vertical template), MotionFrame (prebuilt binary), cartoon-shorts (Kokoro bridge, caption position patch), claude-animated-shorts (Chrome/GL env patch), claude-3d-animated-shorts, hyperframes, motionvideo, barty motion-graphics, ClaudeAnimationBase, ffmpeg-skill, ghost-editor, reverse-video, style-short, ff-tracking, claude-shorts.

## Not done / known gaps
- Earshot (voice activity detection) install was denied once: not used.
- Some duplicate SFX folders under vendor/barty-motion-graphics could not be removed (harmless).
- Converter for FreeMoCap data was tested on synthetic data only.
- No videos were rendered as part of the build by request; each engine was start-checked only.
