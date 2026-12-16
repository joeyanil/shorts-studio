# MODULE: handdraw-skill (whiteboard / hand-drawn explainer MP4 from a JSON animation script)

## PURPOSE
You write a `project.json` (scenes of SVG line art that DRAW themselves, text that writes in, move/rotate/scale/fade) and a CLI validates it and renders an MP4, optionally with narration. Everything is deterministic and uses local path-only SVG assets. Includes a DSL reference, packages (core, renderer, audio, cli) and examples.

## WHEN
Whiteboard / marker-drawn explainers, a 'drawing itself' look for diagrams, educational shorts. For richer art use anidoodle; for chalk-talk over screenshots use khan-explainer.

## SETUP
`skills/shorts-studio/vendor/handdraw-skill`. Node 20+, ffmpeg (present). `npm ci --ignore-scripts` then `npm run build` (workspaces). `node scripts/check-environment.mjs`: Node ok, ffmpeg ok, the Python `edge-tts` package missing. Narration default is Edge TTS, which needs Microsoft's servers (blocked here): leave narration out of the project and add our Kokoro voice (`engines/soundlab/voice.py`) in the mix. NOT RUN end to end: the build step was refused by the sandbox safety checker in the build session, so retry it with a simple `npm run build` in a temp copy and use `probe`-style honesty: report what happens.

## RECIPES
1. Scenes of <= 8 objects, explicit animation on each (`references/dsl.md`).
2. `node scripts/handdraw.mjs validate project.json`, then `render project.json --output out.mp4 --assets assets/`.
3. Use 1080x1920 in the project size for vertical; mix our voice/music after.

## GOTCHAS
Do not edit the renderer to fit a bad project; fix the project. Only path-only SVGs, no rasters, no URLs.

## SKIPPED
Edge-TTS narration route (blocked), agent install scripts.

## CREDIT
https://github.com/ToBeWin/HandDraw-Skill (MIT)

## TESTED 2026-12-16
`cp -r vendor/handdraw-skill /tmp/hd && cd /tmp/hd && npm ci --ignore-scripts && npm run build` works (plain tsc build), `node packages/cli/dist/index.js validate examples/photosynthesis/project.json` prints `Project is valid.` ffmpeg is present. NOT tested: a full render, and narration (needs Python edge-tts, an online Microsoft voice service that is probably blocked: use sound-studio voice and mix it in with ffmpeg instead).
