# MODULE: iart-ai motion skills (retention craft, motion principles, chat stories, explainers, b-roll, canvas films)

Source: iart-ai/motion-skills (index of 19 packs) + iart-ai/motion-design-skills + the packs cloned from it
(tiktok-video-skills, text-message-video-skills, kinetic-typography-skills, explainer-video-skills, b-roll-skills, javascript-animation-skills,
data-animation-skills, webgl-animation-skills, generative-illustration-skills, lower-thirds-skills). All MIT. Credit: https://github.com/iart-ai
Most of them are written for Remotion (React). In THIS sandbox we render with plain HTML + headless Chrome frame-stepping (see modules/hyperframes.md);
the CRAFT (numbers, structure, rules) carries over 1:1, only the code wrapper changes.

## WHEN TO USE
- Any short: use sections 1-3 (retention contract, motion numbers, cut rhythm) for EVERY video, 3D or not.
- Faceless text/chat stories (section 4), explainers / whiteboard / diagrams (5), talking-head b-roll (6), hand-drawn 2D canvas films (7).

## 1. THE RETENTION CONTRACT (short-form-video pack)
- ONE idea per video. Hook opens a loop in the first ~3 s, payoff closes it LAST. Never answer early. No "hey guys" intros, no fade-up from black.
- ~87 % decide to stay in 3 s. Distribution threshold ~70 %+ average view-through (Shorts ~73, TikTok ~78, Reels ~65). Fix the hook first, it gates the rest.
- Arc budget (20 s example): hook 0-1 s | setup 1-4 | body 4-17 (one idea per beat) | payoff/loop 17-20. Scale the BODY, never the hook (60 s = same 1 s hook).
- Hook patterns: open loop ("The real reason your X keeps Y..."), direct promise ("X in 30 seconds"), pattern interrupt (snap-zoom / whip / visual mismatch in frame 1),
  negation ("Stop doing X"), stakes ("This cost me $X"), listicle ("3 X, the 3rd one..."). ONE gap only; two hooks close neither.
- Hook text on screen by frame 1 (85 % watch muted). Frame 0 is the best frame.
- Pattern interrupt (cut, punch-in zoom, b-roll insert, SFX, caption pop, angle change) every ~2-4 s, UNEVEN spacing (metronome = boredom). ~58 % vs ~41 % hold vs static.
  Cheapest interrupt: punch-in scale 1.0 -> 1.12 on the cut (spring damping 13, stiffness 220), transform-origin 50 % 45 %.
- Loop: match last frame to first, or end on a sentence that feeds frame 0 ("...and that's why I never -"). Best loop length 7-15 s. A clean 8 s loop watched 3x = 300 % view-through.
- Retention-curve debugging: cliff at 0-2 s = weak hook; flat-then-drop = body too sparse (cuts 2-4 s); bump near end = people loop (tighten, shorten); spike = re-watched moment (front-load it).

## 2. MOTION NUMBERS (animation-principles + art-direction) - use these instead of inventing values
| Need | Curve | Duration |
|---|---|---|
| Enter | cubic-bezier(0.16,1,0.3,1) | 300-500 ms |
| Exit | cubic-bezier(0.7,0,0.84,0) | 200-300 ms (exit ~2/3 of enter) |
| Move (stays on screen) | cubic-bezier(0.65,0,0.35,1) | 300-400 ms |
| Branded pop / overshoot | cubic-bezier(0.34,1.56,0.64,1) | 400-600 ms |
| Loops only | linear | - |
- Micro 100-200 ms | UI 200-400 | hero/full-screen 400-800 | cinematic camera 800-2000. Double the distance/area -> +30-50 % duration.
- Stagger: lines 60-100 ms, words 40-70, chars 20-40, list items 40-80, dense grids 20-40; cap a group reveal at ~700 ms.
- 1/3 rule: nothing travels > 1/3 of the screen without an intermediate change; max 1/3 of elements move at once (rest hold / ambient).
- Anticipation 60-120 ms counter-move before the action; follow-through: attached parts settle 40-80 ms later; use arcs, not straight lines.
- Three layers always: primary (hero) / secondary (reacts) / ambient (slow drift). Flat motion = only the hero moves.
- Personality presets - pick ONE per video: Playful 150-300 ms, ease-out-back, 10-20 % overshoot | Premium 350-600, (0.4,0,0.2,1), 0 % | Corporate 200-400, (0.2,0,0,1), 0-3 % | Energetic 100-250, ease-out-expo, 15-30 %.
  Tone matrix: calm-soft = luxury; calm-sharp = tech/fintech; kinetic-soft = playful/kids; kinetic-sharp = hype/gaming. Never mix cells.
- Motion-language spec (fill once, reuse): easing family / base timing unit (e.g. 0.4 s) / transition family / stagger rhythm / intensity budget / hold discipline (>= 0.3 s stillness after each beat).
- Restraint: if a motion carries no meaning, don't animate it.
- Diagnosis: stiff = linear or symmetric ease on an enter; floaty = duration too long (-30 %); cheap = everything at once, one duration for all sizes; mechanical = no anticipation/follow-through/arcs.

## 3. CUT RHYTHM & SYNC TO MUSIC (beat-sync-editing)
- frames_per_beat = 60/BPM * fps (120 BPM @30 fps = 15 f). Cut on PHRASES (2/4/8 beats), biggest visual on the drop. Eighth grid 7.5 f for accents, sixteenth 3.75 f for hits.
- Personality -> cut: Playful every 4 beats syncopated | Premium 8-16 beats long holds | Corporate 8 beats | Energetic 1-2 beats at the climax.
- Default to hard cuts (90 %). Match cut (shared shape/position/motion vector) is the strongest transition. J-cut: next audio starts 4-12 f early. L-cut: previous audio trails 12-24 f.
  Whip / motion-blur transition ~6-10 f. Speed ramp lands on a beat. Cut DURING motion so the eye carries across the seam.
- Our musicgen already returns beat/bar times and snaps its drop to a requested second: use `meta.beats`, `meta.bar_times` as the cut grid (see modules/sound-studio.md).
- soundtrack skill rules worth keeping: mark a cut with a CHORD change, not volume (+3..5 dB with chord change reads clean; +7..10 dB reads as a jump scare);
  bring layers in one or two per bar (kick+bass together after a quiet intro measured +11 dB = startle; staggered by a bar +3.5 dB);
  a bar of near-silence before the payoff is the strongest beat in a short; do not thin the only bar before the first cut.
  Check: no step > +6 dB versus the previous second at a cut; cuts within +-100 ms (3 frames) of an audio onset. (vendor/js-canvas-animation/soundtrack/scripts/sync-check.mjs does this on an mp4.)

## 4. TEXT-MESSAGE / CHAT STORY SHORTS (text-message-animation) - high-retention FACELESS format
- Data first: messages[] = {from:"me"|"them", text, typingMs?, delayMs?, status?}; derive every timestamp from it (cursor += delayMs(def 500) ; typing before RECEIVED only; bubble pops).
- Rhythm: snappy delayMs 300-500, typingMs 500-900; suspense: typingMs 1500-2500 before the punchline. Read-gap after each bubble.
- Chrome must read as ONE real app instantly. iMessage sent #0A84FF (dark bg #1C1C1E), received #E9E9EB / dark #3B3B3D; SMS sent #37C24A; WhatsApp sent #005C4B, received #202C33 on #0B141A,
  ticks gray = sent, #53BDEB = read. Bubble maxWidth 74 %, padding 14x18, radius 22, tail on LAST bubble of a run, bubbles never touch the edge (gutter = "a phone").
- Bubble entrance: spring up from slightly below + small scale pop. Receipt ("Delivered/Read") fades in 300 ms after the bubble. Timestamp divider only per time block. Tapback pops 400 ms after its bubble.
- Auto-scroll: when the stack outgrows the view, glide it up (critically damped) so the newest bubble sits in the lower third ABOVE the compose bar. Keep clear: top 120 (status) + 150 (header), bottom ~360.
- SOUND is half the illusion: crisp pop/swoosh on send, softer ding on receive, optional keyboard ticks under typing. Our SFX: `pop`, `lib:ui-blip`, `ding`, `typing`, `lib:click` (soundlab). Schedule on the timeline, one cue per message at enterMs. Keep cues < 300 ms.
- Voice-over optional: Kokoro two voices (one per speaker) via voice.py; or no voice + music bed lofi/mystery.

## 5. EXPLAINERS, WHITEBOARD, DIAGRAMS, WRAPPED
- Script formula (shares of runtime): Problem 20 % | Solution 15 % | How 45 % | Payoff+CTA 20 %. Narration ~2.3 words/s (140 wpm); seconds = words/2.3 + 0.4 s breath; a no-VO beat needs >= 1.0 s.
  60 s = ~138 words; 30 s = ~69; 15 s = ~34. (Kokoro at speed 1.0 is ~2.6 w/s: use --speed 0.9 for explainers.)
- Pace by beat: Problem brisk, Solution one clear hold, How slowest (hold each step to read), Payoff hold the end card. One analogy for the whole video (from the viewer's world).
- Whiteboard draw-on: SVG path with pathLength="1", stroke-dasharray 1, dashoffset 1 -> 0, LINEAR (long strokes), hand image placed at path.getPointAtLength(len*k) minus nib offset; lift the hand between strokes.
- Diagrams: progressive disclosure (node -> edge draws -> next node), marching-dash connector with a travelling dot, bars grow from baseline, numbers count up and land on the exact value on the exact frame.
- Isometric 2.5D: axes 30 deg; extruded block = 3 faces with per-face shade (top lightest, left mid, right darkest); exploded view = layers separate on z with stagger.
- Wrapped (data recap) video: one row -> one video; big-number counter is the signature move; designed for the pause; centre 80 %, clear of top 12 % / bottom 18 %.
- Countdown: NEVER setInterval; remaining = total - frame/fps (ceil so "1" shows a full second). Same rule for every timer in a frame-rendered video.

## 6. TALKING-HEAD B-ROLL (b-roll-skills) - for when the user supplies a recording
Transcribe with word timings (we have no Whisper here - see GOTCHAS) then give each line a treatment: A speaker alone | B overlay (keyword/number/icon at the edges, one idea at a time)
| C cover (opaque full-frame motion scene, 3-8 s, for numbers, processes, 3+ parts). Open on A, close on A, no A stretch > ~8 s, return to the speaker between C stretches.
Timing per element: LEAD ~6 frames for context (axes, cards); SYNC to the spoken word for new facts (amounts, %, ranks); WAIT for the reveal word on punchlines.
On-screen text only uses words/numbers the speaker actually said. Never invent figures.

## 7. KINETIC TYPE (kinetic-typography)
Lock static type first (display line-height 1.1-1.2, tracking -1..-3 %). Granularity: line = premium, word = energetic, character = playful (short strings only).
Reveals: mask reveal (child translateY(100%) -> 0 inside overflow:hidden; the industry default), blur-in (12 px -> 0), clip-path wipe inset(0 100% 0 0) -> inset(0), char stagger 20-40 ms.
Per fragment 400-600 ms, total reveal <= ~800 ms. Animate font-variation-settings ("wght" 200 -> 800), not font-weight. Split AFTER document.fonts.ready.
Lower thirds (if ever needed): bar -> name -> role cascade 3-6 f apart, hold 3-5 s, enter 12-18 f ease-out (.22,1,.36,1), exit ~2/3 of enter, never hard-cut on/off.

## 8. 2D CANVAS FILMS "every frame drawn in code" (javascript-animation + soundtrack) - VENDORED: vendor/js-canvas-animation/
Second picture engine next to the 3D one: a single HTML file with window.draw(frame), window.FRAMES, window.FPS (+ optional window.CUES, window.SCORE Web-Audio score).
```bash
cd /tmp/work && npm i playwright-core --silent                       # once
node /ABS/vendor/js-canvas-animation/animation/scripts/render.mjs piece.html piece.mp4        # full render (H.264, even canvas size)
node .../render.mjs piece.html shot --stills 0,90,300                 # frames, or seconds: 2.5s,7s
node .../render.mjs piece.html sheet.jpg --sheet 1                    # contact sheet, 1 frame / s, stamped
node .../animation/scripts/layout-check.mjs piece.html                # text collisions (window.LAYOUT)
node .../soundtrack/scripts/sync-check.mjs piece.mp4 --cues-file piece.cues.json   # cuts vs audio onsets, startle check
```
Tested here: render.mjs --stills on templates/starter.html works (2 s) with the sandbox Chrome. Set canvas to 1080x1920 for shorts; draw() must be a PURE function of the frame number.
Rules: no rAF state / CSS animation / accumulated physics; hand-drawn wobble "boils" - change the wobble seed every 4 frames (~7.5 Hz), not every frame; build bodies from ellipses and rounded rects,
draw back-to-front explicitly, claim() every text box so layout-check prints CLEAN, hit points for every cut/action go in CUES. Read animation/references/{storyboard,techniques,character,qc}.md before a real film.
Use this engine for: poetic/ambient pieces, hand-drawn explainers, diagrams, anything that must look 2D. Use the 3D engine for the deadpan 3D-character look.
For the music of such films prefer OUR soundlab (richer, measured); window.SCORE is the fallback when the film must be one self-contained HTML.

## 9. OTHER PACKS - what they add (read their SKILL.md only if the job calls for it; paths in vendor/iart-motion-skills/packs/<pack>/skills/*)
- webgl-animation: threejs-animation (GLTF clip crossfade, instancing, camera lerp), particle-system (confetti/snow/sparks, curl-noise flow fields), shader-glsl (dissolve, displacement, glitch, chromatic aberration) -> usable as HTML pages in our frame renderer (SwiftShader WebGL works, slow for heavy shaders).
- data-animation: chart-animation (bar-chart race from CSV), animated-infographic, presentation-video. generative-illustration: slow poetic loops. ad-video / ecommerce: promo structure (problem-benefit-proof-CTA).
- tiktok lower-thirds + countdown-video: small overlays; digit-flip countdown reference.

## SKIPPED / GOTCHAS
- Remotion: needs its own Chrome download (remotion.dev blocked) - use `--browser-executable=/usr/bin/google-chrome` if ever used; our HTML frame-stepper replaces it. Remotion `<Audio>` / `@remotion/captions` / Whisper (`install-whisper-cpp`, model download blocked) -> use captions.py + voice.words.json for our own narration.
- Real transcription of a USER-SUPPLIED recording: no Whisper models reachable (Hugging Face blocked). Ask the user for a transcript or SRT; captions.py can align by syllable weight only for text we synthesised ourselves.
- iArt MCP / AI music (Lyria via OpenRouter) / talking-head generation / AI video: need accounts or keys -> skipped.
- After Effects skill (expressions, MOGRT, Lottie export): AE not available; the expression idioms (wiggle, loopOut, inertial bounce) are reference only.
- Safe zones: iart says bottom 320 (TikTok Ads 370), top 120, right 120, universal box centre 900x1400. OUR rule (stricter, from HyperFrames' 9:16 check, one master for every platform): all TEXT inside x 120..888 (780 wide below y 840, where TikTok's action rail widens) and y 288..1248; captions centred at x 504, 58 % height, text bottom <= y 1248; faces/key subjects inside x 90..990, y 260..1560. Only texture/decoration outside.

## VENDORED AT (added in the final sync)
`vendor/iart-motion-skills/packs/<pack>/` (14 packs: ad-video, b-roll, data-animation, ecommerce-video, explainer-video, generative-illustration, javascript-animation, kinetic-typography, lower-thirds, talking-head, text-message-video, tiktok-video, webgl-animation, youtube-video: SKILL.md + references + scripts), `vendor/iart-motion-skills/motion-skills-index/` (the index repo) and `vendor/iart-motion-skills/motion-design-skills/`. Media files (mp4/png/jpg/gif/fonts) were left out to keep the skill light; everything else is intact. Pack SKILL.md files are Remotion-oriented: translate to our HTML frame-stepping engines as described above.
