# Catalogue: everything in shorts-studio

Status key: **READY** = runs in the chat sandbox and was start-checked here · **READY (lite)** = runs, but only part of it · **REFERENCE** = method notes/docs/formulas only · **PC-ONLY** = needs Joey's own PC/GPU/app; we only document it and consume its output · **SKIPPED PARTS** are listed in each module.
Paths are inside `skills/shorts-studio/`. "Type" tells you what the thing is: ENGINE (renders pictures), SOUND, EDIT (works on existing video), METHOD (craft/knowledge), EFFECTS (overlays), TOOL.

## Our own engines (built for this skill)
| Name | Type | Status | Good for | Module |
|---|---|---|---|---|
| engines/three3d | ENGINE (3D, three.js) | READY | Deadpan 3D character skits, film files, render farm, 15 s example `films/paycut.js` | modules/three3d-shorts.md, engines/three3d/FILM-API.md |
| engines/soundlab | SOUND | READY | Kokoro voice + word times, 8 music styles, 60+ synth SFX, cue-sheet mixer, analyzer | modules/sound-studio.md |
| scripts/assemble.py, captions.py | TOOL | READY | Frames + audio + word-pop captions -> checked mp4 | SKILL.md |
| scripts/mocap_to_film.py | TOOL | READY (synthetic-tested) | FreeMoCap body data -> character hand/hip targets | modules/freemocap.md |
| scripts/setup.sh, doctor.py | TOOL | READY | Session setup and health check | SKILL.md |
| scripts/gpu/ + docs/GPU.md + docs/QUALITY-AND-CAMERA.md + modules/colab-gpu.md | RENDER | READY (tested with LOCAL=1 stand-in; not yet on the real Colab) | the render rule: sandbox light, Colab T4 heavy; gate -> pack -> submit -> fetch+verify; motion blur, supersampling, NVENC, split big files, resume | modules/colab-gpu.md |
| MY-SKILLS.md + gallery/ | CATALOGUE | READY | Joey's picture menu of all 86 skills (thumbs, look sheets, ideas, mixes); rebuild: `python3 gallery/build_my_skills.py` | gallery/README.md |
| scripts/check_repo.py | TOOL | READY (tested) | repo health check: coverage, paths, secrets, junk, sizes. Run before every push | docs/REPO-MANAGEMENT.md |
| scripts/polish_audio.py | TOOL | READY (tested on synthetic tone) | fade clicks, trim trailing silence, brighten dull highs on instrumentals | modules/sound-studio.md |
| scripts/probe.sh | TOOL | READY (tested) | TEST FIRST: tiny checks that tools work in the sandbox | docs/TEST-FIRST.md |
| scripts/get_repo.sh | TOOL | READY | Sparse clone: core + only the profiles a job needs | docs/REPO-MANAGEMENT.md |
| scripts/new_project.sh, save_project.sh | TOOL | READY | Project folder per video/song; commit + push finished work | docs/GUIDE.md |
| scripts/srt_to_words.py | TOOL | READY | Transcript/SRT -> word times for captions (no Whisper) | modules/sound-studio.md |
| library/ | ASSETS | READY | 18 characters, prop catalogue, cue sheets, story template | library/INDEX.md |
| assets/sfx | SOUND assets | READY | CC0/credited effects: whoosh, impact, ui, ghost-cc0 meme sounds | modules/sound-studio.md |

## Picture engines and looks (from source repos)
| Name | Type | Status | Good for | Module |
|---|---|---|---|---|
| vendor/cartoon-shorts | ENGINE (2D SVG/DOM) | READY | Voice-keyed flat cartoon stories, 6 looks, fast | modules/cartoon-shorts.md |
| vendor/claude-animation-base | ENGINE (painted 2D) | READY | Storybook watercolour characters, 31 emotions | modules/painted-2d-claude-animation-base.md |
| vendor/claude-animated-shorts | ENGINE (Remotion + three.js) | READY (lite: slow renders, stills proven) | Characters in a painted 3D world, inked and lens-blurred | modules/claude-animated-shorts.md |
| vendor/claude-3d-animated-shorts | METHOD + tools | REFERENCE | Origin of the 3D look; captions/fit/sheet tools | modules/three3d-shorts.md |
| vendor/lemo-opuscar | ENGINE + METHOD + SOUND | READY | 99 film styles, director method, 97 real instruments | modules/lemo-opuscar.md |
| vendor/hyperframes | ENGINE (HTML frame-stepping), Joey's favourite | READY (full: 213 registry blocks, docs, community skills) | Motion graphics, kinetic text, UI demos, captions | modules/hyperframes.md |
| vendor/animate | ENGINE + METHOD (drawn styles in code) | READY (build + still tested; Colab export test queued) | 7 drawn looks: cut paper, crosshatch, riso, sketchbook, math, pixel, isometric; story grammar, beats, voice timing | modules/animate.md |
| vendor/openmotion | METHOD + TEMPLATE LIBRARY (app not vendored) | REFERENCE (app does not fit Colab terminal; see module) | 9 agent skills, 289 Motion.md template references, design systems, Motion Package tools | modules/openmotion.md |
| vendor/motionmaxxing | ENGINE + METHOD | READY | Launch teasers/promos with computed quality gates | modules/motionmaxxing.md |
| vendor/onetake | ENGINE + METHOD | READY (noncommercial licence) | One-composition films with true motion blur, 44 moves | modules/onetake.md |
| vendor/scenario-skills | ENGINE + METHOD | READY (code-driven subset) | Beat-synced kinetic type, true 9:16 lyric videos, loops, text cards, colour grade | modules/scenario-skills.md |
| vendor/barty-motion-graphics | METHOD + engine | READY | Motion-graphics craft + sound-effect library notes | modules/motion-graphics-barty.md |
| vendor/js-canvas-animation | ENGINE (canvas) | READY | Every frame drawn in code, soundtrack sync check | modules/iart-motion-skills.md |
| vendor/iart-motion-skills | METHOD | REFERENCE | 14 packs: retention, chat stories, explainers, b-roll, ads, data viz, lower thirds | modules/iart-motion-skills.md |
| vendor/motionvideo | METHOD | REFERENCE | "Software shot like a film" look; sound-spec idea | modules/motionvideo.md |
| vendor/ff-tracking | ENGINE | READY (lite: one micro-format) | Tracking-box "AI thinking" HUD | modules/ff-tracking.md |
| vendor/style-short | METHOD | REFERENCE | Reverse a viral story-explainer's look into a spec | modules/style-short.md |

## Effects, motion maths and helpers
| Name | Type | Status | Good for | Module |
|---|---|---|---|---|
| vendor/sakuga-vfx | EFFECTS | READY | Anime bursts, smoke, slashes, manga sound words as overlays | modules/sakuga-vfx.md |
| vendor/pixelfx | EFFECTS + look | READY | 244 pixel-art effects, acted hits, retro shorts | modules/pixelfx.md |
| vendor/theatre-reference | TOOL | READY | Keyframe + bezier curves sampled headless | modules/theatre.md |
| vendor/friction-reference | REFERENCE | REFERENCE | 32 easings, motion expressions, shader ideas | modules/friction.md |
| vendor/lottie-motion-design | METHOD | REFERENCE | Motion feel numbers: squash, anticipation, stagger | modules/lottie-motion-design.md |
| vendor/motionframe | TOOL | READY (lite) | Optical-flow flipbook sprites | modules/motionframe.md |
| vendor/motion-graphics-pdf | METHOD | REFERENCE | 10 named moves, 4 style blocks, 14 tested prompts | modules/motion-graphics-pdf.md |

## Editing and delivery
| Name | Type | Status | Good for | Module |
|---|---|---|---|---|
| vendor/ffmpeg-skill | EDIT | READY | Cut/join/reframe 9:16/speed ramp/LUT/denoise/loudness | modules/ffmpeg-skill.md |
| vendor/ghost-editor | EDIT + METHOD | READY (no Whisper: needs transcript) | Talking-head phone video: takes, captions, sfx vs voice | modules/ghost-editor.md |
| vendor/claude-shorts | EDIT | READY (needs transcript) | Long video to 15-55 s clips with hook + captions | modules/claude-shorts-clipper.md |
| vendor/reverse-video | METHOD + TOOL | READY | Measure any video (cuts, camera, palette, loudness) -> style.json | modules/reverse-video.md |

## Documented but not runnable in the sandbox
| Name | Why | What we keep | Module |
|---|---|---|---|
| Friction (app) | Desktop Qt app | easings, expressions, shaders | modules/friction.md |
| FreeMoCap | Cameras + GUI + calibration | docs + our converter to the 3D engine | modules/freemocap.md |
| MotionClone | GPU + blocked model weights | README, configs, GPU run recipe, sandbox equivalents | modules/motionclone.md |
| Scenario cloud skills (about 165) | Paid MCP service | one-line index of all 185 skills | vendor/scenario-skills/INDEX-all-192-skills.md |

## Source repos merged (25 + extras)
iart-ai/motion-skills, heygen-com/hyperframes, LottieFiles/motion-design-skill, motionvideohq/motionvideo.xyz, friction2d/friction, freemocap/freemocap, theatre-js/theatre, finktheartist/sakuga-vfx, kurbaitaev/ghost-editor, kajisho5/ffmpeg-skill, AgriciDaniel/claude-shorts, LPengYang/MotionClone, iart-ai/motion-design-skills, patch-gg/pixelfx, thuann-vn/claude-3d-animated-shorts, mrsarac/ff-tracking, aki-null/MotionFrame, feitangyuan/onetake, Tejashmakwana/motionmaxxing, JohnHeibel/ClaudeAnimationBase, lemomo-ai/lemo-opuscar, scenario-labs/skills, Barty-Bart/motion-graphics, Matteoikarieth96/cartoon-shorts-skill, mromidev/claude-animated-shorts, kelano86/reverse-video, kelano86/style-short, and the PDF "Motion Graphics with Claude Code".

## Added 2026-12-14 (Joey's second repo round, music research, awesome list, creativity)
| Name | Type | Status | Good for | Module |
|---|---|---|---|---|
| vendor/anidoodle | ENGINE (drawn looks) | READY (still tested) | hand-drawn art written as code: 32 styles, drawing timelapses, films, explainers, composed music | modules/anidoodle.md |
| vendor/huashu-art-motion | ENGINE (styles + grammars) | READY (lite, probe only) | art styles in motion: 36 painted styles, 9 explainer animation grammars, narrated-film reference code | modules/huashu-art-motion.md |
| vendor/claude-drawing-skill | ENGINE (painting by code) | READY (tested) | 83 painting styles drawn by code with only numpy + Pillow | modules/claude-drawing-skill.md |
| vendor/motion-skill | ENGINE / METHOD | PC-ONLY (cloud models) | reference image -> animated video through cloud models (Nano Banana + Seedance 2.0) | modules/motion-skill.md |
| vendor/handdraw-skill | ENGINE (whiteboard) | UNTESTED (env checked; build blocked) | whiteboard / hand-drawn explainer MP4 from a JSON animation script | modules/handdraw-skill.md |
| vendor/manim-skill | ENGINE / METHOD | REFERENCE | best-practice skill for writing Manim animations (3Blue1Brown-style maths/diagram videos) | modules/manim-skill.md |
| vendor/manim-community | ENGINE (maths) | READY via conda (tested) | Manim Community Edition: the maths-animation engine (code, docs, examples) | modules/manim-community.md |
| vendor/manim-3b1b | ENGINE / METHOD | REFERENCE | ManimGL: Grant Sanderson (3Blue1Brown) original Manim, reference only | modules/manim-3b1b.md |
| vendor/javascript-animation-skills | ENGINE / METHOD | READ, not run yet (probe first) | draw every frame in JavaScript: canvas animation + soundtrack synthesised in code | modules/javascript-animation-skills.md |
| vendor/codixel | ENGINE (pixel) | READY (core tested) | pixel art from a real reference image: pixelate, rig, animate, check each step | modules/codixel.md |
| vendor/pixel-art-studio | ENGINE (pixel) | READY (tested) | Claude draws sprites, tiles, animations pixel by pixel with Python/Pillow | modules/pixel-art-studio.md |
| vendor/pixel-art-engine-skill | ENGINE / METHOD | REFERENCE (spec only) | design spec for a Canvas pixel-art video engine (skill text only, pasted by Joey) | modules/pixel-art-engine-skill.md |
| vendor/aseprite-plugin | ENGINE / METHOD | REFERENCE (needs Aseprite app) | Aseprite MCP plugin: 5 pixel-art skills (draw, animate, dither, export, live) | modules/aseprite-plugin.md |
| vendor/awesome-claude-video-skills | ENGINE / METHOD | REFERENCE | curated list of 600+ Claude video skills (what is worth taking, what we already have) | modules/awesome-claude-video-skills.md |
| vendor/claude-ai-music-skills | SOUND + METHOD | READY (lite: tools + knowledge; Suno parts PC-only) | large music-production skill pack (~63 skills): lyrics, mixing, mastering, album planning, release prep | modules/claude-ai-music-skills.md |
| vendor/music-gen-skill | SOUND | READY via midi_render.py (tested) | compose music as MIDI, render with a soundfont (the notes-to-instruments method) | modules/music-gen-skill.md |
| vendor/claude-skills-base | SOUND | READY (electronic renderer tested) | music-generation and code-to-music skills (music21 + pure-synthesis electronic renderer) | modules/claude-skills-base.md |
| vendor/music-skills-vocaler | METHOD (music) | REFERENCE (instruction only) | instruction-only music skills (chords, melody, structure, prompts for AI music models, mixing feedback) | modules/music-skills-vocaler.md |
| vendor/stickman-video-director | ENGINE / METHOD | READ, not run yet (probe first) | stickman / whiteboard explainers and shorts in 20 styles, from a topic or script | modules/stickman-video-director.md |
| vendor/artemnovitckii-claude-animation-skills | ENGINE / METHOD | READ, not run yet (probe first) | Claude animation skills (code-drawn animation recipes) | modules/artemnovitckii-claude-animation-skills.md |
| vendor/buildwithhanif-claude-animation-skill | ENGINE / METHOD | READ, not run yet (probe first) | Claude animation skill (code-drawn animation) | modules/buildwithhanif-claude-animation-skill.md |
| vendor/screenwriting-skills | METHOD (story) | REFERENCE (instruction) | 27 screenwriting craft skills: story structure, character, scenes, writers room, world drama traditions | modules/screenwriting-skills.md |
| vendor/youtube-marketing-skills | METHOD (packaging) | READ, not run yet (probe first) | YouTube marketing playbooks (titles, thumbnails, SEO, strategy) | modules/youtube-marketing-skills.md |
| vendor/viral-video-decomposer | METHOD (creativity) | READ, not run yet (probe first) | break a viral video into shot-level structure, mechanics and reusable variables | modules/viral-video-decomposer.md |
| vendor/laoxu-video-script | METHOD (creativity) | REFERENCE (instruction) | account positioning, topics and script-writing method for short-video creators (Chinese-first) | modules/laoxu-video-script.md |
| vendor/viralforge | METHOD (creativity) | READ, not run yet (probe first) | deconstruct a viral short, replicate its structure, make 10 variants with costs | modules/viralforge.md |
| vendor/claude-faceless-shorts-creator | ENGINE / METHOD | READ, not run yet (probe first) | faceless vertical shorts (1080x1920, ~40 s) as TSX/Remotion beats with word-synced captions and SFX audition | modules/claude-faceless-shorts-creator.md |
| vendor/papercut-explainer | ENGINE / METHOD | READ, not run yet (probe first) | cut-paper style 9:16 explainer reels from a link, idea to mp4 (9 stage skills) | modules/papercut-explainer.md |
| vendor/paper-reel | ENGINE / METHOD | READ, not run yet (probe first) | faceless 9:16 explainer reel in cut-paper mascot style, fully local (Kokoro + whisper.cpp + canvas) | modules/paper-reel.md |
| vendor/khan-explainer | ENGINE / METHOD | READ, not run yet (probe first) | Khan-Academy-style blackboard/whiteboard explainer, chalk-talk, draw-over-UI walkthroughs | modules/khan-explainer.md |
| vendor/lumreels | ENGINE / METHOD | READ, not run yet (probe first) | LumReels: type content, pick a style, code a 9:16 scene and render (MCP server + styles) | modules/lumreels.md |
| vendor/pdoomvideo | ENGINE / METHOD | REFERENCE | source of the "I'm Upping My P(doom)" Claude-made music video | modules/pdoomvideo.md |
| vendor/vocaloid-style-mv-pipeline | ENGINE / METHOD | READ, not run yet (probe first) | vocaloid-style music video pipeline (planning to render) | modules/vocaloid-style-mv-pipeline.md |
| vendor/paint-mv-skills | ENGINE / METHOD | READ, not run yet (probe first) | painted music-video skills: storyboard, animate, render (4 skills) | modules/paint-mv-skills.md |
| vendor/lyric-mv-kit | ENGINE / METHOD | READ, not run yet (probe first) | code-generated lyric music videos with HyperFrames (beat-locked, up to 4K) | modules/lyric-mv-kit.md |
| vendor/dancing-notes | ENGINE / METHOD | READ, not run yet (probe first) | glowing ball bouncing along sheet music (3D score animation) | modules/dancing-notes.md |
| vendor/subtle | EFFECTS (captions) | READ, not run yet (probe first) | animated word-by-word captions, 39 styles, SRT export, beat-synced lyric videos | modules/subtle.md |
| vendor/code-video-showcase | ENGINE / METHOD | READ, not run yet (probe first) | pure-code beat-synced style-showcase films (HTML/Canvas/SVG/Three.js + numpy/scipy music) | modules/code-video-showcase.md |
| vendor/make-the-film | METHOD (direction) | REFERENCE (instruction) | how to work when making a short film/motion piece from an open brief | modules/make-the-film.md |
| vendor/wish-motion-skills | ENGINE / METHOD | READ, not run yet (probe first) | Claude-promo style geometric match-cut shorts (horizon arc / concentric circles) + music-first MV | modules/wish-motion-skills.md |
| vendor/explainroo | ENGINE / METHOD | READ, not run yet (probe first) | explainer video with local voice-over (no API key), Remotion | modules/explainroo.md |
| vendor/line-art-animation | ENGINE / METHOD | READ, not run yet (probe first) | animated SVG line-art scenes in TypeScript (walking people/animals, wind, day/night) | modules/line-art-animation.md |
| vendor/mort1d-motion-graphics-skills | ENGINE / METHOD | READ, not run yet (probe first) | showreel-grade motion graphics from HTML scenes with real motion blur + original score | modules/mort1d-motion-graphics-skills.md |
| vendor/video-agent-skills | EDIT + METHOD | READ, not run yet (probe first) | 15 skills for short-form editing: B-roll library, short editing, clips, outliers, publishing, translation | modules/video-agent-skills.md |
| vendor/stickman-skill | ENGINE / METHOD | READ, not run yet (probe first) | cinematic stickman story videos from code (+ free open-source voice-over) | modules/stickman-skill.md |
| vendor/stick-figure-shorts | ENGINE / METHOD | READ, not run yet (probe first) | original stick-figure story films (20-60 s) in SVG + React/Remotion, white round heads with ink outlines | modules/stick-figure-shorts.md |
| vendor/claude-mv-skill | ENGINE / METHOD | READ, not run yet (probe first) | hand-painted watercolour-and-ink cartoon music videos with p5.js + p5.brush (Clawd or any character) | modules/claude-mv-skill.md |
| vendor/vibe-motion-skills | ENGINE / METHOD | READ, not run yet (probe first) | 17 motion recipes: chat video, spotlight, 3D earth, candlestick, vinyl, typer, fisheye, pixel2motion and more | modules/vibe-motion-skills.md |
| vendor/motion-graphics-skill | ENGINE / METHOD | READ, not run yet (probe first) | plan and produce code-drawn 2D/3D motion graphics and edited videos (reels, hooks, explainers) | modules/motion-graphics-skill.md |
| vendor/video-shot-analysis-feishu | EDIT / QA | READY (lite: ffmpeg part) | video shot-by-shot analysis (ffmpeg frame extraction) written to Feishu tables | modules/video-shot-analysis-feishu.md |
| vendor/reelbench-skills | EDIT / QA | READ, not run yet (probe first) | video-sync, video-scrub, video-shots skills (check sync and inspect video quickly) | modules/reelbench-skills.md |
| vendor/viral-content-skills | METHOD (creativity) | REFERENCE (instruction) | TikTok / Reels / Shorts creativity skills: hooks, short-form ideas, captions and CTAs | modules/viral-content-skills.md |
| vendor/social-media-skills | METHOD (creativity) | REFERENCE (instruction) | creator toolkit: reels scripting, hook generator, niche research, content matrix, post scorer, thumbnails, voice builder | modules/social-media-skills.md |
| vendor/anthropic-creative-skills | METHOD + ENGINE (art) | READY (lite, untested) | Anthropic creative skills: algorithmic art, canvas design, Slack GIF creator, theme factory, brand guidelines | modules/anthropic-creative-skills.md |
| vendor/remotion-skills | ENGINE / METHOD | READ, not run yet (probe first) | official Remotion agent skills: create, captions, render, studio, best practices, maps, SaaS, upgrade | modules/remotion-skills.md |
| vendor/bang-motion | ENGINE / METHOD | READ, not run yet (probe first) | HTML + CSS + GSAP cinematic motion graphics in the browser (promos, openers, kinetic type, 5 explainer styles) | modules/bang-motion.md |
| vendor/hypit | ENGINE / METHOD | REFERENCE (service needed) | Hypit: direct videos from generated media + authored components (SVML/SVS/SVRun) | modules/hypit.md |
| vendor/diffusionstudio-lottie | ENGINE / METHOD | READ, not run yet (probe first) | text-to-Lottie: create and fix Lottie/Bodymovin JSON with a Skottie preview | modules/diffusionstudio-lottie.md |
| scripts/midi_render.py | SOUND TOOL | READY (tested) | MIDI notes -> instrument audio with TinySoundFont and the system soundfont (no fluidsynth) | modules/music-gen-skill.md |
| scripts/setup_manim.sh | TOOL | READY (tested) | Installs Manim in a private conda-forge environment | modules/manim-community.md |
| catalog/CREATIVITY.md | METHOD | READY | How to generate ideas, hooks and content plans with the new creativity skills | catalog/CREATIVITY.md |
| catalog/CANDIDATES.md | LIST | READY | 60 more repos from the awesome list that we have not taken yet | catalog/CANDIDATES.md |

| colab-bridge (own mailbox, live) + gpu test queue | engines/colab-bridge, scripts/gpu, library/gpu-tests | built, tested with a local stand-in server only; real Colab run pending | see docs/GPU.md section 0 and docs/GPU-CANDIDATES.md |
