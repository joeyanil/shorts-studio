# MODULE: HyperFrames (HTML -> video: motion graphics, kinetic text, captions, overlays, charts, transitions)

Source: https://github.com/heygen-com/hyperframes (Apache-2.0). Version tested here: CLI 0.10.19 (npm package `hyperframes`).
Vendored COMPLETE skill set: vendor/hyperframes/skills/{hyperframes, hyperframes-cli, hyperframes-registry, media-use, reverse-any-video, style-sampling, slideshow, remotion-to-hyperframes, figma}
(+ 20 registry components incl. all 13 caption styles in vendor/hyperframes/registry-components/, registry.json and the names of all 210 blocks in registry-block-names.txt).
Read order for a real job: this file -> vendor/hyperframes/skills/hyperframes/UPSTREAM-SKILL.md -> the one reference file the request needs (table at the end).

## PURPOSE
The reliable engine for everything that is NOT a 3D-character skit: kinetic typography, lower thirds, chat/notification UIs, charts, product-style demos, transitions, caption styles,
logo stings, intro/outro cards, plus compositing 3D (three.js) or canvas scenes. Every render is identical because HTML is seeked frame by frame.
It also gives us MEASURING tools (snapshot, keyframes, audio, beats, measure, check) so Claude can verify what it cannot see or hear.

## WHEN TO USE
- Any short whose picture is designed text/graphics/UI (facts, listicles, chat stories, "AI answer" cards, data, countdowns, outro cards).
- Overlays on a rendered 3D film: title card, ranking list, lower-third, end card. (Render the overlay with a transparent/green background or render it as full scenes cut between 3D shots.)
- Caption styles beyond our ASS word-pop (pill karaoke, neon, glitch, kinetic slam, emoji pop...).

## TESTED SETUP (works in this sandbox, ~1 min)
```bash
mkdir -p /tmp/hf && cd /tmp/hf && npm init -y >/dev/null && npm i hyperframes gsap --silent          # npm is reachable; Chrome is found automatically (/usr/bin/google-chrome)
export HYPERFRAMES_NO_TELEMETRY=1                                                                       # never send usage notes; skip every `events`/`usage`/`auth`/`memory` step the skill text mentions
npx hyperframes doctor                                                                                  # all green here (Node 22, ffmpeg, Chrome)
npx hyperframes init demo --skip-skills && cd demo
mkdir -p assets && cp ../node_modules/gsap/dist/gsap.min.js assets/                                     # GSAP CDN (jsdelivr) is NOT reliably reachable: ALWAYS use the local copy
# edit index.html: <script src="assets/gsap.min.js">, data-width="1080" data-height="1920" on the root, <meta name="viewport" content="width=1080, height=1920">, body/#root 1080x1920 in CSS
npx hyperframes check                 # lint + runtime + layout gate (fix every error)
npx hyperframes render -o out.mp4 --fps 30
```
MEASURED: a 2 s, 1080x1920, one-title composition rendered in 8.6 s total (cold start ~5 s + ~0.12 s/frame); output H.264 1080x1920. Heavy scenes (blur filters, WebGL, many elements) cost more: budget ~0.3-1.5 s per frame, run `render` in the background (`nohup ... &`) and poll.
`npx hyperframes render --help` lists quality/worker/fps/format switches (webm with alpha exists for overlays). `benchmark` compares presets. Two workers max here (2 CPUs).
Fonts resolve by NAME only for the bundled set: Inter, Montserrat, Outfit, Nunito, Oswald, League Gothic, Archivo Black, Space Mono, IBM Plex Mono, JetBrains Mono, EB Garamond, Playfair Display, Source Code Pro, Noto Sans JP, Roboto, Open Sans, Lato, Poppins.
The compiler may try Google Fonts for other weights (blocked here -> falls back to bundled weights; Inter 400/700/900 only). Any other family needs an `@font-face` to a file in assets/fonts/ (we have no font download: DejaVu is installed system-wide for ASS only).

## THE CONTRACT (from SKILL.md - what makes a render correct)
1. Every timed element: class="clip" + data-start + data-duration (seconds). 2. Video length = root data-duration. 3. Each composition builds ONE paused GSAP timeline and registers it LAST:
`window.__timelines["<composition-id>"] = tl`. 4. No Date.now(), unseeded Math.random(), network fetches, timers or `repeat:-1` (use finite repeats). 5. Never tween display/visibility on a .clip; animate a child; nested layers hide with autoAlpha.
6. No CSS transform on an element GSAP also transforms. 7. Never play()/pause()/seek media; <video> keeps sound with data-has-audio="true"; music/voice = a separate <audio id=...>. 8. Every <audio> needs an id. 9. Asset paths are relative: `assets/...`.
10. Grades/grain/blur on footage go through `npx hyperframes media-treatment`, not CSS filters. 11. Scene files: styles+markup+script inside <template>, root styled as #root; data-composition-src mounts them from index.html.
12. Position tweens at absolute seconds (`tl.to(el,{...},2.4)`), set start states with fromTo, measure layout once BEFORE building tweens, seed randomness (mulberry32), spans need display:inline-block to transform.
`npx hyperframes check --json` prints a `Fix:` line for most violations. Variables: `data-composition-variables` JSON on <html> + `data-var-text` / `var(--id)` make copy, colours and media swappable (so one template makes a whole SERIES of shorts).

## VERTICAL / SHORTS RULES (references/types/vertical.md)
- Canvas 1080x1920 at 30 fps. Safe band for TEXT: x 120..888, y 288..1248 (below ~y 1248 the platform draws caption/handle/buttons; right rail wider under y 840). Captions' bottom edge <= y 1248. Key subjects within x 90..990, y 260..1560. Our scripts/captions.py already follows this.
- Hook text readable in frame 1; fewer, bigger words (title sizes 4-9 % of frame HEIGHT; one highlighted accent word); 1-2 lines; 3 words per caption chunk max.
- Rhythm: contrast speeds. Montage cuts every 0.13-0.8 s; shots average 1.8-3 s with motion inside; hold 0.3-0.75 s before the payoff; a line to be READ holds 0.5 s + 0.3 s per word; last line >= 2 s.

## MOTION CRAFT (references/motion.md - measured frame by frame from their films; full text is vendored, these are the numbers)
- A fast move 0.3-0.6 s with motion blur on its own ease (6-12 px on text, 15-20 px full frame); `data-motion-blur="on"` on the root smears fast 2D movers at render time (also data-motion-blur-shutter; 360 = strong).
- Ease by role: arrivals expo.out / power4.out (long tail); camera moves and colour floods power2.inOut; exits/zoom-throughs power3.in. The same power2.out 0.5 s on everything = "generated" look. Linear only for rotation/progress.
- Springs by damping ratio: 1.0 never bounces, 0.7-0.85 premium, 0.4-0.6 playful, <0.3 cartoon. Position/size may bounce; opacity and colour never. GSAP elastic.out(1,0.5), back.out(1.4).
- Exits 40-50 % shorter than entrances; overlap: next element starts when the previous is 30-50 % done; stagger letters 1 frame, words 60-120 ms, list items 40-80 ms.
- Beat grid: frames/beat = fps*60/BPM computed per beat index and rounded each time (never accumulate rounded beats: 128 BPM @30 fps drifts 2 frames in 32 beats). A move that must land on a hit starts 40-190 ms early; the hit itself is a 0 ms tl.set (easing a hit kills it).
- Title entrances - vary them within a film: per-word blur(6px)->0 0.13 s, 0.067 s apart (no translate) | per-word grey->ink | whole-line blur 8->0 | per-letter for names | slot-machine roll of one word (~0.1 s a roll). A landed title is dead still.
- Transitions with a cause (3-5 kinds per film, <= 1/3 hard cuts): zoom through a button (button scales 8 % -> 250 % in 0.35 s ease-in) | object becomes the world | morph (container widens, 12 px horizontal blur -> 0) | carry across | colour flood (0.4 s power2.inOut) | whip (0.13-0.3 s smear) | iris from a click (clip-path circle 0.15 s) | dip cut (outgoing darkens 40 % for 3 frames) | blur swap on one stage (8 px, 0.13-0.2 s).
- Defaults that look generated: breathing/floating/pulsing loops on titles/UI, titles that keep sliding after landing, slow creeping scale late in a scene, bounce on UI, click rings, every scene entering the same way, everything fading+sliding up.
- Speed: `data-playback-rate` 0.1-10 on media; speed ramp = a `rate` lane in data-automation; punch-in/zoom/pan = tween scale and x/y on a WRAPPER inside the clip.
- Moves/looks catalogue: `npx hyperframes catalog --tag camera --json` / `--tag transition` / `--query "<move>" --tag motion-primitive`. Install with `npx hyperframes add <name>` (TESTED: `add caption-pill-karaoke` works over the network and writes compositions/components/<name>.html).
  Registry components are authored for 1920x1080 and reference the GSAP CDN + Google Fonts: after `add`, `sed -i 's#https://cdn.jsdelivr.net/npm/gsap@[0-9.]*/dist/gsap.min.js#assets/gsap.min.js#'` and delete the Google Fonts <link> lines; re-set the sizes to 1080x1920 and rescale the safe-zone boxes by hand.

## CAPTIONS (references/captions.md + registry caption-* components)
Our default is scripts/captions.py (ASS, burned by ffmpeg, instant, safe-zone tuned). Use a HyperFrames caption component when the style matters (13 styles vendored): pill-karaoke, highlight, neon-accent, neon-glow, gradient-fill, clip-wipe, kinetic-slam, glitch-rgb, emoji-pop, matrix-decode, weight-shift, texture, camera-follow, parallax-layers, particle-burst, blend-difference, editorial-emphasis.
They want word timings as JSON: feed them from voice.words.json (our Kokoro estimator: +-60-80 ms). One host with data-track-kind="captions" holds every caption group.

## AUDIO IN HYPERFRAMES
- Option A (preferred, we control loudness): render the picture silent, mix with soundlab, mux with scripts/assemble.py (or ffmpeg -c:v copy).
- Option B: <audio id="music" src="assets/audio.wav" data-start="0" data-duration="15"> in the root; HyperFrames mixes placed audio into the mp4.
- MEASURE any finished video: `npx hyperframes audio file.mp4 --json` -> onsets, hits, LUFS, true peak, silence, kind. TESTED on our own film: reported -14.2 LUFS / -0.9 dBTP, identical to our analyzer (independent confirmation of both tools).
  `npx hyperframes beats` (beat grid; reports bpmConfidence - on calm music the tracker invents a double-tempo metronome, trust only rhythmic stretches), `normalize-audio`, `measure video.mp4` (cuts, motion, eases), `snapshot --at 1.2,4 | --range 2,4 --frames 8 | --review` (PNG stills, then LOOK at them with Read), `keyframes --shot motion.png --selector '#id'` (motion path of one element), `diff` (frame-by-frame vs a reference).
- Their sound rules (sound.md): every effect needs a cause on screen (click = real click; whoosh = cut or large card moving fast; soft key tick = text arriving; pop = badge/number landing; riser+impact = payoff once). Place a clip so its PEAK lands one frame AFTER its picture (light before sound). Each hit sits 3-6 dB over the bed; a bed with most energy < 150 Hz plays as nothing on a phone speaker. Rotate 2-3 takes of a repeated sound. Music under voice ~0.14 volume. Mix -16..-14 LUFS, true peak <= -1 dBTP.
  Library music arrives as 15-30 s loops: loop with 0.4 s fade-in, 1.5 s fade-out; enter at the strongest bar, end on a bar line.
  WHERE WE DIFFER: they say "do not build music in code - nobody can hear it". We DO build music (soundlab) because Joey wants real soundtracks; we compensate by measuring (analyze.py + `hyperframes audio`) and telling him taste needs his ear.
- 20 recorded SFX (Pixabay licence, free, no attribution) copied to assets/sfx/hyperframes/*.mp3 (+ manifest.json with durations/use notes): chime, click, click-soft, error, glitch-1/2/3, impact-bass-1/2, key-press, notification, ping, pop, riser, sparkle, typing, whoosh, whoosh-short, whoosh-cinematic.
  Use them in cue sheets as `{"t": 3.2, "name": "file:assets/sfx/hyperframes/pop.mp3", "level": "normal"}` (soundlab sfxlib `file:` source, added for this).

## 3D / CANVAS / LOTTIE INSIDE HYPERFRAMES (references/runtimes.md, types/3d.md)
Three.js/WebGL/p5/canvas scenes draw from the `hf-seek` event's `e.detail.time`; set data-duration on the root; heavy setup registers `window.__hf.buildReady["<key>"]`. Lottie: autoplay:false, always set loop, push to window.__hfLottie. anime.js: autoplay:false, push to window.__hfAnime.
dotLottie needs `@lottiefiles/dotlottie-web` dist files copied locally (WASM) - fine via npm. Our own 3D engine (engines/three3d) renders its own frames; combine by rendering it to f%06d.jpg and playing it as a <video> clip or placing overlays afterwards with ffmpeg.

## OTHER VENDORED SKILLS - when to open
- reverse-any-video: remake a given video frame by frame (`hyperframes measure/diff/compare`); the free local part works (see modules/reverse-video.md); HeyGen generation parts do not.
- style-sampling: 5 series templates (Collage Explainer, Finance Explainer, Animated Science, 3D Brand Explainer, 3D True Crime) = HyperFrames PRO templates behind a paid account. SKIPPED. Keep only the structure ideas in vendor/.../style-sampling/references/remix.md (script -> storyboard stop -> voice -> footage -> build -> checks -> draft stop).
- slideshow (decks), remotion-to-hyperframes (port Remotion code; our iart packs are Remotion -> this skill is the converter), figma (needs FIGMA_TOKEN): reference only.
- hyperframes-registry: how to search/install blocks. 210 blocks (names in registry-block-names.txt) - worth knowing for shorts: chatgpt-exchange, claude-exchange, ai-chat-reveal, message-thread-reveal, reddit-post, x-post, tiktok-follow, yt-comment-card, instagram-follow, notification-cascade, spotify-card, news-ticker, split-flap-board, bar-chart-race, data-chart, mk-progress-stat, apple-money-count, flowchart-vertical, code-typing/code-diff/code-highlight, beat-freeze-cut, whip-pan, glitch, light-leak, transitions-* (13 families), yt-vertical-fill, lt-* lower thirds, logo-outro. `npx hyperframes add <block>` pulls it.

## SKIPPED / GOTCHAS
- HeyGen-account features: media-use `generate` (avatar, voice clone, AI video/music/images), `templates pull` (Pro), `cloud`/`lambda`/`cloudrun` renders, `share`/`publish`, auth/billing/credits, Lyria music recipe (needs API key). The free local parts of media-use (transcribe via whisper.cpp needs a model download from Hugging Face = blocked; remove-background, grades) are NOT usable offline here.
- Usage-note/telemetry steps in the skills (`events`, `usage`, `memory`): not run (privacy; Joey did not ask). The CLI works without them.
- `hyperframes capture <url>` (site as subject) only works for sites reachable through the proxy.
- Desktop app/Studio/preview/Framey: no display here; ignore. `check` + `snapshot` + Read replace the preview.

## CREDIT
heygen-com/hyperframes, Apache-2.0. SFX: Pixabay Content License.

## EXTENDED VENDOR (2026-12-19, Joey's favourite engine)
vendor/hyperframes now holds, besides skills/: `registry/` (ALL 213 blocks + components + examples, 24 MB: ready scenes such as ai-chat-reveal, app-showcase, apple-money-count), `docs/` (the full upstream docs as md/mdx, no images: concepts, contracts, catalog, community, contributing), `community-skills/` (community skill packs, e.g. agent-wrapped), `examples/`, `UPSTREAM-{AGENTS,CLAUDE,DESIGN,README,CREDITS}.md`, `UPSTREAM-skills-manifest.json`, plugin.json.
How to use: need a ready-made scene? `ls vendor/hyperframes/registry/blocks`, read its folder (html + README), copy it into the project, change text/colours with composition variables. Rules and gotchas: docs/ (start with docs/concepts and docs/contracts). Pair with `animate` (drawn styles) and `openmotion` (Motion.md pacing references).
The CLI itself is not vendored: `npm i hyperframes gsap` (tested). Colab: same command inside a job (Node 22 + Chrome are present; install in the job).
