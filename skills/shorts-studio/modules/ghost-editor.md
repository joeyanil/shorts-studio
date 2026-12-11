# MODULE: ghost-editor (talking-head reel editor: take selection, 19 named styles, sound-vs-voice rules, QA, "taste" memory)

Source: https://github.com/kurbaitaev/ghost-editor (MIT). Vendored: vendor/ghost-editor/ = SKILL.md (514 lines, the full pipeline), references/ (broll, cutout-fx, reel-json, sound-and-memes, styles, take-selection, reference-study-prompt), recipes/ (19 style recipes with SYSTEM.md, README, catalog.json, house.json, generators), scripts/ (99 files), styles/ (7 presets), templates/ (fonts Geist, Inter, Inter Tight, Playfair, Montserrat, Oswald, Unbounded, JetBrains Mono, Caveat as OFL woff2; briefs; vendor shaders), examples/, tools/, tests/, library/{luts,music manifest,models}, docs/{PLAYBOOK,HOW-IT-WORKS,INSTALL,THIRD_PARTY}, people-rules*.json, taste.json, LICENSE.
Left out: docs/media (16 MB gifs), Mixkit-sourced sound files (not redistributable; manifests only).
Its 27 CC0 reaction/foley sounds ARE bundled by us: assets/sfx/ghost-cc0/ (+ manifest.json with Freesound source per file). See SOUND below.

## PURPOSE
A complete editor for a TALKING-HEAD phone recording: pick the best take of each sentence, trim pauses on word times, captions that never cover the face, motion scenes on the spoken words, sound effects mixed RELATIVE TO THE VOICE, B-roll with strict rules, a measured QA, and a memory of the user's corrections. Great as a source of editing discipline for ALL our shorts, even the ones with no real face.

## WHEN TO USE
- Joey hands over a raw talking-head video (retakes, pauses) or a script he recorded: "edit this", "make a reel", "pick the best takes", "remove the pauses", "add captions/SFX", "make it look like this video", or names one of the styles below.
- Planning the SOUND and QA of any short: its voice-relative SFX levels, density and meme-sound rules (section SOUND) apply to our own character skits too.
- NOT for landscape screen recordings, NOT for character animation (use engines/three3d), NOT for the no-footage "wordless" cartoon.

## HONEST STATUS IN THIS SANDBOX (nothing here was run end-to-end; read before promising anything)
The repo is built for Joey's Mac + Claude Code + paid/keyed services. Here:
| Needs | Status in this chat sandbox |
|---|---|
| Whisper transcription (`transcribe.py`, `islands_tx.py`) | BLOCKED (Hugging Face weights). Ask Joey for the transcript/SRT or script; word times can be estimated from voice activity (below) |
| Gemini key (B-roll people/line checks, take audit, `reference_study.py`) | NOT AVAILABLE. Skip; do the checks by looking at contact sheets with Read |
| ElevenLabs (narrator) | NOT AVAILABLE: use our Kokoro voice (engines/soundlab/voice.py) |
| BiRefNet person matte, DeepFilterNet, ClearerVoice, silero-vad venvs | Not installed; each needs model downloads from HF/GitHub-release. `setup_*.sh` are included; try `pip install` of mediapipe/opencv for face tracking only if the footage is supplied |
| HyperFrames render (`build.mjs`/`hf.sh`) | Works (our modules/hyperframes.md): the recipes' output IS HyperFrames compositions. Version pin in scripts/HF_VERSION (ours is 0.10.19: check compatibility before using their builders) |
| macOS Vision OCR, Apple GPU decode, mlx-whisper | Not on Linux: use tesseract if installed, or look at frames |
| Agent tool (one fresh helper per reel) | NOT used: Joey told us to work alone, no subagents |
So in-chat, treat ghost-editor as: (a) a rulebook, (b) a library of style recipes/code to adapt, (c) a QA checklist. Use ffmpeg-skill (modules/ffmpeg-skill.md) for the actual cuts and our captions.py for captions.

## THE PIPELINE (kept; vendor/.../UPSTREAM-SKILL.md has the commands)
prep (1080x1920 30 fps, voice at -16 LUFS BEFORE any SFX) -> transcribe the WHOLE recording -> face_track (captions/cards avoid the face) -> choose takes -> plan beats (reel.json) -> build -> APPROVAL GATE (contact sheet: a frame at every cut and beat; WAIT for the user's yes) -> preview render (720x1280, ~4.5 Mbit) -> WAIT for OK -> final render -> QA (max 3 fix rounds) -> deliver (-14 LUFS / -1.5 dBTP) -> log taste.
In chat the gates become: show Joey the contact sheet / key stills with SendUserFile and wait; never render the slow final before he approves the look.

## TAKE SELECTION (references/take-selection.md, adapted from mariagorskikh/talking-head-reel MIT) - the part worth memorising
1. Get/reconstruct the script and number its sentences. Tag each transcript segment with its sentence number or `x` (restart, "okay again", abandoned).
2. Per sentence pick the take that matches MEANING (live wording is usually better), is fluent, has no inner stumble/filler, and is LATER (people warm up). If 5-6-7-8 come in one breath, keep the RUN as one take: one cut instead of four.
3. Cut on WORD times, never segment times: `a` = first word start - 0.10..0.15 s; `b` = last word end + 0.20..0.30 s, never past the next word. Meme sound after a line: end the take 0.6-1 s after the last word so the sound has air. A suspiciously long word (3 s "but") hides the real sound: locate it with silencedetect.
4. Pauses > ~1 s inside a take: cut + snap zoom. Pauses < 0.5 s stay (rhythm). Lines never said never appear (not as captions or cards); report an undelivered joke in the handover.
5. Glances are part of talking: only cover real look-aways (> 0.5 s or head turn > 12 deg), cheapest fix first: trim, tight-crop punch, hold the graphic, framed insert, full-screen stock last. (One audited reel hid 31 windows, speaker on screen 33 %: never do that.)
6. Whisper smears long raw takes with hidden restarts: use speech ISLANDS from voice activity (`vad_pauses.py --min-pause 0.3-0.35`), transcribe each island separately, refine to RMS onset/offset (> -37 dB), `a` = onset - 0.07, `b` = offset + 0.12, re-transcribe the assembled cut for captions and audit it. Cutting picture and voice separately: snap BOTH to the frame grid at the same times or the voice drifts early (43-54 ms by the end of 23 pieces).
Target length 45-75 s in their world; for us 15/30/60 s: take fewer, tighter takes.

## STYLES (docs/PLAYBOOK.md + references/styles.md; every recipe has SYSTEM.md = thesis, invariants, house look, slots, planning procedure; READ IT before building that style)
Presets (styles/*.json): clean, editorial, meme, cinematic, launch, kinetic, pop. Caption templates: hype, explosive, line-focus, neo-minimal, karaoke-fill, highlighter (scripts/lib/caption-templates.mjs, metrics.json). Kinetic type textfx: hook, drum, scramble, flipstack, headline(+swap), spring (scripts/lib/kinetic.mjs). Shader backgrounds, emoji pops, film LUTs, transitions (xfade easing), BiRefNet cut-out effects (bg-swap, blur, spotlight, sticker, neon outline, clones, pop).
Recipes (19): Clean OS, Vector explainer (no footage), RESULT + Face RESULT, Whiteboard (split screen), POV montage, Seoul list (voice-over list over 1.4 s B-roll), stan style (needs real screen recordings), Kinetic doc (B&W + one red), Step Deck (numbered tips), Product page, Tactile paper (8 fps stop-motion), Caption News, News Package, Telestrator, Halftone Dossier, Swiss Grid, Data Story (real sourced numbers only), Hologram HUD. Five (caption-news, news-package, telestrator, halftone-dossier, swiss-grid, data-story, hologram-hud) are ported from lemo-opuscar: see modules for that repo (avoid duplicate work).
Rules: pick style by the speaker's ENERGY more than topic; never mix two styles' signature moves; one fixed house look per style (house.json) with small variation per reel; "a style is a SYSTEM, not a template"; new components every reel (components.py plan/check) so reels in a style don't look the same; calibration from 6 top reels: 113 of 119 transitions are HARD CUTS, median shot ~3 s, audible SFX 0.4-0.9 per 10 s on graphics (not on cuts), B-roll 20-35 % of runtime. DEFAULT TO RESTRAINT.

## SOUND: the part we adopt into soundlab (references/sound-and-memes.md)
- Why their old kit failed (and ours must not): sine blips set against a quiet voice then lifted ~10 dB into a limiter -> hits louder than the voice and squashed; thud below phone speaker range.
- Fix = (1) fix VOICE loudness first (-16 LUFS in prep, ours is the mixer's voice level), (2) real or well-made sounds peak-normalised once, (3) set each hit RELATIVE TO THE VOICE by role: ui -14 dB, whoosh -12, impact -8, meme -3 dB vs the voice p95 peak (p95 of 50 ms windows over kept words), (4) round-robin variants so a row of chips never machine-guns one sample, (5) QA renders an SFX-only stem and prints every hit vs voice, (6) never add gain after the mix.
- Density: 6-12 subtle sounds/min (pops, whooshes on cards) and 1-3 meme sounds/min; never the same meme sound twice; leave cuts dry (a "tap on every snap" is wrong); text slam = whoosh leading into an impact ON the frame; a meme sound goes in AIR after the punchline word, in the pause; trim rips with `maxlen 0.85, fade 0.3` so the tail is gone before the next word; music ducks under every spoken line and almost disappears under a freeze-frame.
- Loudness: their QA -16 +/-1.5 LUFS, TP <= -0.5 on the reel; delivery -14 LUFS / -1.5 dBTP (two passes, video copied). Same as ours.
- Meme sounds from YouTube rips are other people's media (fine on IG/TikTok reactions, RISKY on YouTube Content ID): say so if Joey mentions YouTube. We do not use rips.
- NEW ASSET: assets/sfx/ghost-cc0/ (27 CC0 files, Freesound, each hand-checked): meme/reaction = deep-boom, vinyl-scratch (record scratch), error-beep, metal-clang, dark-sting, piano-sting, group-ooh, gong-hit, cricket-chirp (awkward silence!), air-horn, huh-voice, wow-voice, bike-honk, whip-crack, tada, glass-break, cartoon-zip, oof-voice, oh-no-voice, violin-sad; riser/swell = riser-short, swell-short; foley = paper-flip, paper-riffle, wood-plane; whoosh-reverse; impact glitch-hit. manifest.json has tags like punchline/reveal/awkward/fail. Use in soundlab cue sheets as `file:assets/sfx/ghost-cc0/cc0-<name>.wav` (tested: vinyl-scratch 0.45 s, deep-boom 2.5 s, cricket-chirp 2.8 s, oof-voice 0.27 s all load as 48 kHz stereo).
  DEADPAN-SKIT PAIRINGS (our top priority look): the awkward beat after the punchline = cricket-chirp low, or nothing; reveal = deep-boom (trim to 0.85 s) or dark-sting; "wait what" = vinyl-scratch + 0.3 s of silence; a fail = metal-clang / glass-break / oof-voice; bad joke = bike-honk. Always in the AIR after the word, never on it.

## B-ROLL / PEOPLE RULES (references/broll.md; condensed)
User's own footage first, then stills in one frame language (polaroid/card/collage), stock video last and only INSIDE a frame; talking heads: full-screen B-roll <= 25 %, face on screen >= 65 %, <= 3 inserts/min, each insert shows the line it sits on; never grade the speaker's face (inserts conform to the plate, never the reverse); fewer B-rolls; one shot per idea (a spoken list becomes typography, not three 0.5 s clips). `people-rules.json` is EMPTY by default: ask Joey once whether his channel needs rules; never invent them. Sources here: only what Joey supplies (stock sites blocked).

## QA CHECKLIST (their render_report/broll_qa, as numbers to check by hand or with ffmpeg-skill)
streams + duration, A/V alignment (lengths within 40 ms), loudness, black frames, frozen speaker, silences > 0.8 s inside speech, caption safe area, caption size >= 48 px and contrast >= 3:1, nothing over a face, first 1.5 s strong, SFX levels vs voice, plate covers the WHOLE reel (hold the last frame with tpad so the tail is not black at the loop point), HDR output not allowed, hyperframes render as a tracked job. Fix rounds <= 3, then show Joey the report.

## TASTE MEMORY (adapt to chat)
Every time Joey corrects an edit decision ("too many zooms", "that sound is cheesy") fix the reel AND record it in his words (`taste.py add "<what he said>" [--metric ... --max ...]`, `taste.py prompt --style <style>` before planning). In OUR skill: keep a `taste.json` next to the project and read it first. Only his own words are `from: user`; rules learned by Claude are `from: skill`. Taste is a prior; the reel wins.

## HOW TO USE THE RECIPES HERE
1. Pick the style by energy; read `recipes/<style>/SYSTEM.md` and README fully; copy its `example/` and adapt (generators are small, built on scripts/lib/facereel.py).
2. Their output is a HyperFrames composition (HTML, GSAP paused timelines). Render with our hyperframes module. Fonts are in templates/fonts (OFL woff2): copy them in locally, no Google Fonts needed.
3. Check the style's PREREQUISITE (stan needs real screen recordings; cinematic needs one consistent world of footage) and say what is missing; never fill the gap with stock.
4. Vertical + safe zone: their platform-safe-area logic exists in the placer; in our skill the zone x 120..888 / y 288..1248 wins (verify with a still).

## GOTCHAS (from their audit of 29 reels)
Forced covers on every glance; full-screen stock strangers 15-44 b* colder than the plate; one 0.5 s clip per noun; static graphic scenes; small low-contrast captions on a light hoodie; panels opening over the face; stan without screen recordings; Seoul list with unrelated posed stock models. HyperFrames: anything tweened more than once uses `fromTo` with explicit values; grow SVG with `attr`, not scale; every `<video>` needs an id; per-letter/shader motion is a pure function of timeline time; animated emoji are WebM video, never APNG. Light accent colours need dark text (`brand.onAccent`). No em dashes in on-screen text.

## CREDIT
kurbaitaev/ghost-editor (MIT); take-selection adapted from mariagorskikh/talking-head-reel (MIT); five style recipes ported from lemo-opuscar (MIT, LICENSE files in recipes); fonts OFL; Paper Shaders Apache-2.0; CC0 sounds from Freesound (sources in assets/sfx/ghost-cc0/manifest.json).
