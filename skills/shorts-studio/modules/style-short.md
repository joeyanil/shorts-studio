# MODULE: style-short (animated 3D story Short in a channel's STYLE, built in code, improved in measured rounds)

Source: https://github.com/kelano86/style-short (see vendored LICENSE). Vendored in full: vendor/style-short/ = SKILL.md (210 lines), references/{engine,loop,sound,story,yours}.md, kit/ (a Remotion + three.js project: engine/{core,cast,paint,sky,fx2,vfx,fireball,util}.ts, films/starter (template) and films/mill (54 s worked example, ~4,400 lines), Captions.tsx, SpeedLines.tsx, fonts Archivo Black + Inter (OFL), scripts: render/stills/side/mix/words/sfx/tighten/cutspots/look/music/voice/sheet).

## PURPOSE
The closest thing in the whole collection to Joey's top priority: a viral "story explainer" Short with flat cartoon characters (big white round head, thick ink outline, stick limbs, small textured torso) standing in PAINTED 3D sets, a flying camera, ink lines, depth of field, motion blur and one-word captions. Plus a method: reverse a style from 3 videos, split "keep their rules / make the rest yours", write an original story, build, then loop render -> measure -> look -> fix the biggest gap.

## WHEN TO USE
- Joey wants a 3D cartoon story Short (15-60 s) with narration (explainer/"why X banned Y"/historical-absurd story) and flying camera. Complements engines/three3d (our deadpan white-head SKIT engine with film files): pick by format.
  - three3d = dialogue skits / deadpan reactions, character close-ups (RicksClips look), our own faces/sets/cast.
  - style-short kit = narrated story with places, crowds, camera flights, weather and set pieces (fire, blast, snow), captions one word at a time.
- Reference-driven work ("make it like this channel").

## TESTED HERE (sandbox)
`cp -r vendor/style-short/kit proj && cd proj && npm install` (277 packages, 14 s). Patched stills.mjs and render.mjs: `REMOTION_GL` (default angle; USE `swangle` here) and `CHROME_BIN` (system Chrome, no 130 MB download):
`CHROME_BIN=/usr/bin/google-chrome REMOTION_GL=swangle node scripts/stills.mjs 450 --id Mill --quality 0` -> a correct, good-looking 1080x1920 frame (cast, painted set, ink, light shafts, caption) in 20 s wall time (35 s with startup). Full renders are NOT timed: expect many seconds per frame with motion blur (quality 1 = several subframes); plan 15-30 s films in resumable ranges (`render.mjs --from --to`), concurrency 2, previews with `--quality 0`. (Our own three3d engine measured 450 frames at 540x960 in minutes in fast mode: compare before committing to a long film.)

## THE STEPS (SKILL.md has them in full; here what matters)
1 Set up project from kit (never copy node_modules; do NOT run `npm audit fix --force`: it moves Remotion off the pinned version). `npm run typecheck`, then a still of the worked example.
2 Reverse 3 videos of the channel with modules/reverse-video.md (light mode here; ask Joey for the files) -> STYLE.md targets (story shape, picture, edit, captions, sound, world), tagged measured/seen. Say plainly what the kit cannot match: its cast are FLAT 2D rigs in 3D sets; a channel with soft 3D PEOPLE will not look the same (their cold test scored 4/10 on look while matching on numbers).
3 TWO PILES (references/yours.md): KEEP = pacing, story shape, narrator words-per-minute, caption timing (not font), camera behaviour, mix (bed level, effects/min, loudness), finish (detail/contrast/motion blur). YOURS = characters, world, colours, fonts, music, voice: ASK Joey (one short question each, 3 suggestions unlike theirs if blank), never fill from their video. Write PILES.md.
4 STORY (references/story.md): beat map table (hook strange claim acted out in the first second / stakes / foil acts / escalation / false win / THE TURN ~2/3 in / explainer / twist+button), word budget = length x wpm (54 s = ~196 words at 200-220 wpm, talking ~99 %), every line must be ACTABLE, list the places, true facts checked and invented parts said so, end the way they end (statement not question if theirs are), pay off the hook's claim out loud. Show script + word count + length and WAIT for OK.
5 VOICE: Joey's own recording (best) timed with words.py (needs whisper: BLOCKED here -> use OUR Kokoro voice from engines/soundlab/voice.py, which gives estimated word timings, write them into words.json yourself) or ElevenLabs (not available). Set pace by words-per-minute WHILE TALKING; pauses count too (`tighten.py --close`, max stretch 1.15, listen before trusting numbers).
6 BUILD v1: copy `src/films/starter` -> `src/films/<name>`, add to films/index.ts; film.ts `W` table = `at('<word>')` from words.json (every shot and action time derives from W so a re-take moves everything); world.ts sets; `new Actor({...})` per character; Looks (DAY/NIGHT/ROOM; mill has INT_DARK/MACRO); shots with `cam(t)`, `act(t,f)`, dissolve (9 frames, place changes only), `join/joinAt` to merge shots into one camera move (a cut per line measured 36 cuts/min vs the reference's 5.5-21), snap zooms (fov, `easeSnap`, cap blur with shutterMax), handheld, drift, shake. Captions from words.json (words per caption, position, lead, font in FilmDef).
   Traps: sky draws mill's castle (`uRanges` = 0 elsewhere); cast are billboards lit only via the look's `tint`; frame is narrow (stage in depth, not side by side); textures need UVs in metres; depth of field off unless a shot sets `aperture`; labels need `depthWrite:true` or DoF blurs them; keep the machinery (looks, shot fields, camera helpers, motion blur, ink pass, grade).
7 THE LOOP (references/loop.md): per round: render what changed -> measure OUR MIX with the same tool/settings/new folder -> look beside theirs at the same beat -> name the SINGLE biggest gap -> fix one thing -> check nothing else moved (colour!) -> log in REVISIONS.md (gap, fix, numbers) -> score look/motion/pace/captions/sound/story every few rounds ("Claude scored it"). Rules that saved hours: same meter same stem; full-size renders only for grading trims (pixel-sized particles differ at half size); per-second profiles not averages; move brightness with GAMMA, blacks with LIFT, not exposure; keep originals of processed audio; never let a number decide how the voice sounds; as many effects as theirs, no more; loudness is not a gap (-14 LUFS); log what was tried and rejected.
   Unattended: no voice stretch > 1.15, EQ within +-3 dB, no re-takes; keep a "For you to judge" list.
8 HAND BACK: final + v1 + score history, the judge-list, honest gaps with numbers, "what Joey must judge by ear and eye", both piles with where each item landed.

## CONFLICTS WITH OUR RULES (ours win)
- SAFE ZONE: the kit's captions sit around y ~ 70 % (about y 1350 in the tested still). Our caption bottom edge must be <= y 1248 and centred at x 504 / 58 % height: change `Captions.tsx` position when building any film. Faces inside x 90..990, y 260..1560.
- LOUDNESS: their mix.py default ceiling -1.0 dBTP: set `ceiling_db` to -1.5 (AAC adds ~0.1). LUFS -14 matches.
- SOUND: we generate music/SFX with soundlab instead of ElevenLabs (cost + not available): feed `sound.json`-style cue lists into engines/soundlab (their sound.json events: file, peak time, peak offset, gain, trim, fade; times can reference WORDS like `"went+0.12"`; our cue sheet uses seconds, so convert via the words table).
- VOICE: Kokoro (offline) instead of ElevenLabs. Joey's own voice is still better: ask once.
- "Never copy their characters/lines/music/fonts": same in our skill. Cast, world, colours, fonts, music are Joey's.
- Time: their loop ran hours; here sessions are interactive. Do 3-6 focused rounds at a time and show contact sheets (`vendor/style-short/kit/scripts/sheet.py`, `side.py`) to Joey.

## SOUND (references/sound.md, condensed)
Bed = one steady instrumental from first frame to last, under the voice the whole time, set by MEASURED bed-under-voice (reverse-video's meter; start 20-22 LU, their own testing: LUFS alone left the bed 6-10 dB too quiet unnoticed for 131 rounds). Effects: as many as theirs, peak on the action frame, under the music. Music cues in ElevenLabs drift (fade in/out): ask for +10 s, find the steady part, loop on a bar line with 0.25 s crossfade: our musicgen makes exact loops, no such trouble.

## REBUILD IN A NEW LOOK (references/yours.md)
Same shots/camera/timing/voice, different frame: new cast class with the same interface (`put`, poses), a pass swapping set materials, a new grade; change cast + materials + palette + grade TOGETHER (felt puppets on the old world read as the same film). Re-measure the keep pile after (must not move). Stop-motion look steps from the frame's own time (not the blur subframe's).

## HONEST LIMITS
Flat cartoon rig, not the soft 3D people of some channels; no GPU -> slow full renders; no voice timing without whisper (use our estimated timings or Joey's transcript); Claude cannot hear: the voice and music wait for Joey's ears.

## CREDIT
kelano86/style-short. Fonts Inter and Archivo Black (OFL) in kit/public/fonts.
