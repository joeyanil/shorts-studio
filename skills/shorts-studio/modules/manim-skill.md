# MODULE: manim-skill (best-practice skill for writing Manim animations (3Blue1Brown-style maths/diagram videos))

## PURPOSE
A skill of rules and patterns for writing correct, good-looking Manim scenes (Community edition and ManimGL): scene structure, animations, camera, text/LaTeX, 3D, updaters, performance.

## WHEN
Maths, algorithms, data-structure and physics explainers; any 'animated diagram' with moving arrows/graphs/shapes. Pairs with manim-community (the engine).

## SETUP
`skills/shorts-studio/vendor/manim-skill` is knowledge only. The engine installs with `sh scripts/setup_manim.sh` (private conda-forge environment, because pip cannot build manim here). Then `export PATH=$HOME/.cache/shorts-studio/mm/root/envs/manim/bin:$PATH`.

## RECIPES
Read `UPSTREAM-SKILL.md` and its references, write `scene.py`, preview one still: `manim -ql -s --resolution 270,480 scene.py SceneName`; render video with `-ql` (480p15) while iterating, then `-qh --resolution 1080,1920 --fps 30`. Add voice/music with our soundlab + `assemble.py`.

## GOTCHAS
See manim-community gotchas (no LaTeX).

## SKIPPED
Agent install files.

## CREDIT
https://github.com/adithya-s-k/manim_skill (MIT)
