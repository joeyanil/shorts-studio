# MODULE: ff-tracking (a virtual camera films an AI agent's terminal while a tracker locks onto every glyph)

Source: https://github.com/mrsarac/ff-tracking (MIT; JetBrains Mono OFL in licences/; MT19937 BSD notice). Vendored: vendor/ff-tracking/ = Cargo workspace (hud, flat, lens incl. lens/shaders/lens.sksl, score), tools/{sfx.py, render.sh, check_score.py, ...}, docs/PROMPT.md (the whole brief that makes it), the design spec, README, LICENSE, fonts. Left out: README gifs/jpgs, build output.

## PURPOSE
A 6-second, 12-shot "AI is thinking" micro-video: close-up tilted terminal text, hatched tracker boxes with REAL pixel-coordinate labels, links with a travelling dot (chain of thought), focus that follows the tracked box (depth of field), LED/CRT grid, bloom, chromatic aberration, a cut every 0.5 s with a new palette per shot (paper, thermal, mono, phosphor, amber, navy, neon), a "lock" moment (red for 2 frames + scanline tear + beep panned to the box), a collapse of 14 boxes into one that becomes a "Done" pill. Zero footage, zero stock audio: everything from code.

## WHEN TO USE
- Tech/AI/creator Shorts that need a punchy 3-8 s intro, cutaway or loop of "the AI is working" (hooks like "I asked Claude to ...", result reveals), or as a style reference for tracker/HUD overlays.
- Not for characters or storytelling (use three3d / style-short). Treat it as a SHOT TYPE you can drop into a longer short.

## STATUS IN THIS SANDBOX
- hud crate (shots, deterministic tracker, camera, `project()`): builds in 6 s with the installed cargo; `cargo run --release -p hud --bin tracks` writes out/tracks.json (12 cuts, 12 locks, 67 keystrokes, collapse 5.0 s, done 5.5 s, 180 focus points). TESTED.
- tools/sfx.py (numpy + scipy only): reads tracks.json and synthesizes the whole 6 s soundtrack: TESTED, wrote 6.00 s at -14.0 LUFS (it measures with ffmpeg ebur128 and corrects with a soft clip under -1.6 dBFS).
- flat + lens passes (fframes 1.2, Skia, SkSL shader): need a big native build (Skia prebuilt download) and a Vulkan GPU, or the slower `FF_BACKEND=cpu` raster path. See "BUILD RESULT" at the end for what happened here. Do not promise this render path unless that section says it worked.
- FALLBACK THAT ALWAYS WORKS: rebuild the look in our own stack (recipe below).

## THE DESIGN (read docs/PROMPT.md and the spec: they list every decision and the traps)
- Two passes: pass 1 `flat` = the screen as flat vector art at 2x (3840x2160 for a 1920x1080 frame because the lens magnifies up to 3x): white on black only, ONE text element per glyph at x = start + column x 0.6 em (JetBrains Mono) so every glyph position is exact; tracker boxes stroked on the screen, some hatched with a rotated pattern in `mix-blend-mode: difference` (stripes turn dark over a glyph); pure #ff0000 is the only colour = a locked box. Pass 2 `lens` = one shader filming it: row tear on lock/cut -> perspective (ray vs tilted plane, Rz.Ry.Rx) -> depth of field (circle of confusion from depth difference to the tracked target, 36 golden-angle taps, bokeh weighting, R/G/B sampled at radially shifted points) -> 5-stop palette per shot (keep red red) -> bloom (16 wide taps) -> LED grid (equal-area RGB stripes, fades out of focus) -> exposure kick on a cut, vignette, flicker, grain, final fade. Env `LENS_STAGE=0-3` stops after a step for debugging.
- Two tracker layers: boxes live ON the screen (get the grid and the blur); labels, links and corner brackets belong to the CAMERA and stay sharp (small labels die in the LED grid otherwise).
- hud is the single source of truth for both passes and for the sound: shot list (`SCENE_LIST`: text, palette, camera tilt_x/tilt_y/roll/zoom start-end/pan/blur/shake, hero position, size), `track(scene, frame)`, `shot(frame)`, `project()` = CPU copy of the shader camera. Rules in the shot grammar: 12 shots x 15 frames at 30 fps; each shot opens with ~35 % of its line typed, typing ends frame 8, the newest box LOCKS at frame 9 for 2 frames; camera aim trails the target over 4 frames, ease-out zoom, slow sway, shake.
- Palette stops (black->white) are in hud/src/lib.rs `Palette::stops` (Paper, Thermal, Mono, Phosphor, Amber, Navy, Neon): reusable anywhere (e.g. a gradient map in HyperFrames/ffmpeg `colorchannelmixer`/`lut`).
- Traps (fframes): `flat` is a reserved word in SkSL; never return an empty svg root from render_frame (hangs after encoders drain); include_media_dir! panics on unknown files; fframes 1.0 lost last frames (1.2 fixed).

## SOUND DESIGN (tools/sfx.py, copy the ideas into soundlab cue sheets)
Everything derived from a cue file (tracks.json: cuts, keys, locks, focus[x,y] per frame, collapse, done): the picture and the sound cannot drift (same principle as motionvideo.xyz).
- screen hum: 50 Hz mains + harmonics (1/k^1.4), faint 7.8 kHz whine, band-passed air (400-3000 Hz), stereo by 0.35 Hz detune
- cut: 50 ms bit-crushed noise burst (levels rounded to 1/3, sample-held 6-22 samples) high-passed at 900 Hz + a click, random pan +-0.6, first one louder
- keystroke: 12 ms band-passed noise (2.5-9 kHz), -10 dB, +-4 ms timing jitter, +-0.3 pan
- lock beep: two partials (f, 2.01 f) + a falling chirp, pitches walk a minor pentatonic (1318, 1568, 1760, 2093, 2349, 1760, 1568, 2093, 2637, 1760, 1046, 2093 Hz), PAN FOLLOWS THE BOX (x/1920 - 0.5) x 1.4 clipped +-0.8
- riser into the collapse: band-passed noise whose centre sweeps 500->6500 Hz (squared) + rising sine, amplitude p^1.5, ends exactly on "Done"
- Done: two-note chime (880 + 1318.5 + 2637 Hz, 350 ms decay) twice slightly offset and panned, + sub thump (90->38 Hz falling) at -2 dB
- master: normalise, measure ebur128, apply gain, tanh soft clip at -1.6 dBFS, re-measure 3 loops to -14 LUFS, fade last 0.25 s with the picture.
OUR RULE: use ceiling -1.5 dBTP and still check the final AAC file with ffmpeg-skill `check.py`. Their optional Slab score (120 BPM, every cut on a beat, GPL-3 Slab needed) is not usable here; use soundlab musicgen at 120 BPM with `drop_at` to get the same effect.

## RECIPE: THE LOOK IN OUR OWN STACK (always works, CPU only)
1. Make the page with HyperFrames (modules/hyperframes.md) or the CSS 3D camera of modules/motionvideo.md: a black screen, one `<span>` per glyph in a monospace font (vendored JetBrains Mono in vendor/ff-tracking/media/), positions computed from column x 0.6 em.
2. Tracker boxes as absolutely positioned divs with `repeating-linear-gradient` hatching and `mix-blend-mode: difference`; labels `x: 1403 y: 559` computed from the REAL on-screen bounding rect each frame (`getBoundingClientRect`) so they are true; links as SVG lines with a dot moving along (stroke-dashoffset); lock = 2 red frames.
3. Camera: CSS `perspective` + `rotateX/rotateY/rotateZ` + `scale` per shot, DOF by rendering two layers (sharp tracker + blurred screen via `filter: blur(var(--coc))` where coc = |depth - focus|), palette via an SVG `feComponentTransfer`/`feColorMatrix` or an ffmpeg `curves`/`lut` pass per shot, LED grid as a repeating-linear-gradient overlay at low opacity, bloom as a second blurred copy with `mix-blend-mode: screen`, chromatic aberration as three channel-shifted copies. Software Chrome is slow on blur: pre-render at 540x960 first, 1080x1920 final, resumable ranges.
4. Export `tracks.json` from the same timeline (cuts, keys, locks, focus), feed it to tools/sfx.py (adjust SECONDS/1920 pan width for 1080 wide) or translate to a soundlab cue sheet, then scripts/assemble.py.
5. VERTICAL: the original is 16:9. For 1080x1920 re-author hero positions and size (text wraps to two lines), keep text inside x 120..888, y 288..1248, put the label layer in the same safe zone.

## ADOPT FOR EVERY SHORT (the transferable ideas)
- A cut every ~0.5 s with a palette per shot is a legitimate hook device for the FIRST 3 s only; slow down after.
- Sound from a cue file written by the same timeline as the picture.
- Pan sound events to where the thing is on screen.
- Real numbers on screen (coordinates, counts) beat fake ones.

## BUILD RESULT (tested)
`cargo build --release -p flat -p lens` ran ~4 min then FAILED: the fframes preview dependency needs the system library `alsa` (libasound2-dev, `alsa.pc`), and apt cannot install it here ("Unable to locate package"). Not worked around (a fake .pc file would only hide a missing GPU/Vulkan path next). So the Skia/SkSL render path is NOT available in this sandbox; hud + tracks + sfx.py are. Use the RECIPE section (HyperFrames/CSS) for the picture and sfx.py or soundlab for the sound. If Joey runs it on his own Mac (Apple silicon, Metal), `tools/render.sh` makes the original 6 s video in about 40 s after the first build.
