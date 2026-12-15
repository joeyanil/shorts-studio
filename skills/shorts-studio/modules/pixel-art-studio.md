# MODULE: pixel-art-studio (Claude draws sprites, tiles, animations pixel by pixel with Python/Pillow)

## PURPOSE
A self-contained pixel studio (`scripts/pixelstudio.py`): Sprite canvas, palettes and ramps, ellipses/lines/outline/selout, dithering, tiles/tilesets, animation frames, previews and exports (PNG, GIF, spritesheet), plus a pattern/palette/validation reference and a library of studied styles.

## WHEN
Original pixel characters, items, tiles and animated sprites for retro-style shorts; also build sprites for the three-panel look-check loop (see, critique, fix).

## SETUP
`skills/shorts-studio/vendor/pixel-art-studio`: Pillow only. TESTED 2026-12-14: Sprite + ramp + ellipse + outline + preview wrote a PNG. In the skill text replace the hard-coded `/Users/game/...` path with the real vendor path.

## RECIPES
1. Brief: size, palette (hard colour budget), outline rule, light direction (`references/patterns.md`, `palettes.md`, `learned/INDEX.md`).
2. `build.py` in the project's `visuals/` using `Sprite`; run, Read `preview.png`, critique with `references/validations.md`, fix; 2-3 passes minimum.
3. Export at 1x and 4-8x; frames to `assemble.py` for video (nearest-neighbour upscale, 30 fps; pixel motion often looks best on 12 fps steps).

## GOTCHAS
The loop only works if you actually look at the preview; never skip.

## SKIPPED
Example output images.

## CREDIT
https://github.com/Gamezxz/pixel-art-studio (MIT)
