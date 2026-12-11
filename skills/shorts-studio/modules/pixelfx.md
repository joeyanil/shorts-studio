# MODULE: pixelfx (244 pixel-art effects as code, acted hits, sprite sheets, a whole pixel-art look)

## PURPOSE
A library (`vendor/pixelfx/`, MIT, node only, no install) of 244 pixel-art effects: fire, explosions, water, ice, lightning, sci-fi, melee, impacts, projectiles, spawn/death, arcane, holy, shadow, status, nature, weather, UI (confetti, combo counter, crit number, countdown), pickups, transitions (blinds, glitch wipe, iris, crt off), critters. 61 of them are "acted": a stock dummy winds up, freezes on contact, recovers, and a straw target rocks back. 12 "moves" chain effects into whole attacks. Plus an effect-authoring workflow: draft, render, LOOK, refine.
Catalogue of all ids: `vendor/pixelfx/docs/CATALOG.md`. Search: `node tools/list.mjs <words>`.

## WHEN TO USE
- A retro/pixel-art short (game-parody skits, "level up", boss fight, RPG gags, arcade overlays).
- Transparent pixel effects as overlays on any video: hit flash, explosion, confetti, coin collect, crt-off or glitch-wipe transition between scenes.
- Fast gag material: an effect with a pose and a freeze already timed.
- Not for the 3D deadpan look (three3d-shorts) except as a tiny overlay accent.

## RECIPES
1. Find: `cd vendor/pixelfx && node tools/list.mjs frost` then `node tools/render.mjs ice/frost-nova` writes `records/ice/frost-nova/contact.png` (a contact sheet; open it with Read to see it).
2. Recolour with no code edit: `--opts '{"palette":["#102","#215","#43a","#8cf","#cff","#fff"]}'`; ramps in `src/core/color.js` (fire ember lava smoke dust ice water electric volt poison holy heal arcane shadow blood earth stone gold leaf wood metal bone neon cyber matrix candy night). Also `seed`, `flip`, `angle`, `light`.
3. For video: `--mp4 --scale 6` (needs ffmpeg) gives a preview clip; for compositing use `--sheet` (transparent PNG grid + Aseprite-style JSON with fps/columns/pivot), cut frames from the grid with Pillow, scale up with nearest-neighbour (`-vf scale=iw*6:ih*6:flags=neighbor`), then ffmpeg `overlay` at the beat time. Keep pixel art on its own layer: never smooth it.
4. Acted hits: `node tools/act.mjs <id> --sheet` bakes character + target + effect into one sheet; read `fx.act` (`windup`, `recovery`, `hits{t,freeze,shake}`) to time your own sound: whoosh at wind-up, impact SFX exactly at `hits[0].t`, hold the picture still for `freeze`.
5. New effect: `node tools/new.mjs arcane/my-spell`, render, look, fix the worst thing, `node tools/check.mjs <id>`. Three rounds minimum. Rules and drawing API in `docs/AUTHORING.md`.
6. Native size is tiny (e.g. 320x180 game pixels): for a 1080x1920 video pick an integer scale (x6 = 1080/180) and letterbox pixel art on a flat background so the pixels stay crisp.

## KNOBS & NUMBERS
- Effect `meta`: size, origin (pivot), duration, fps (usually 30), loop. Runtime steps physics at 120 Hz so look is frame-rate independent.
- `light` (0..1+) is an additive glow buffer; baked sheets turn it into colour+alpha: fine on dark backgrounds, keep effects on dark layers.
- Palette ramps: 5-7 colours dark→bright; fewer colours read better.

## GOTCHAS
- Always seed randomness (`o.seed`); `check.mjs` flags unseeded.
- The gallery font is not MIT: not vendored. gallery pages and README gifs removed.
- Every effect is judged at 1x: if it reads as mush at 1x, fewer colours and bigger shapes.
- Effects drawn on the body paint the stock dummy: regenerate when you use your own character.

## SKIPPED
Patch publishing (`pch`), the gallery server, Sprite Fusion online reference (not reachable).

## CREDIT
patch-gg/pixelfx (MIT); effects core adapts Hugo Duprez's Sprite Fusion VFX (MIT) and Hollow Crown (MIT). See `vendor/pixelfx/NOTICE.md`.
