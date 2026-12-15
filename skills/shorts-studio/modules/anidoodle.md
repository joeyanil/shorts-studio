# MODULE: anidoodle (hand-drawn art written as code: 32 styles, drawing timelapses, films, explainers, composed music)

## PURPOSE
Draws stills, loops, whole films and explainers in 32 hand-made styles (ballpoint, crayon, chalkboard, charcoal, watercolour, risograph, woodcut, sumi-e, pixel, toy-brick, embroidery, storybook and more) entirely in code, plus a drawing-itself timelapse for every style, 3D scenes (three.js), narration, subtitles, and a music composer + 14 layered sound effects. Every frame is a pure function, so the same source gives identical pictures every time. One 'look still' is approved first, then the film is built.

## WHEN
A drawn / illustrated look that is not our deadpan 3D: a picture that draws itself (great TikTok hook), a crayon or chalkboard explainer, a storybook short, a 9:16 launch film, a drawing lesson. Best CREATIVE-LOOK engine in the repo. Use three3d-shorts instead for the deadpan white-head skit.

## SETUP
Folder `skills/shorts-studio/vendor/anidoodle/skills/anidoodle/engine`. Copy it to a temp folder, then `npm ci --ignore-scripts` and `npm i --no-save --ignore-scripts @esbuild/linux-x64@0.25.12` (do NOT use `--omit=optional`, that removes the esbuild binary). Browser: Playwright's Chromium is found automatically. TESTED 2026-12-14: `node tools/still.mjs balloon --scale 0.25 --out /tmp/a.png` drew a crayon hot-air balloon in 0.2 s, reproducible hash. Remotion (optional dependency) is only for its MP4 route.

## RECIPES
1. Read `skills/anidoodle/UPSTREAM-SKILL.md` and run its intake (what, style, shape 9:16, length, sound, characters). Styles list: `references/styles/INDEX.md`; picture of all 32: `assets/styles.jpg`.
2. Prove the look on ONE still: `node tools/still.mjs <film> --frame N --scale 0.5 --out look.png`, view it, then build.
3. Drawing timelapse: `references/workflows/drawing-process.md`. Explainer: `workflows/explainer.md`. Narration + subtitles: `workflows/narration.md`. Music/sfx: `references/music/README.md`, `sound-design.md`.
4. Render: `node tools/render.mjs` (see UPSTREAM-SKILL.md), then mix/QA with our `scripts/assemble.py` and `engines/soundlab/analyze.py`.

## GOTCHAS
Install quirk above. Full MP4 renders go through Remotion/Chromium and are slow on 2 CPUs: stills and short loops are cheap, full films take a while (render in pieces). The skill asks the user before any music work and never downloads without asking: keep that. Its optional instrument-recording download comes from GitHub; check `references/music/` before using it. Its 'fresh critic subagent' step needs an agent: Joey said no agents, so self-review with stills instead.

## SKIPPED
Optional real-instrument sound pack (separate download, not vendored); `plugins/` mirror of the skill was removed to save 7 MB (same files as `skills/`). Images/gifs removed.

## CREDIT
https://github.com/alexgreensh/anidoodle (Apache-2.0, Alex Greenshpun / 10x Company)
