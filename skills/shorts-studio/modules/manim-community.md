# MODULE: manim-community (Manim Community Edition: the maths-animation engine (code, docs, examples))

## PURPOSE
The community-maintained Manim library (Python) behind most 3Blue1Brown-style videos: shapes, text, graphs, axes, vector fields, 3D scenes, updaters, camera moves.

## WHEN
Maths/algorithm/physics explainers, graph and chart reveals, animated equations (as text), 'how X works' diagrams, loading-bar style graphics.

## SETUP
`sh scripts/setup_manim.sh` (about 5-8 min, 400 MB in `~/.cache/shorts-studio/mm`). TESTED 2026-12-14: Manim CE 0.22.1 in a conda-forge env (Python 3.12) rendered a still with a circle and Text in a few seconds. pip install fails here (manimpango and pycairo have no wheels for Python 3.13 and need cairo headers), which is why conda-forge is used.

## RECIPES
```
export PATH=$HOME/.cache/shorts-studio/mm/root/envs/manim/bin:$PATH
manim -ql -s --resolution 270,480 scene.py T      # one tiny still: check the look
manim -qh --resolution 1080,1920 --fps 30 scene.py T   # final video in media/videos/
```
Set `config.pixel_width=1080; config.pixel_height=1920; config.frame_height=16` in the scene for vertical. Mix audio with `scripts/assemble.py --audio`.

## GOTCHAS
No LaTeX in the sandbox: `MathTex/Tex` fail. Use `Text()` / Unicode maths, or add texlive to the conda env (large). Rendering is CPU-only: use `-ql` while iterating. The vendored copy is source + docs + examples for reference (tests/media removed); run the installed package, not this folder.

## SKIPPED
tests, docs images, translations .po (removed).

## CREDIT
https://github.com/ManimCommunity/manim (MIT)
