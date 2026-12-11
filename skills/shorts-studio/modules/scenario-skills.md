# MODULE: scenario-skills (scenario-labs/skills: kinetic type films, motion loops, text overlays, colour grading, storyboards...)

## PURPOSE
185 agent skills written for the paid Scenario cloud (MCP server: image/video/audio generation). Most of them just wrap that service and are NOT usable here (no connector, no account). But a core set is CODE-DRIVEN and runs in our sandbox with Chrome + ffmpeg + Node/Python. Those are vendored in `vendor/scenario-skills/skills/`; everything else is listed in `vendor/scenario-skills/INDEX-all-192-skills.md` (one line each) so a future Claude can see what exists.
Where a step says "generate with Scenario", replace it: music/SFX → soundlab (`modules/sound-studio.md`), pictures → our own drawn/3D/CSS art, uploads from Joey, or Kenney/KayKit assets; skip the step if it is optional.

## WHAT RUNS HERE (vendored, MIT)
| skill | what it gives us | needs |
|---|---|---|
| `scenario-kinetic-film` | A "film" is a spec of 14 scene blocks on the BEAT GRID of a song: huge kinetic type (Words with 6 styles: slam, punch3d, stack, pair, split...), strike, graph, hero, prompt, stretch, fly-through, counters, rewind, picture cut-in, logo end card. Every frame is a pure function of time; renderer averages sub-frames for real motion blur; `finish.py` gates: <=40% still frames, no still stretch >0.6 s, median motion >=2.5 px/frame. Tools: new_film.sh, beat_grid.py (tempo/beat finder), mix.py (cue list → wav), render.py, snap.mjs (stills at beats), audit/dyn/holds checks. | Node 20+, Chrome, ffmpeg, Python |
| `scenario-kinetic-music-video` | True PORTRAIT 9:16 lyric/visualizer engine (CANVAS in `engine/timeline.js`, `still.mjs --safe` safe-zone sheets), three.js typography, mattes/roto/tracking, lyric alignment (`lyrics_align.py`), beat warp, delivery/dynamism/av-sync checks. Best fit for lyric videos and music-driven shorts. | Node, Chrome, ffmpeg, Python (matte/alignment parts may need extra pip) |
| `scenario-motion-loops` | Seamless looping motion backgrounds/bumpers as code → MP4 (`loop-template.html`, `render-loop.mjs`). Filler for dead seconds. | Chrome, ffmpeg |
| `scenario-text-overlay` | Letter-perfect text cards, lower thirds, CTAs, end cards as transparent PNG (`html_render.py`, `pillow_render.py`, `overlay.py` composites on image/video). | Python, Chrome/Pillow |
| `scenario-video-color-grade` | Deterministic colour grading in code: looks (teal-orange, film stock, bleach bypass, noir, duotone), golden/blue hour, log→709, match a reference image, B&W with one colour. `grade.py`, `match.py`, `render_looks.py`. | Python (numpy/opencv), ffmpeg |
| `scenario-video-assembly`, `-editing`, `scenario-caption-studio`, `-storyboards`, `-thumbnails`, `-ugc`, `-video-ads`, `-reel-recast`, `-seedance-storyboard`, `-quality-gate`, `-refine-loop`, `-consistency`, `-audio`, `-video-to-motion` | Method documents (shot lists, UGC phone-filmed look, ad structure, thumbnail composition, check-and-refine loops, continuity). Read for craft; ignore the Scenario API calls. | none |

## WHEN TO USE
- Music/typography-led shorts: "lyric video", "kinetic type teaser", "countdown/hype reel", product/idea promo with huge words on every beat. Use `kinetic-music-video` for 9:16.
- Loops and filler: motion-loops. Cards/CTAs: text-overlay. A film-look for any footage: color-grade.
- Craft guidance for thumbnails, UGC feel, ad structure, storyboards: read the method skills.

## RECIPES
1. Fonts (google/fonts is blocked): `sh vendor/scenario-skills/skills/scenario-kinetic-film/scripts/get_fonts_npm.sh <film folder>` (fetches Archivo, JetBrains Mono, Instrument Sans from npm under the expected file names; tested). For other fonts use `vendor/lemo-opuscar/tools/fonts_npm.sh`.
2. Scaffold: `bash $K/scripts/new_film.sh my-film --example starter` (starter is the smallest film that passes the gates; also `kaiju-postal`, `tour`). It installs locked Playwright (set `PLAYWRIGHT_CHROME=/usr/bin/google-chrome`/use system Chrome) and Python packages in a venv.
3. Music: make a beat-exact track with soundlab (`engines/soundlab`, set BPM explicitly), then `beat_grid.py audio/music.wav --bpm N` to confirm the grid and find the drop; set `music: {file, offset, stopBeat, gain}` in spec.js. Everything in the spec is in BEATS: `B(k)`.
4. Sound kit: the 12 core cues (hit, whoosh, stomp...) come from soundlab/sfxlib; `mix.py .` builds `out/mix.wav` from the film's own cue list.
5. Preview and stills: `python3 -m http.server 5671`, `node $K/scripts/snap.mjs stills 0.5 b4 b12`; look at the stills, fix; render 1080p (`render.py . --res 1080`); `finish.py` must print ALL CHECKS PASS.
6. VERTICAL: `kinetic-film` only makes a 16:9 film centered on black for `--vertical` (not good for TikTok). For real 9:16 use `kinetic-music-video` (CANVAS portrait + safe band) or set the engine's width/height yourself and re-check with `still.mjs --safe`. Our safe zone: text x120..888, y288..1248; captions above y 1248.
7. Finish: loudness -14 LUFS / -1.5 dBTP with scripts/assemble.py (do not trust other tools' defaults).

## KNOBS & NUMBERS
- fps 60 in the film engine (gates assume 60); deliver 30 or 60 as needed (TikTok accepts 60).
- One idea per beat or half beat, 1-2 words filling the frame width; transitions are MOVES (whip pans, zoom through a letter, collapse), never fades; flip bg/accent/paper on phrase changes; palette colours must be 6-digit hex or rgb().
- A film is a pure function of t: no Math.random/Date.

## GOTCHAS
- Everything in the scenario skills that says `model_schema_get`, `jobs_wait`, `asset_download`, `recommend` is the Scenario MCP: not available. Do the step with our tools or skip it.
- get_fonts.sh fetches from github raw (403 here) → use get_fonts_npm.sh.
- The kinetic-film engine files are intentionally not reformatted (the Counters block shows its own source): don't run a formatter over them.
- Render time: software GL; a 15-30 s 1080p film at 60 fps is a long render here, use `--res` smaller for drafts and check stills first.

## SKIPPED
All Scenario-MCP generation skills (images, video models, 3D, skyboxes, training), DCC/game-engine skills (ZBrush, Blender, Maya, Unreal, Unity, Godot, Roblox: need the apps), binary assets (png/mp4/fonts).

## CREDIT
scenario-labs/skills (MIT). `get_fonts_npm.sh` is ours.
