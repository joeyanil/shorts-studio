# MODULE: huashu-art-motion (art styles in motion: 36 painted styles, 9 explainer animation grammars, narrated-film reference code)

## PURPOSE
Turns art styles (Van Gogh impasto, pixel, ink, etc.) into moving pictures: 36 implemented styles plus 16 transferable research recipes, 9 explainer-animation grammars (Kurzgesagt, Vox, whiteboard, kinetic type, 3Blue1Brown, keynote UI, finance chart...), 8 parametrised clip types you fill from a narration, reference code for a whole narrated film, a storyboard linter and QA/delivery gate scripts.

## WHEN
Explainers with a recognised YouTube look, or art-style films. Strong on process: shot-list template, lint, per-shot render, QA, delivery gate. Docs are mostly in Chinese (the README has an English guide).

## SETUP
`skills/shorts-studio/vendor/huashu-art-motion`. Engine at `scripts/engine` (HTML/JS clips rendered in headless Chrome). The skill uses `uv run` for its Python scripts: `uv` is installed in the sandbox. `python3 scripts/capabilities.py status` ran (it only reports that no voice is configured; choose 'skip' or bind a recording). Nothing else was run.

## RECIPES
1. Read `UPSTREAM-SKILL.md` (two tracks: open-track for strong models, rail-track otherwise). Start with the shot list: `references/镜头表模板.md` then `uv run scripts/storyboard_lint.py <project>/镜头表.md`.
2. Pick a grammar from `references/动画语法/` (INDEX in `09-视频动画语法.md`), copy `examples/<grammar>.json`, render the clip.
3. Art-style scenes: `references/风格配方/INDEX.md` for the 36 style cards.
4. QA: `scripts/qa.py`; deliver: `scripts/deliver.py` (red light = do not ship).
For vertical shorts change the frame to 1080x1920 in the spec (default is 1920x1080).

## GOTCHAS
Default size is 16:9, so set 9:16 yourself and check safe zones. The Chinese reference text is fine to read; translate headings when quoting to Joey. Voice routes call outside services (voice cloning): use our Kokoro voice instead and feed the wav via `capabilities.py use-audio`.

## SKIPPED
Large showcase gifs/mp4s and the Releases demo downloads (media removed). Voice-clone and AI-image routes (need paid/blocked services).

## CREDIT
https://github.com/alchaincyf/huashu-art-motion (MIT, 花叔)
