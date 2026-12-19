# MODULE: animate (procedural animation in 7+ drawn styles, one canvas, voice and score in code)

Source: https://github.com/cth9191/animate (MIT). Vendored COMPLETE in vendor/animate/ (skill at vendor/animate/plugins/animate/skills/animate/: SKILL.md, craft.md, intake.md, new-style.md, grammar/, kit/, styles/, templates/, tools/, examples/history-of-ai).
Read order: this file -> vendor/animate/plugins/animate/skills/animate/SKILL.md -> grammar/FORMATS.md (pick the story format) -> styles/<look>/STYLE.md -> craft.md.

## PURPOSE
Short explainers, histories and little stories drawn entirely in code (one <canvas>, deterministic per frame, a synthesised score, optional voice-over timed to the words). A STYLE is a plug-in kit, so the same story can be told as cut paper, crosshatch ink, riso print, sketchbook, manim-style math, pixel art or isometric line art, or in a look copied from Joey's references (`new-style.md`).

## WHEN TO USE
- Explainer / history / "how X works" shorts where the picture is drawn art, not a 3D skit (stories that need a face and acting use three3d-shorts).
- Joey likes drawn, pixel and sketch looks: show `gallery/thumbs/animate-styles.jpg` when offering ideas.
- Cut on the beat of a track (`tools/beats.mjs`), lay out 9:16, 1:1, 4:5 and 16:9 from one piece (`tools/export.mjs --formats`).
- Review without ears or eyes: `tools/review.mjs` gives contact sheets and MEASURED checks (cuts on the beat grid, loudness arc, narration pace).

## TESTED HERE (sandbox, tiny)
`node tools/build.mjs styles/pixel/demo` built a 1694-line single-file piece, `tools/still.mjs ... 2 f.png --scale 0.25` drew a frame (Node 22 + Playwright Chromium; `export NODE_PATH=$(npm root -g)`). Nothing longer was rendered here.

## HOW (Joey's GPU rule applies)
1. Sandbox (light): intake, story beats, build.mjs, a few stills, storyboard, review of stills, measured checks on the score. 2. Colab (heavy): `export.mjs` (all frames to MP4, motion blur `--blur 4` for 1s styles). Colab needs Playwright + ffmpeg (install in the job); `tools/gpu.mjs` checks if the browser draws on the GPU. Queue the Colab test `library/gpu-tests/t31_animate_export.py` (CPU runtime is enough) before the first real export.
3. Voice: `tools/voice.mjs` uses an ElevenLabs connector (we do not have it): use our sound-studio voice instead and give the word timings to the piece, or `--scratch` for a timing voice only. faster-whisper for word timing runs on Colab (t10).

## MIX IDEAS
animate math style + sound-studio voice + hyperframes caption pills; riso/cut-paper history cut to a beat from lemo/sound tools; pixel style for a retro "how a computer sees" explainer.
