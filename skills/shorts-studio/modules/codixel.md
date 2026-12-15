# MODULE: codixel (pixel art from a real reference image: pixelate, rig, animate, check each step)

## PURPOSE
A pixel-art method that starts from a reference image (not imagination): remove background, quantise to a palette, clean up edges, outline/selout/rim light, bones and rigged animation, sheets and GIFs, via the `core/pixel.js` library.

## WHEN
Pixel characters/animals/objects that look good because they come from a real picture. Great for retro game-style shorts. Pairs with pixel-art-studio (draw from scratch) and the pixel-art-engine-skill rules.

## SETUP
`skills/shorts-studio/vendor/codixel`: Node only. TESTED 2026-12-14: `require('core/pixel.js')` loads and lists P.Buf, P.load, P.save, P.quantize, P.outline etc. Needs the user to supply a reference image (Joey can attach one, or use one drawn with claude-drawing-skill).

## RECIPES
Follow `UPSTREAM-SKILL.md`: reference -> `P.removeBg` -> `P.resize` -> `P.quantize` -> `P.cleanup/smoothEdge` -> `P.selout` -> rig bones -> animate -> `P.sheet`, then look at the PNG with Read every step. Upscale x4 nearest-neighbour for video.

## GOTCHAS
Show images by saving a PNG and Reading it; GIFs only show the first frame in Read, so check motion on a numbered frame sheet.

## SKIPPED
Sample images.

## CREDIT
https://github.com/mankidev/codixel (MIT)
