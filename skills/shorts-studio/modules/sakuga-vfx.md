# MODULE: sakuga-vfx (anime impact effects drawn in code: bursts, smoke puffs, slashes, manga sound-word lettering)

## PURPOSE
A canvas effects kit (`vendor/sakuga-vfx/core.js`, ~260 lines, no dependencies) that draws hand-made-looking anime effects: impact burst, smoke puff and ring, crystal shards, slash crescents, speed lines, accent ticks, glint, wobble marks, splash, plus manga sound-effect lettering (ドン impact, カチッ click, シュッ swish, ポン pop, ズザッ skid, ゴゴゴゴ rumble). The shipped UI controls (button, toggle, slider...) are NOT what we need for video. We take the EFFECTS as overlays for shorts.

## WHEN TO USE
- Put a drawn "hit" on a beat: the turn of a joke, a punch-in, a reveal, a drop in the music. Lay it over 3D film frames, cartoon-shorts, or motion-graphics.
- Add the manga lettering (ドン!) as a punchy graphic on the impact SFX.
- Skip for: realistic looks, long ambient effects.

## RECIPES
1. Make a tiny page (copy `vendor/sakuga-vfx/skills/sakuga-vfx/starter.html` idea): transparent background, load `core.js`, call effects at page coordinates, e.g. `SakugaFX.burst(540, 900, {r:260})`, `SakugaFX.puff(...)`, `SakugaFX.sfx('ドン', 540, 700, {size:220})`.
2. Render deterministic frames: the core exposes a steppable clock: `SakugaFX.paused = true; SakugaFX.advance(1/30)` per frame, then screenshot the canvas with Playwright (`omitBackground:true`) to PNG frames with alpha. This is what `skills/sakuga-vfx/look.mjs` does for contact sheets; adapt it for frame dumps at 1080x1920.
3. Composite over the video with ffmpeg `overlay` at the SFX time (see the ffmpeg-skill module); pair every burst with the impact SFX from soundlab at the same frame.
4. Make the effect colours match the film: override `--sk-*` variables (page `:root`) and the palette `P` (fill, shade, line, accent, ink).

## KNOBS & NUMBERS
- Burst: `r` (44 default; use 200-320 at 1080 wide), `spikes` 13, `life` .34 s. Puff: `n`, `size`, `vx`, `vy`, `life`. Slash: `len`, `ang`, `thick`. Lines: `n`, `dir`, `len`.
- Timing: use `later(ms, fn)` only (it runs on the shared clock, so stepping works). Never setTimeout.
- Effects leave by shrinking/thinning, never fading; flat two tones + outline; no gradients/blur. One word per hit.

## GOTCHAS
- The effects are in PAGE coordinates (px); size the page 1080x1920 and scale values for that.
- Reduced-motion setting disables effects: make sure headless Chrome is not emulating it.
- The toggle's 43-frame art and the lettering were generated with an image model: not reproducible here, but they are already baked into the files.
- Keep the whole component file intact if you use the UI controls (each carries a core copy).

## SKIPPED
The 12 UI controls as product (not needed), the "making-of" image generation (needs GPT Image), gallery pages, gif/webp previews (not vendored).

## CREDIT
finktheartist/sakuga-vfx (MIT). Skill workflow in `vendor/sakuga-vfx/skills/sakuga-vfx/UPSTREAM-SKILL.md`.
