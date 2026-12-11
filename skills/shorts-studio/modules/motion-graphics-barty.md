# MODULE: Barty-Bart motion-graphics (code-drawn motion b-roll, 3 explainer styles, sound pass, SAM2 cut-outs)

Source: https://github.com/Barty-Bart/motion-graphics (6 skills). Vendored in full: vendor/barty-motion-graphics/ (skills/*, engine, examples, templates, reference, scripts, LICENSE, README).
Its 103 CC0 sound effects are already in assets/sfx/ (soundlab uses them). A duplicate copy sits at vendor/barty-motion-graphics/skills/sound-effects/sfx/ (a delete was refused by the permission check; harmless, ignore it).

## WHEN TO USE
| Need | Skill folder | Short-form fit |
|---|---|---|
| Abstract "one shape morphs through ideas" b-roll behind a voiceover / over a talking clip | motion-broll | Excellent for 15-60 s, but author at 1080x1920 |
| Hype promo / product teaser, beat-locked | explainer-high-energy | 15 s default, 12-20. Great for a 15 s Short (use 9:16) |
| Calm premium product demo, camera is the editor | explainer-default | Default 60 s, 45-90. Only use for a 60 s Short, cut to 45 |
| One hero object travelling through workflow stations, seamless loop | explainer-engaging | 12 s loop (10-30). Loops well on TikTok |
| Cut a person/product out of a video (rotoscope) | object-separation | SKIPPED here (needs torch + Hugging Face weights, blocked) |
| Measured sound pass on any finished motion video | sound-effects | Use the METHOD (section 6); our soundlab does the generating |
Not for character skits: use engines/three3d for those.

## 1. THE THREE EXPLAINERS (shared contract, all read from vendor/.../skills/<name>/SKILL.md - read the one you pick in full before building)
All three: ask the brief in ONE message (product, the one thing to remember, brand, format, length, music, direction) then work alone. For Shorts the format is ALWAYS 9:16 1080x1920 (their default of 16:9 is overridden by our rule).
- NEVER invent facts: no fake customer counts, revenue, ratings, quotes. Numbers only if the user/website gives them; otherwise relative bars and skeleton lines. Logos only if supplied; else the name as text.
- Page contract: ONE self-contained HTML, `window.VIDEO={w,h,duration}`, `window.seek(t)` = PURE function of time (no CSS transitions/animations, no setTimeout, no state from the last frame), seeded randomness only, history (camera lag, simulations) baked once at 1/240 s and read back with interpolation, `?render` = stage exactly w x h at top-left. Embed fonts as base64 woff2. Draw gradients/glows to a canvas once (big CSS blur is very slow to screenshot).
- `window.buildAudio(ctx)` schedules the soundtrack on any AudioContext/OfflineAudioContext. In THIS skill we do not need it: write cues.json from the same timeline and let soundlab render the audio (modules/sound-studio.md). Frame capture: modules/hyperframes.md frame stepper or vendor/barty-motion-graphics/skills/motion-broll/engine/render.js.
- Helpers to paste: `spring(t,w,z)` (w 8 slow / 14 normal / 22 snappy; z=1 no overshoot), `ease`, `seg`, `lerp`, `kf` keyframes, `track` camera; same ideas as modules/motionvideo.md section 2.
- Rendered with motion blur (sub-frames averaged) for the hero shots only (cost x N).

### explainer-high-energy (15 s, 128 BPM, 8 bars, 6-8 scenes of 1.5-3 s)
Scenes: spark open (dark, grid, accent mark -> line -> floods screen) | brand slam (heavy grotesk caps, letter masks on 1/16 notes; the full stop detaches and grows into the next scene's shape) | kinetic triplet (value prop in 3 words, 2 beats each, hard swaps on the beat) | signature visual (3D cube field / particle ring / liquid blob, own perspective projection on canvas) | product micro-moment (tilted UI card + 2 ghost cards, cursor, progress, Done check, toast) | proof (ONLY real numbers) | morph bridge | end card (hold 2 s, URL typed letter by letter).
Rules: transitions are OBJECTS, not cuts (hard cut only on a downbeat, max 2); everything on the grid, overshoot z 0.6-0.7 on impacts; HUD on every scene (corner brackets, `SCENE 02 / 07`, tiny mono label, timecode with red dot, ~50 % opacity); vignette + seeded film grain + real motion blur; max 3 colours per scene; default palette ink #0B0B10, accent #FF4F1A, cream #EDEBE4, blue #2F47FF.
VERTICAL: HUD text must sit inside our safe zone (x 120..888, y 288..1248), the timecode/labels move in from the corners to those limits. One idea per scene, 6 strong beat 8 weak.
Sound spec (feed soundlab): kick every beat, clap 2 and 4, sub bass on scene roots, filtered riser into slam and end card, impact (boom + noise burst) on each flood, tonal blip per typed word, whoosh on every carried transition, soft ring-out on end card. Music under everything.

### explainer-engaging (12 s seamless loop, 10-30 s)
One HERO (ball/knob default, or cursor, file tile, bubble, coin, data point) never disappears. Workflow steps = STATIONS (toggle, slider, notification stack, keyboard, list, chart, chat, deploy button) laid out zig-zag on one canvas about 3x the frame; each station VISIBLY reacts when the hero touches it; labels are witty and short (`Slider · Reached 100`).
Hero path = pure function of time from contact points on beats: rolls by ease/spring; hops/falls are parabolas with ONE gravity constant; squash on contact (1.25 x 0.8 for ~60 ms), stretch in flight (up to 1.15 x 0.9); the last station LAUNCHES the hero back to the start in one slow-motion arc while every station resets in reverse; loop seam = hero landing on station 1, `seek(duration)` == `seek(0)`, audio tail folded back onto the start.
Camera (hard part, do first): target = blend of hero (+0.15 s velocity lead) and a per-station anchor, critically damped spring w~6; anchor weight 0.7 in interactions, 0.15 in falls, 0.85 on payoff; hero 50-70 px on screen at 1080p wide; payoff hold 0.4-0.6 s; the REVEAL pulls out to ~0.3x with 15-25 deg tilt and holds ~1 s, hero brightest thing with a halo (>= 24 px). Banned: cuts, fades to black, explaining text overlays, 2 heroes, stations that do not react, floaty physics.
Sound: 110-120 BPM minimal groove; the hero's CONTACTS are the instrument (pitched tick/marimba note, pitch rises as the story advances, key clicks, slider ticks speeding up, soft pops, whoosh up on launch).
VERTICAL: stack the course top-to-bottom (gravity fits the tall frame) instead of left-to-right; the world is ~3x tall, the camera follows down.

### explainer-default (45-90 s, calm premium demo)
Airy light canvas, ONE short line of text at a time (about 28 px at 1080p, camera pushes in until it spans ~75 % of the width, one key word gets a soft highlight), then the product's own UI rebuilt as clean vector UI and filmed up close while it is used, then a pull-back to show where we are. Each scene has its OWN camera; scenes change by camera move or a 0.3-0.4 s blur dissolve; NO hard cuts; camera eases 0.6-1.2 s or damped springs z>=0.95, nothing bounces. Structure: open `Introducing` -> brand gradient -> problem/ask -> 3-5 feature chapters (title, UI moment, pull-back) -> proof (real numbers only) or integrations (app tiles floating at depths) -> closer with rotating highlighted word -> 3 s end card. Budget: 45 s = 2-3 features (~9 s each), 60 s = 3-4 (~10 s), 90 s = 4-5 (~12 s). Write the script + beat sheet first and add the times up.
Fit for Shorts: use only at 60 s, trim to the budget table's 45-60 s rows; it is slower than TikTok pacing, so add the hook line on frame 1 (our retention contract in modules/iart-motion-skills.md overrides the "calm" opener `Introducing`).

## 2. MOTION-BROLL ENGINE (vendor/.../skills/motion-broll/) - the "one morphing shape" style
Files: SKILL.md, README, engine/{motion.js, build.py, render.js, beats.js}, reference/engine-api.md (+ more), templates/, examples/, scripts/.
- A clip = ONE HTML scene authored with `M.scene({W,H,T,bg,center,intro,SH,start,SEQ,layers,cursor,geom,extra})`: W/H are WORLD pixels, `SH` = named shape states, `SEQ` = the story as a sequence of states, per-state `cam`. A single shape morphs state to state (the "object" idea), layers sit around it.
- Build + render: `build.py` bundles the clip; `render.js` shoots frames with Playwright; `beats.js` screenshots one frame per beat (cheap preview / contact sheet).
- PATCHED by us: both JS files read `CHROME_BIN` (system Chrome) and `W`/`H` env vars (default 1920x1080). Run vertical like:
  `W=1080 H=1920 CHROME_BIN=/usr/bin/google-chrome NODE_PATH=<dir with playwright-core> node engine/render.js <clip.html> ...` (read render.js usage first; test with beats.js before a full render).
- VERTICAL RULE (measured): rendering the 1920x1080 example at 1080x1920 only shows part of it. A vertical clip needs `W:1080,H:1920` and its own layout (shape centred at x=540, y ~ 760; keep text inside our safe zone). Copy examples/ and re-author coordinates.
- Use for: b-roll behind a voiceover, abstract explainers of an idea (not a character). Combine with captions.py and soundlab; export frames then assemble.py.

## 3. OBJECT-SEPARATION (SKIPPED in this sandbox)
SAM 2 video segmentation via `transformers` + torch (model picked by machine: large 898 MB GPU>=12 GB, base-plus 323 MB, tiny 156 MB CPU, ~5 s/frame on CPU). Weights come from Hugging Face = blocked here, no GPU. Do not attempt. If the user wants a cut-out: tell them to run the skill on their own computer (the vendored SKILL.md has tested code), or use a ffmpeg chroma/colour key (modules for ffmpeg) when the background is a flat colour.

## 4. SOUND-EFFECTS skill: the METHOD (we keep it, we change the sources)
Credit (keep): approach by Vox (@Voxyz_ai). Principle: Claude can't hear, so MEASURE everything and hand the user 5 timestamps to check with headphones. Never say "it sounds good".
Steps (vendor/.../sound-effects/UPSTREAM-SKILL.md has all detail; scripts/sound_pass.py + report.py are included):
0. Licence check before final export (use case + each source's current licence page). Only CC0 and Mixkit Free count as safe in their rule. Our library is CC0/Pixabay (assets/sfx/LICENSES.md, assets/sfx/hyperframes/CREDITS.md); synth is ours.
1. cues.json `[{"t":2.0,"type":"scene_cut","desc":".."},{"t":4.2,"type":"typing","dur":1.3}]`. Take from the composition timeline; else `ffmpeg -vf "select='gt(scene,0.3)',showinfo"`.
2. Cue type -> category map: movement/scene_cut -> whoosh (2 frames EARLY) | appear -> pop (on frame) | click -> click | typing -> typing (looped to dur, quiet) | build_up -> riser (ENDS on the next hit) | reveal -> impact (loudest SFX) | success -> pop/ding | error_or_tech -> glitch | hover_or_small_ui -> tick (very quiet) | bed -> ambience. ONE sound per cue; vary takes.
3. Beat grid: librosa beat_track often locks onto the OFF-beat. Low-pass < 120 Hz, compare with the kick peaks, shift the whole grid by the median offset, plot beatgrid.png. (Our musicgen knows its own grid exactly, so for generated music use its grid, not librosa.)
4. Put big moves on the beat: retime the animation or move where the music starts (search offsets, pick the smallest cut-to-beat error, report ms per cut).
5. Priority voice > SFX > music; music bed ~ -12 dB under SFX and ducked 8-12 dB under voice.
6. Measure the EXPORTED MP4, not the intermediate WAV. Their targets: -16 LUFS, true peak below -4 dBFS. OUR targets for Shorts are different: -14 LUFS, ceiling -1.5 dBTP (measured: -1.0 became -0.9 after AAC). OUR RULE WINS (platforms normalise Shorts to about -14). Keep their 5-timestamps habit: list the 5 riskiest moments (loudest hit, a quiet voice line over music, a transition whoosh, the drop, the final tail).
7. Deliverables of their pass: SOUND.md (sources + licences + use case), CREDITS.txt (paste-ready for the description; CC0 needs none but it is proof if a platform flags audio), report.html with swap buttons (swaps.json).
- Their "never synthesise music or SFX in code" rule is NOT adopted: soundlab is our core and is verified by measurement. We DO adopt: recorded sounds first for foley-type cues (clicks, whooshes, impacts from assets/sfx), synth for risers/bass/music.
- Mixkit sounds/music are downloaded at runtime only and blocked here; MUSIC.md lists track suggestions by feel but they are not reachable. Use musicgen.
- sound_pass.py needs `librosa soundfile numpy scipy matplotlib` in a venv (not installed by default; install only if you need the beat check on a USER-SUPPLIED track: `pip install --break-system-packages librosa soundfile`).

## GOTCHAS
- Fonts: GSAP/Google Fonts CDNs are unreliable/blocked; vendor fonts (woff2 base64) and GSAP locally.
- Everything must be a pure function of time: no `Math.random`, no CSS animations; otherwise frames differ between renders.
- Their 16:9 defaults are everywhere in the SKILL.md files; always override to 1080x1920 and re-check the safe zone.
- Software Chrome renders big blurs and filters slowly: pre-render glows to canvas, render a 540x960 preview first.

## CREDIT
Barty-Bart/motion-graphics (see vendored LICENSE). Sound-pass approach: Vox (@Voxyz_ai).
