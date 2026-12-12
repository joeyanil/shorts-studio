# Changelog

All notable work on shorts-studio. Newest first. Format: date, what, why it matters.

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
