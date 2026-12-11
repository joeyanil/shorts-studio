# Changelog

All notable work on shorts-studio. Newest first. Format: date, what, why it matters.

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
