# MODULE: claude-drawing-skill (83 painting styles drawn by code with only numpy + Pillow)

## PURPOSE
Claude paints pictures stroke by stroke with Python (ink wash, watercolour, paper-cut, colour pencil, anime, oil, ukiyo-e, pixel, clay, cyanotype, cross-stitch, chalkboard, cyberpunk, synthwave, isometric, bauhaus, line art, soft 3D, morph and more). Each style is a library (`lib/*.py`) with an example. Fixed seeds make results repeatable, and staged snapshots make a 'painting being painted' animation.

## WHEN
Backgrounds, cover art, thumbnails, a style-specific key image, or a painted sequence for a short. Light and fast: no browser. Good source of stills to animate with `scripts/assemble.py` (Ken Burns, reveal, morph).

## SETUP
`skills/shorts-studio/vendor/claude-drawing-skill` needs only numpy + Pillow (already installed). TESTED 2026-12-14: `python3 examples/pixel_rainy_cafe.py` wrote a PNG in 0.4 s. Run examples from a scratch folder, since they save the picture in the current folder.

## RECIPES
1. Pick the style in `UPSTREAM-SKILL.md` table, import its class from `lib/`, copy the matching example from `examples/` and change the subject.
2. Always look at the PNG (Read), critique, fix, repeat (2-3 passes).
3. For a draw-on animation: save staged snapshots (see `docs/`) and feed frames to `assemble.py`.
4. Use 1080x1920 canvas sizes for vertical.

## GOTCHAS
Slow styles take 30 s+ at large sizes (anime, papercut, colour pencil): use smaller canvases while iterating. The skill text is Chinese; the API is plain Python so it reads fine.

## SKIPPED
Gallery images (media removed).

## CREDIT
https://github.com/cloveric/claude-drawing-skill (MIT)
