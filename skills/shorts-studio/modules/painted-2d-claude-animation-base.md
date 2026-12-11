# MODULE: ClaudeAnimationBase (hand-painted 2D cartoon in p5.brush, boiling ink lines)

Source: https://github.com/JohnHeibel/ClaudeAnimationBase (MIT, (c) John Heibel). Vendored in full: vendor/claude-animation-base/ (ANIMATION_GUIDE.md 460 lines = the rulebook, src/{core,clawd,timeline,sheets,config}.js, src/scenes/demo.js, render.mjs, studio.html, gpu_probe.mjs, package.json, docs model-sheet JPGs; the 6.7 MB animated webp and package-lock were left out).

## PURPOSE
A second, completely different look from our 3D engine: a HAND-PAINTED storybook cartoon (watercolour backgrounds, flat character washes, ink outlines that wobble 12 times a second). Character acting is the strong part: 31 emotions that anticipate and overshoot, 5 drawn turn views, dances, hats, emotes, a brush-wipe transition. No dialogue, no text: the story is told by acting.

## WHEN TO USE
- Wordless, cute / wholesome / emotional micro-stories (15-30 s), music-video style pieces, "the sad little creature" shorts. Pairs best with a music bed and SFX, no voiceover.
- NOT for deadpan 3D skits (engines/three3d), not for talking explainers, and NOT when you need on-screen words (it bans text; our captions.py can still add word-pop captions on top if the video has a voiceover, but the style is designed without).
- Character is Clawd (the Claude Code mascot, a terracotta block with 4 legs and slit eyes). It is the kit's default, not a rule: the guide tells you to redesign/replace it. For a channel the user will monetise, prefer redesigning the character (new colour, shape, face) so it is the user's own.

## TESTED HERE (sandbox)
`cd <copy of the folder> && npm install` (p5, p5.brush, puppeteer-core: 7 s). Then, ALWAYS with software GL because there is no GPU:
`CHROME_PATH=/usr/bin/google-chrome node render.mjs --soft-gl --sheet=1,4,8 --cols=3 --w=360 --out=out/sheet.jpg`
Measured: 3-5 s per frame (watercolour fills are the cost). So a 15 s film at 24 fps = 360 frames = ~25 min on one worker, use `--frames --workers=2` (2 CPUs) in resumable batches, or ask the scene to avoid heavy `fill` watercolours (the README advises this on integrated/no GPU). Contact sheets and strips are the review tool (see below).
Harmless messages: `ERR_TUNNEL_CONNECTION_FAILED` (Google Font "Permanent Marker" is blocked, only used by `letter()`), five WebGL INVALID_OPERATION warnings.

## OUR PATCHES (shorts-studio)
- VERTICAL: `src/core.js` now reads `?w=&h=` (default 1920x1080) and sizes the output canvas to it. `render.mjs --size=1080x1920` passes it. Everything in a scene must then be authored in 1080x1920 world units (use `W`/`H`, not 960/540). The shipped demo.js is hard-coded for 1920x1080, so in vertical it only shows part of the world (verified). Do NOT reuse the demo's story; write a new scene.
- fps default is 24 in render.mjs. For Shorts we deliver 30 fps: pass `--fps=30` (hand-drawn look is fine at 24 too, but keep ONE fps across the whole film and let scripts/assemble.py conform to 30 fps h264 yuv420p).
- Captions: do not put text in the painted scene. If the short has voice, add captions with scripts/captions.py in the safe zone (x 120..888, y 288..1248) afterwards.

## THE RULES (ANIMATION_GUIDE.md, condensed; read the full file before writing a scene)
Goals: HANDMADE (brush + boiling ink, flat 2D, no lettering) | ALIVE (always moving, faces act, character BIG) | ONE PIECE (storyboard first, link every scene).
1. Paint everything with `paint()` (flat `wash` + ink outline for characters; soft watercolour `fill` for backgrounds) and `inkLine()`. Never raw p5 shapes. Boil is the look: `jit()/random()` reseed 12x/s; use `hash(i)` for things that must stay put; give each element `boilSeed(key)` or one moving thing makes everything after it jitter.
2. FLAT 2D only. No 3D projection or rotateY. Turns are drawn key views (front, q, side, qback, back) via `turn()`/`spinView()`. Depth = overlap, scale, colour (farther = smaller, bluer, paler). Light is the one exception: use `glow()` (additive), because pigment mixing turns yellow-over-blue green.
3. Soft palette; no pure black/white (`PAL.ink`, `PAL.cream`/`PAL.paper`).
4. NO TEXT: show, do not write. Emotes are painted marks (! ? zzz sweat hearts bulb cloud). A sign that repeats the story is the classic failure.
5. EVENT IN EVERY SHOT (something changes first frame to last; cause then reaction; pay off every setup).
6. TIMING = MODEL THE VIEWER. Write the READS (what the viewer must understand, in order); each read needs time to be found, understood and to register; one read at a time; fast action but held meaning; lead the eye first; the last read needs time to land (their demo's first draft packed 1.3 s of story and nobody understood it). In shorts terms: this is the rule that conflicts with "keep it fast". Resolution: the HOOK moment is fast and immediate, every later read still gets its hold. 24 frames = 1 s.
7. ALIVE: nothing is still (`feel()` idles, camera drift, boil); faces never snap (`emotions()` does squint + take + overshoot); Clawd BIG (medium shot u 20-28, close-up 40-70; tiny Clawd only for wide establishing); everything on the beat (`PROJECT.bpm`, `pulse()`, `beatN()`).
8. TRANSITIONS AT EVERY SEAM (brushWipe, iris/irisShape, whip pan with smear, match cut, cut on action, camera carry-through, fade/push). Plain cut only on action or a deliberate smash cut. Props arrive/leave on arcs.
9. ONE PIECE: STORYBOARD.md before code (logline "wants ___ but ___ so ___", world+palette arc, motif, emotion arc, shots with reads, transitions); ending rhymes with the opening; one world; screen direction consistent.
Principles to apply as numbers: anticipation (small opposite move first), squash/stretch keep volume (`sq`), slow-in/out (`ease`, `easeOut`, `backOut`; never plain lerp), weight, arcs (`arcPt`), overlap/follow-through (`spring`, `ring`), AVOID TWINNING (offset arms/eyes/crowd), exaggeration, strong key poses (read as silhouettes), show the thought (eyes move first), secondary action.
Frames are PURE FUNCTIONS of time: `fn(t, lt, dur)`; no state, no Math.random.

## API CHEAT-SHEET (full tables in the guide)
- Paint: `paint(pts,{wash,washOp,fill,fillOp,bleed,tex,hatch,ink,sw,br,curv})`, `inkLine(pts,sw,col,brush)`; shapes `rectPts ellPts rrPts starPts heartPts through ribbon`; `glow(x,y,r,col,a)`; `PAL`, `mixCol`.
- Time: `seg kf lerp clamp frac wob`, easings `ease easeIn easeOut backOut elasticOut`, rhythm `BEAT bpOf beatN pulse pulse2`, acting `jump take stroll spring ring arcPt onTwos` (onTwos = hold each drawing 2 frames, snappier hand-drawn).
- Camera `camBegin(cx,cy,zoom,rot)`...`camEnd()`, `toScreen`, `shakeXY`. Effects `brushWipe iris irisShape flash`; lettering `letter sfx` (avoid).
- Clawd: `clawd(x,y,u,opts)` opts pose (dx dy sq rot flip aL aR walk), view, face (eyes mouth lookX lookY squint blush gloom lid), tint, hat, emote, `draw/armL/armR` hooks for props. `feel(name,t)`, `emotions(t,[[t0,'bored'],[1.2,'surprised']])`, `turn`, `spinView`, `move(style,t)` / `dancer`.
- 31 emotions in 6 families (joy, sly, low, hot, alarm, mind), 24 eye shapes, 16 mouths, 15 hats, 16 emotes; add emotions in `EMO` (clawd.js).
- Scene file pattern: IIFE ending in `shots([[start, fn], ...])`, replace the `demo.js` script tag in studio.html with yours; set `duration`/`bpm`/`offset` in src/config.js.
- Review loop (cheap, do it): `--sheet=t1,t2,...` (contact sheet), `--strip=a:b` (EVERY frame of a moment), `--crop=x,y,w,h` (faces), `--crop-at` (follow a world point). Look at each image with Read; at least one sheet per shot, a strip for each key motion and each transition, a crop for every face that carries the story.
- Render: `--clip` (straight to mp4), or `--frames --workers=2` then `--encode` (resumable). Audio muxing exists but we use soundlab + scripts/assemble.py instead.

## SOUND for this style (feeds soundlab)
Wholesome/musical beds (musicgen styles with warm, sparse instruments), soft pitched foley on every acted beat (takes, pops, hops: "boing"/"pop" from assets/sfx), the take's `!` emote gets a short bright stinger, the brushWipe gets a soft whoosh/brush-noise, no voice. Set `PROJECT.bpm` to the soundtrack's bpm so idles and dances lock to the music: generate the music FIRST, read its bpm and first-downbeat offset from the musicgen result, then author the scene.

## GOTCHAS / HONEST LIMITS
- Slow without GPU (3-5 s/frame): plan 15 s clips, render overnight-style in batches, preview with 540-wide sheets only.
- p5.brush quirks: strokes at large world coordinates under zoom collapse (draw each shape around its own centre, edges <= canvas size); outline weight grows with zoom (scale `sw`); NaN in a point list throws a misleading OffscreenCanvas error.
- It is a mascot kit, not a general character generator: new creatures mean drawing new shapes with the same tools.
- I cannot judge the charm of the acting; the strips show motion structure, Joey's eyes decide taste.

## CREDIT
JohnHeibel/ClaudeAnimationBase (MIT), based on the music video "I'm Upping My P(doom)". p5.js and p5.brush (acamposuribe) are npm dependencies, not bundled.
