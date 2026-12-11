# MODULE: motionvideo.xyz (cinematic app/UI demo shots + a real sound-design pipeline)

Source: https://github.com/motionvideohq/motionvideo.xyz (MIT, (c) Aniket Pawar). A website + Remotion "launch film" + one agent skill (`cinematic-shot`) + a very well documented audio pipeline.
Vendored: vendor/motionvideo/cinematic-shot/ (SKILL.md + references/look.md + shot-list-example.md) and LICENSE. The website/pnpm/Cloudflare/Hono/billing parts are product code - irrelevant, skipped.

## PURPOSE
Two things worth having: (1) the look and shot grammar for "software shot like a film" (product / app / website demo shorts), (2) how a pro sound-design spec is organised
(sample pools, rules per cue kind, music cut to a drop, bus automation, loudness ceiling) - we mirror that idea in soundlab's cue sheet.

## WHEN TO USE
- A short that shows an APP, WEBSITE, DASHBOARD, TERMINAL or AI chat (tech/creator/startup niche, "I built this in a day", "this prompt does X"). Not for character skits.
- When designing the SOUND of any short: copy the layering discipline in section 3.

## 1. CINEMATIC-SHOT, condensed (read vendor/.../look.md for exact CSS values before building)
Build the UI as an HTML page (real-looking, DENSE believable data: 12 plausible issues beat 3 grey placeholders), put it on ONE plane inside a CSS 3D camera, render frame by frame (pure function of time).
- Story first: 4-7 things that happen in order, ONE payoff moment, concrete demo content, one line of copy (name + tagline <= 5 words), end on a still logo.
- Stage by the product's real theme: dark product -> black void (#000), slab lit by a soft pool that follows the subject; light product -> high-key studio (#eae7e2 ground graded ~#E3E0DB, white slab, 14 px radius, shadow 0 26px 40px /.18 + 0 1px 6px /.1). Never fake a theme, never recolour the UI.
- Camera: UI plane tilted back 30-50 deg (pitch), in-plane roll 10-20 deg (flip sign every cut), yaw +-5-15 deg, perspective ~1100-1500 px at 1080p-wide frames (near text 1.4-1.8x far text). Order: rotateZ(roll) -> rotateX(pitch) -> rotateY(yaw) -> scale. WIDE payoff shot = near-frontal, pitch 8-12, no roll.
- Scales (magnification at focal point): extreme macro 5-7x (one tab/button), macro 2.5-4x (a line of typing), medium 1.5-2.5x (a panel working), wide 0.8-1.1x (payoff only). Rasterise at the magnification (never upscale a 1x bitmap).
- Depth of field: razor-thin focal band (1-4 text lines sharp), heavy bokeh elsewhere; rack focus 0.4-0.8 s when attention moves. Finish: motion blur (180 deg shutter, 4+ sub-frames) + fine film grain.
- Camera move: ONE continuous, motivated drift per shot (track 3-10 % of frame width, push 1-5 % scale, turn 0.5-4 deg); linear or short ease-out arrival then constant slow drift; never eases to a stop, still moving at the cut; no handheld shake.
- Edit: HARD CUTS ON THE ACTION, no metronome. Shot length follows the action: process shots (typing/streaming) 5-9 s, punctuation shots (tab/button) 2-3.5 s, alternate. Action starts 0.3-0.8 s into the shot, hold result 0.5-1 s.
  Original film is 45-55 s with 8-10 UI shots; FOR SHORTS compress: 15 s = 4-5 shots (1 macro hook, 2-3 process, 1 wide payoff) | 30 s = 7-8 | 60 s = 10-12 with the wide shot held back for the payoff.
- The UI acts by itself: no mouse pointer. Typing 12-13 chars/s with caret (identifiers become chips); streaming text resolves line by line (stipple -> glyph over ~0.5 s, 0.1 s stagger per line); appear = fade+rise through small blur, ease-out 0.3-0.5 s, no overshoot.
- Don't: cold opens/title cards, callout arrows, dissolves between UI shots, everything in focus, flat frontal close-ups (except the payoff), camera shake, glows/flares, animated logo reveal.
- SHORTS ADAPTATION (conflicts with the original, our rule wins): the original forbids captions and music (premium-product sizzle). For TikTok/Shorts we DO add the hook line on screen by frame 1 and word-pop captions (scripts/captions.py), keep captions in the safe zone, and may use a quiet bed;
  keep the foley discipline (every visible action gets a cue).

### How to render it here (no Remotion)
Write the film as ONE HTML page exposing `window.frame(t)` (set CSS variables --tx/--ty/--pitch/--roll/--yaw/--mag + the UI state for time t, return nothing) and shoot it with the frame stepper in modules/hyperframes.md
(Chrome headless screenshot per frame at deviceScaleFactor 1, 1080x1920). Motion blur = render 4 sub-frames per output frame and average them with ffmpeg (`tmix=frames=4`) - only for hero shots (cost x4).
Software rendering of CSS 3D + blur filters is slow (~1-2 s/frame at 1080x1920): use `--fast` previews at 540x960, final at 1080x1920 in resumable batches.

## 2. THEIR REMOTION HELPERS (ideas to port, tiny)
`useTypewriter(text,{cps:20})` (count = floor(frame/fps*cps)), `useStateTransition(steps,default,speed,defaultDuration=8)` (state machine on frame, progress 0..1 between states, later tie wins),
easings out=1-(1-t)^3, in=t^3, inOut=cubic; springs snappy {damping 18, stiffness 220, mass .7}, soft {14,120,.9}, bouncy {10,180,.8}. Write them as 20 lines of plain JS in the film page.

## 3. SOUND-DESIGN PIPELINE (apps/videos/audio/sounddesign.json) - the part to copy
- Cue list is DERIVED from the timeline (write-cues.ts -> cues.json: id + frame for every action: "product:search:key:3": 535.98). Sound is generated from the same data as the picture, so they cannot drift. -> In our stack: every film/page writes `cues.json`, and a tiny script converts frames to soundlab sfx entries (t = frame/30).
- Sample POOLS with several takes (3 keypress takes cycled with +-1.5 dB jitter) - a single repeated sample sounds fake. A space bar = same sample pitched -1.5 st +1 dB.
- RULES per cue kind: pool, mode (fixed|cycle), gain_db, jitter_db, pan (cue-position pan x0.6 for whooshes), align (attack|peak). Our mixer: use `seed` variation and `pan`; vary `seed` per repeated hit.
- One click voice for the whole film, one level for all presses. A landing sound = the same pop pitched -4 semitones so it reads as weight. Norm peaks per sample (-9 .. -14 dB) then place with gain.
- MUSIC cut so the DROP lands on the logo/mark; start at the last two bars of the breakdown under the cold open; stop one beat early; "the next downbeat after a beat of air" for the final button. (soundlab: make_music(drop_at=...) does the snap for you.)
- BUS AUTOMATION for dialogue/UI readability: music -3 dB under screen recordings, -10 dB under typing, back to 0 afterwards, -8 dB under the outro; ramps 150-300 ms. Our mixer ducks under VOICE automatically; for typing/UI-focus use `music.gain_db` + a second music segment or the `arc` parameter.
- Master: -14 LUFS web, ceiling 0.77 linear (= -2.3 dBFS) "leaves room for the AAC encode", no glue compression. We measured the same problem: ceiling -1.0 dBTP gave -0.9 dBTP after AAC -> soundlab default is now -1.5 dBTP.
- Licence audit table for every file in the film (id, licence, verified, credit). Do the same: assets/sfx/LICENSES.md lists ours (CC0). Never ship a track whose licence needs a credit unless the credit goes in the description.

## 4. EARSHOT (found via this repo's CREDITS.md and audio/forge_sfx.py) - NOT INSTALLED
Their SFX come from Leon Lin's `earshot` (https://github.com/Leonxlnx/earshot, MIT): a catalogue of 922 code-rendered sound designs (UI, foley, ambience, game, drums, film), "ready-made sets", `earshot make "<words>"`,
`earshot build` (recipes from recorded parts), listening/audit tools. NOTE: the PyPI package named `earshot` is a different project (voice-activity detection) - install ONLY from GitHub.
STATUS: the install (`pip install "earshot @ git+https://github.com/Leonxlnx/earshot"`) was refused by this session's permission check, so it is untested. If the owner approves, test it in a venv and wire `earshot make` as a fourth SFX source next to
soundlab synth + assets/sfx recordings (see modules/sound-studio.md). Until then soundlab (30 synth + 103 recorded CC0 + beds) is the sound source.
Their `forge_sfx.py` needs CC0 references fetched through Openverse (network) - skipped regardless.

## GOTCHAS / SKIPPED
- Music in their film: a Mixkit track (licence: mixkit-music, credit not required but file not redistributable) - blocked here and not used.
- Website app (TanStack/Hono/Cloudflare), MCP server, Pro prompts/moves catalogue (paid), sponsor/billing docs: irrelevant.
- The skill assumes a browser-recorded real site (section 6 of the SKILL) - we can screenshot a REAL public site via Chrome only if it is reachable through the proxy (most are blocked); rebuild the UI as HTML instead.

## CREDIT
motionvideohq/motionvideo.xyz (MIT). Earshot: Leonxlnx/earshot (MIT) - referenced, not bundled.
