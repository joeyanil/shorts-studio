# MODULE: three3d-shorts (the deadpan 3D character look: white-head people, ink outlines, office/home sets)

## PURPOSE
Our house engine for the "viral deadpan 3D animation" look (RicksClips-style): round white-headed characters with thick dark ink outlines, flat calm faces, real 3D camera moves, depth of field, warm cinematic light. Runs fully in the chat sandbox (three.js in Chrome, software WebGL, no GPU). Code: `engines/three3d/`. Film-writing reference: `engines/three3d/FILM-API.md` (read it before writing any film). Upstream tools (captions, fit, sheet, tts): `vendor/claude-3d-animated-shorts/`.

## WHEN TO USE
- Joey's main look: a short story told as a 3D skit with 1-3 characters, voice-over, captions, SFX, a music bed.
- Formats: 15 s gag (see `films/paycut.js`), 30-45 s story, 60 s max. Not for photoreal, not for long chases.
- Pick another module for: flat 2D cartoon (cartoon-shorts), painted/ink Remotion look (claude-animated-shorts), motion-graphics explainers (motionmaxxing / hyperframes).

## RECIPES
1. Write the story first (formula below), then voice lines with soundlab (`engines/soundlab/voice.py`, Kokoro) so durations are real. Copy the word timings into `engine/film/words.json` + `lines.json`.
2. Write `engine/films/<name>.js` from the FILM-API skeleton: one shot per beat, each with size, angle, move, DOF; one face per mood window; props via `put()`.
3. Look at 3 stills (`--stills`, 540x960) with Read. Fix framing and faces. Only then run the full render (resumable, `--workers 2`).
4. `scripts/captions.py` (word-timed, Anton, bottom edge <= y 1248) then `scripts/assemble.py` (frames + voice + music + SFX, -14 LUFS, -1.5 dBTP).
5. Sound pass with `modules/sound-studio.md`: room tone, whooshes on whips, impact on the turn, a low bed under the voice, silence before the punch line.

## STORY FORMULA (RicksClips, deadpan)
Line 1 states an odd act as a plain fact ("I paid my boss to quit."). Line 2-3 context. A doubter mocks with one quoted line. Hero answers calmly. Evidence seems to favour the doubter. The turn lands on the doubter. One line of real science with one real number plus one everyday analogy. Cut the last line mid-sentence so the loop restarts it. ~4 words per second: 15 s = 55 words, 30 s = 110, 45 s = 160. Skit inserts are 10 s.

## SHOT PLAN (director)
Establish crane-down (24-28 mm) → hero low angle slow push (38 mm, shallow DOF) → over-the-shoulder insert on a screen → ECU snap-zoom on the action → whip pan (hold, 0.28 s whip with roll, hold) between reactions → dolly-zoom with dutch tilt on the "oh no". 2-3.5 s per shot. Reactions land 0-3 frames before the word.

## KNOBS & NUMBERS
- Size 1080x1920, 30 fps. Draft 540x960 `--fast 1`. Safe zone: text x120..888, y288..1248; faces x90..990, y260..1560.
- Grades: dim (default, exposure .42, sat 1.2, contrast 1.22, warm .07, vignette .55), bright, night. Frame luma ~100-130/255; the head is the brightest thing.
- Characters are tall (heads ~2.2 m): aim the camera with `headC(c)`.
- Look defaults: headR .3, ink 4.5 px #2a1612, noodle limbs, white mittens. Differences come from clothes and hats, never head size.
- Sets: office (default), home (`&set=home`), track. Props: Kenney 140 + KayKit 53.
- Budget: run `node bench.cjs "&film=<name>" 540 960` first; software GL is slow, so a 15-30 s film is a long background render. Use `--workers 2`, resumable.

## GOTCHAS
- Never use Date.now()/Math.random() in frame(): frames render in parallel workers.
- Call `ctx.begin()` first and `ctx.end()` last every frame.
- Build characters/props once, outside `frame()`.
- Prop model origins can sit at a corner: measure with `window.__dbg` + `--eval`.
- `polyhaven` kit is optional (network blocked); it falls back to Kenney.
- Mixamo/Xbot only: no new rigs without retargeting.
- Upstream `tts.mjs` needs ElevenLabs (not available): use soundlab Kokoro instead.
- Faces: check worried vs angry at final size.

## SKIPPED
ElevenLabs TTS, Poly Haven downloads, channel reference frames (not vendored), any GPU-only effects.

## CREDIT
claude-3d-animated-shorts (thuann-vn, MIT) and the mromidev upstream; Kenney and KayKit assets (CC0); Mixamo Xbot rig. Licences in `engines/three3d/LICENSE-*`.
