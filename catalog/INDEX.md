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
| vendor/hyperframes | ENGINE (HTML frame-stepping) | READY | Motion graphics, kinetic text, UI demos, captions | modules/hyperframes.md |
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
