# What each repo you collected actually is (plain English)

For every repo: what it is, what it is good for in a TikTok/Shorts video, how we use it, and one thing you could say to Claude to try it. Source link first. Status words are explained in `INDEX.md`. "Module" = our write-up in `skills/shorts-studio/modules/`.

## The ones that make the pictures

**1. cartoon-shorts-skill** (github.com/Matteoikarieth96/cartoon-shorts-skill): draws flat 2D cartoon stories in code (SVG), 6 looks (toon, comic, anime, manga, paper, painted), lips and camera follow the voice. Fast and light. Good for: 30-60 s stories with a talking character. Say: *"Make a 30 s cartoon story about a snail who enters a marathon, anime look."* Module: cartoon-shorts.

**2. claude-animated-shorts** (mromidev/claude-animated-shorts): characters inside a painted 3D world with a flying camera, ink lines and lens blur (Remotion). Beautiful but slow to render here. Good for: story/explainer shorts with one big look. Say: *"Do a painted-3D explainer about why the Titanic sank."* Module: claude-animated-shorts. Companion: style-short (below).

**3. claude-3d-animated-shorts** (thuann-vn/claude-3d-animated-shorts): the origin of the white-round-head 3D look you want most. Our own engine `engines/three3d` grew from it. Say: *"Make a deadpan 3D skit: I pay my boss to quit."* Module: three3d-shorts + engines/three3d/FILM-API.md.

**4. ClaudeAnimationBase** (JohnHeibel/ClaudeAnimationBase): hand-painted storybook characters with 31 emotions, no talking, story by acting. Good for: cute/wholesome music-style shorts. Say: *"A sad little creature finds a friend, 20 s, lofi music."* Module: painted-2d-claude-animation-base.

**5. lemo-opuscar** (lemomo-ai/lemo-opuscar): a director's method plus 99 ready film styles (palette, camera, type, sound ideas) and 97 real instruments for music. Good for: "make it look like X style". Say: *"Show me 5 film styles that fit a horror-facts short."* Module: lemo-opuscar.

**6. hyperframes** (heygen-com/hyperframes): turns a web page into a video frame by frame. The workhorse for text animation, lower thirds, chat UIs, charts, captions, product demos. Say: *"15 s product teaser for my app, Liquid Glass look."* Module: hyperframes.

**7. motionmaxxing** (Tejashmakwana/motionmaxxing): a director's rule-book plus an engine for clean motion-graphics promos, with automatic quality checks so Claude cannot grade its own work. Say: *"Launch teaser for a note-taking app, no AI-looking slop."* Module: motionmaxxing.

**8. onetake** (feitangyuan/onetake): one long smooth composition with real motion blur and 44 tested camera/type moves. (Noncommercial licence: ask before selling videos made with its code.) Say: *"A 20 s one-take demo of a todo app."* Module: onetake.

**9. scenario-labs/skills** (scenario-labs/skills): 185 skills for a paid cloud service; we kept the ones that work here: beat-synced kinetic type, true 9:16 lyric videos, loops, text cards, colour grading, plus method notes. Say: *"Lyric video for the phonk track you made, huge words on the beat."* Module: scenario-skills.

**10. Barty-Bart/motion-graphics** (Barty-Bart/motion-graphics): motion-graphics craft + an organised sound-effect library. Module: motion-graphics-barty.

**11. motionvideohq/motionvideo.xyz**: the "software shot like a film" look for product demos and a good way to organise a sound spec. Module: motionvideo.

**12. iart-ai/motion-skills and iart-ai/motion-design-skills**: 14 packs of method notes: TikTok retention, chat-story videos, explainers, b-roll, ads, data animation, lower thirds, kinetic type. Read these when you want "how do pros make this kind of video". Say: *"Do a text-message story video with a twist at message 7."* Module: iart-motion-skills.

**13. LottieFiles/motion-design-skill**: numbers for making movement feel alive (squash, anticipation, stagger). Used inside every engine. Module: lottie-motion-design.

**14. mrsarac/ff-tracking**: a tiny 6 s "AI is thinking" clip with tracking boxes and glitchy HUD. Good as a punchy intro. Module: ff-tracking.

## The ones that edit videos you already have

**15. kajisho5/ffmpeg-skill**: every cut/join/9:16/speed-ramp/caption/loudness job. Say: *"Turn this landscape clip into 9:16 with captions."* Module: ffmpeg-skill.

**16. kurbaitaev/ghost-editor**: edits a talking-head phone video: best takes, pause trimming, captions that avoid the face, sound effects. Needs a transcript (no Whisper here). Module: ghost-editor.

**17. AgriciDaniel/claude-shorts**: long video (podcast, stream) to several 15-55 s clips with hook text and animated captions. Needs a transcript. Module: claude-shorts-clipper.

**18. kelano86/reverse-video**: measures any video you upload (cuts, camera, colours, loudness) and writes a teardown so we can copy the style. Module: reverse-video.

**19. kelano86/style-short**: turns that teardown into an original new short in the same style. Module: style-short.

## Effects and movement helpers

**20. finktheartist/sakuga-vfx**: anime-style impact bursts, smoke, slashes and manga sound lettering as overlays. Say: *"Add an anime impact burst and ドン on the punch line."* Module: sakuga-vfx.

**21. patch-gg/pixelfx**: 244 pixel-art effects (fire, explosions, level up, confetti, transitions) for retro or game-parody shorts. Module: pixelfx.

**22. theatre-js/theatre**: keyframe animation with curves; we use it to compute exact motion for any time. Module: theatre.

**23. friction2d/friction**: a desktop animation app (can't run here). We kept its 32 easing curves and effect shaders. Module: friction.

**24. aki-null/MotionFrame**: makes flipbook sprite sheets from motion; niche. Module: motionframe.

## Documented but only usable on your own computer

**25. freemocap/freemocap**: records your body with 2+ webcams and gives 3D movement. You run it on your PC, upload the data, and `scripts/mocap_to_film.py` moves our 3D characters like you. Module: freemocap.

**26. LPengYang/MotionClone**: AI video generator that copies motion from a clip; needs a strong GPU. Only a run-it-yourself recipe. Module: motionclone.

## The PDF
**Motion-Graphics-with-Claude-Code.pdf**: 10 named animation moves, 4 ready looks (Kinetic Type, Liquid Glass, Editorial Grain, Pop Bold), 14 tested prompts. Module: motion-graphics-pdf.

## Our own parts (not from any repo)
- `engines/three3d`: the 3D character engine for the deadpan look. 18 character presets, 190+ props, sample films.
- `engines/soundlab`: voice (Kokoro), 8 music styles, 60+ effects, mixer and an analyzer, because Claude cannot hear and needs to measure.
- `scripts/`: setup, doctor, captions, assemble, mocap converter.

## Added 2026-12-14: plain-English cards for the new repos

**anidoodle**: Draws stills, loops, whole films and explainers in 32 hand-made styles (ballpoint, crayon, chalkboard, charcoal, watercolour, risograph, woodcut, sumi-e, pixel, toy-brick, embroidery, storybook and more) entirely in code, plus a drawing-itself timelapse for every style, 3D scenes (three.js), narration, subtitles, and a music composer + 14 layered sound effects. Use it when: A drawn / illustrated look that is not our deadpan 3D: a picture that draws itself (great TikTok hook), a crayon or chalkboard explainer, a storybook short, a 9:16 launch film, a drawing lesson.

**huashu-art-motion**: Turns art styles (Van Gogh impasto, pixel, ink, etc.) into moving pictures: 36 implemented styles plus 16 transferable research recipes, 9 explainer-animation grammars (Kurzgesagt, Vox, whiteboard, kinetic type, 3Blue1Brown, keynote UI, finance chart...), 8 parametrised clip types you fill from a narration, reference code for a whole narrated film, a storyboard linter and QA/delivery gate scripts. Use it when: Explainers with a recognised YouTube look, or art-style films.

**claude-drawing-skill**: Claude paints pictures stroke by stroke with Python (ink wash, watercolour, paper-cut, colour pencil, anime, oil, ukiyo-e, pixel, clay, cyanotype, cross-stitch, chalkboard, cyberpunk, synthwave, isometric, bauhaus, line art, soft 3D, morph and more). Use it when: Backgrounds, cover art, thumbnails, a style-specific key image, or a painted sequence for a short.

**motion-skill**: A /motion skill: reference image -> Nano Banana generates key frames -> Seedance 2.0 turns them into a video with a flat 'motion' graphic look. Use it when: Reference / inspiration only.

**handdraw-skill**: You write a `project.json` (scenes of SVG line art that DRAW themselves, text that writes in, move/rotate/scale/fade) and a CLI validates it and renders an MP4, optionally with narration. Use it when: Whiteboard / marker-drawn explainers, a 'drawing itself' look for diagrams, educational shorts.

**manim-skill**: A skill of rules and patterns for writing correct, good-looking Manim scenes (Community edition and ManimGL): scene structure, animations, camera, text/LaTeX, 3D, updaters, performance. Use it when: Maths, algorithms, data-structure and physics explainers; any 'animated diagram' with moving arrows/graphs/shapes.

**manim-community**: The community-maintained Manim library (Python) behind most 3Blue1Brown-style videos: shapes, text, graphs, axes, vector fields, 3D scenes, updaters, camera moves. Use it when: Maths/algorithm/physics explainers, graph and chart reveals, animated equations (as text), 'how X works' diagrams, loading-bar style graphics.

**manim-3b1b**: The original Manim by 3Blue1Brown (the `manimlib` package). Use it when: Reference for how the original 3b1b scenes are written (older videos' code patterns, interactive embed).

**javascript-animation-skills**: Two skills by iart-ai: `javascript-animation` (hand-drawn style canvas animation with no image assets, every frame drawn in JS) and `soundtrack` (compose and synthesise a score in code that fits the cuts and syncs to the visuals). Use it when: Quick code-drawn animation plus a matching original soundtrack.

**codixel**: A pixel-art method that starts from a reference image (not imagination): remove background, quantise to a palette, clean up edges, outline/selout/rim light, bones and rigged animation, sheets and GIFs, via the `core/pixel.js` library. Use it when: Pixel characters/animals/objects that look good because they come from a real picture.

**pixel-art-studio**: A self-contained pixel studio (`scripts/pixelstudio.py`): Sprite canvas, palettes and ramps, ellipses/lines/outline/selout, dithering, tiles/tilesets, animation frames, previews and exports (PNG, GIF, spritesheet), plus a pattern/palette/validation reference and a library of studied styles. Use it when: Original pixel characters, items, tiles and animated sprites for retro-style shorts; also build sprites for the three-panel look-check loop (see, critique, fix).

**pixel-art-engine-skill**: Rules and API sketch for an indie-game pixel look: 480x270 art upscaled x4, palettes (day/dusk/night) with Bayer dithering, parallax, auto-outlined characters with 16 expressions, walk/jump, emote bubbles, dither/diamond/iris/block transitions, RPG dialogue-box captions. Use it when: Use the RULES to direct any pixel video (pixel discipline, motion on 12 fps steps, punch-in medium shots, transitions at every seam, text only in the caption box).

**aseprite-plugin**: A Claude plugin whose skills drive the Aseprite pixel editor through MCP tools: pixel-art stills, pixel-animation (idle/walk/attack, ambient loops, frame timing, tags), dithering and shading polish, export (PNG/GIF/spritesheet/atlas), and live editing in an open window. Use it when: PC-ONLY for the tools (needs Aseprite installed and the MCP server).

**awesome-claude-video-skills**: A catalogue (README + `data/skills.json`) of video-related Claude skills by type, with stars. Use it when: Look here when Joey asks 'is there a skill for X?' before searching the web.

**claude-ai-music-skills**: A Claude Code plugin built around Suno: lyric writing/review/refining, prosody and pronunciation checks, album concepts, research agents, mixing and mastering engineers, promo copy, release kit, cover-art direction, plus Python tools (audio analysis, mastering, quality checks) and genre guides (`genres/`, ~10 MB of notes). Use it when: The KNOWLEDGE and QA side of music: lyric craft, song structure, genre references, loudness/mastering targets, release checklist.

**music-gen-skill**: Compose notes with `mido`/MIDI (melody, chords, bass, drums on channel 10) and render real instrument sound with a SoundFont; falls back to direct synthesis. Use it when: Original instrumental music for a video when Suno is unavailable: a loop, a bed, a jingle, a simple song backing track.

**claude-skills-base**: Two music skills from a community base of Claude skills: `music-generation` (compose with music21, learn from MIDI, render with real instruments) and `code-to-music` (code -> mp3, with traditional and electronic pipelines). Use it when: Electronic / lo-fi / house-style backing tracks made fully by synthesis, and a MIDI toolbox (inventory, transform).

**music-skills-vocaler**: Plain-instruction skills: chord-progression-builder, melody-writer (note names + rhythm), song-structure, hook-writer, lyrics-writer, rhyme-checker, lyric-translator, instrument-selector/expert, genre-expert, mixing-feedback, music-prompt-engineer and ai-song-formatter (Suno/Udio/ACE-Step/ElevenLabs/etc.), youtube-background-music, playlist-video-planner, ad-jingle, game-soundtrack, podcast-intro, music-video-concept, cover-art-director, artist-branding. Use it when: Music THINKING for any short: choose chords/structure, write a hook, pick instruments, write the prompt Joey pastes into a music AI, get mix advice from measured numbers.

**stickman-video-director**: Turns a topic, notes, article or script into a finished 2D stickman or whiteboard animated video (minimal line art, VideoScribe-style whiteboard, Greek myth, thriller, retro CRT, pixel, rubber hose, Ghibli, meme). Use it when: Faceless explainer/story channels and shorts.

**artemnovitckii-claude-animation-skills**: A set of animation skills by artemnovitckii for producing code-drawn animation with Claude; see its README for the list. Use it when: Extra recipes when anidoodle or cartoon-shorts do not fit; compare approaches before building.

**buildwithhanif-claude-animation-skill**: A single animation skill by buildwithhanif for making animations with code. Use it when: Another take on code animation; compare with claude-animation-base and anidoodle.

**screenwriting-skills**: A screenwriting plugin: Truby story anatomy, character bio and conflict, scene craft, writers' room, Japanese screenwriting, Chinese opera playwriting and more. Use it when: CREATIVITY for story: when a skit or series needs a stronger premise, character conflict, scene turn or ending.

**youtube-marketing-skills**: Claude skills for YouTube channel marketing: titles, thumbnails, descriptions, SEO and growth strategy, with a small Node helper. Use it when: Packaging a finished video: title, thumbnail text, description; channel strategy questions.

**viral-video-decomposer**: Given links, screenshots, transcripts or a reference video, produces a shot-by-shot table, why-it-works mechanics, reusable structure, batch topic variables, script/storyboard/prompt and a JSON brief (Chinese-first). Use it when: Idea generation by reverse engineering what already works: Joey pastes a transcript or describes a viral video, Claude extracts the structure and writes 3 fresh variants in our look.

**laoxu-video-script**: A teaching method for finding positioning and topics, and writing voiceover scripts with hook / logic / 'AI smell' / shareability self-checks. Use it when: Use its script self-check on any script before voicing; also for 'what niche or topic' conversations.

**viralforge**: Analyses a viral short's structure, replicates it with a different product/script and generates 10 costed A/B variants. Use it when: Idea and variant generation for a series; A/B hooks.

**claude-faceless-shorts-creator**: Five skills: make-short (topic -> script + beats.json -> TSX beats over a persistent canvas -> phone-scale QA -> render -> voice with word-synced captions -> SFX audition -> music bed), make-ai-short, suggest-sfx, make-vox, vidtsx-2d-generator. Use it when: A full pipeline for niche explainer shorts (chess, maths, dev tips, Excel).

**papercut-explainer**: Papercut reels end to end: strategy, hook, script, storyboard, voice, build, QA, setup. Use it when: A distinctive, cheap-to-render look for explainers about a repo, product or announcement.

**paper-reel**: A free, local pipeline: Kokoro voice, whisper.cpp word timing, canvas + Playwright + ffmpeg; mascot box with hats, typing terminal bar, counter cards, word chips for captions, soft lo-fi bed. Use it when: Same cut-paper look as papercut-explainer but built for free local tools, so the closest to our sandbox.

**khan-explainer**: Narrated blackboard lessons with hand-drawn arrows, circles and captions, including drawing over product screenshots and clips cut from a longer video. Use it when: Teach-a-concept shorts and annotated app walkthroughs.

**lumreels**: Turns text into 9:16 videos with many named styles; ships a Node/Python server, style definitions and an MCP interface. Use it when: Source of style ideas and scene code patterns for vertical reels; many ready-made style definitions to copy.

**pdoomvideo**: Reference source for a full AI-made music video (watercolour p5.js look). Use it when: Study how a whole song video is structured in code (scenes on a beat grid).

**vocaloid-style-mv-pipeline**: A pipeline skill for producing a Vocaloid-style music video: concept, character, shots, assembly. Use it when: Music-video projects (a song project in `projects/`).

**paint-mv-skills**: paint-mv, paint-mv-storyboard, paint-mv-animate, paint-mv-render: painted-style MV with a Remotion template. Use it when: Painted/illustrated music videos and lyric-driven scenes.

**lyric-mv-kit**: From a song (Suno or own) to a lyric MV: visual system and motif, word-by-word lyrics on measured beats, frame-by-frame render. Use it when: Lyric videos.

**dancing-notes**: A glowing ball bounces along the noteheads of a score in 3D, synced to the music; songs are easy to swap. Use it when: A satisfying visual for a music short (piano-tutorial style).

**subtle**: Local transcription and animated captions (39 styles), editable word timing, text-behind-speaker, keyword highlight, SRT export, visual checks. Use it when: Caption STYLES to borrow: 39 looks to copy into our `scripts/captions.py` or HTML captions.

**code-video-showcase**: 30-90 s showcase films: 8 s opening, 11 style segments with cards, montage flashes, cinematic ending; every frame drawn in code and every sound synthesised in Python, assembled by ffmpeg. Use it when: Beat-synced montage shorts and showreels; the synthesised-music approach is reusable.

**make-the-film**: A working method for open briefs (a one-line prompt, launch film, title sequence, showreel): you own the film end to end, picture and sound. Use it when: Mindset and process for CREATIVE direction when Joey says 'surprise me'.

**wish-motion-skills**: Three skills: claude-promo (high-tempo geometric match-cut film), real-music, music-mv. Use it when: Rhythmic abstract promo shorts and music-first video design; good creative-direction ideas for sound-led edits.

**explainroo**: An explainer-video tool with a local voice made on this computer; Remotion project and a skill. Use it when: Explainer, how-to and launch videos with built-in local TTS; compare with our Kokoro pipeline.

**line-art-animation**: Two skills for thin-ink line-art animation components: characters that walk, run and cycle, scenes with wind, lit windows and day/night, exportable to video. Use it when: Ink/doodle look, cozy loops, living illustrations.

**mort1d-motion-graphics-skills**: Directs a motion-graphics film itself (from words, a site, a repo, screenshots, clips): HTML scenes rendered frame by frame in headless Chrome with real motion blur and a score composed on the same beat grid. Use it when: Promos and showreels; strong on music-picture sync.

**video-agent-skills**: A creator toolkit: broll (index your own clips), short-editing (place B-roll full screen), editing, clips, youtube-editing, outliers (find videos that outperform), steal (borrow structures), studio-script, vox, insta-audit, publish, short-translate and more. Use it when: EDITING and CONTENT STRATEGY around real footage Joey supplies, and idea research (outliers, steal, insta-audit).

**stickman-skill**: Stickman story videos with a free built-in voice, plus YouTube titles and thumbnail prompts. Use it when: Stickman shorts; close to our look.

**stick-figure-shorts**: Films acted out by white round-head characters with ink outlines and stick limbs on moody one-light sets; plain subtitles only; word-timed voice. Use it when: Nearly our deadpan look in 2D: use it for storytelling rules (acting over text, one light, props) and apply them in `engines/three3d`.

**claude-mv-skill**: Storyboard, p5.js + p5.brush frames rendered in headless Chrome, ffmpeg encode; for animations, music videos, lyric videos and loops. Use it when: Painterly music videos; the method behind the P(doom) video.

**vibe-motion-skills**: A collection of Remotion/Python motion skills: WeChat-style chat animation, light spotlight, three.js earth, candlestick chart, printed curtain, fisheye motion, vinyl player, Chladni plates, claude-typer, procedural fish, colorize, Disney animation rules, perspective illusion, ruler progress, brand launch, 3D ticker, pixel2motion. Use it when: Quick signature visuals for shorts (chat-story look, chart reveal, typing effect, spotlight).

**motion-graphics-skill**: A director-style workflow: explain the process, take references and story, write the voiceover script, build code-drawn scenes, edit. Use it when: Hooks and reels with a clear workflow; an alternative to our router for motion-graphics-heavy ideas.

**video-shot-analysis-feishu**: Extract shot screenshots with ffmpeg and analyse a video shot by shot; writes results to a Feishu/Lark Base. Use it when: Use only the ffmpeg shot-extraction and analysis method for studying a reference video Joey uploads; skip Feishu.

**reelbench-skills**: Three skills for inspecting a video: sync checking, scrubbing frames, finding shot boundaries. Use it when: QA of our own renders: confirm audio/video sync and cut points without watching.

**viral-content-skills**: Seven social-media skills: viral-hooks, viral-short-form, viral-short-form-ideas, viral-tiktok-content, viral-instagram-reels, viral-youtube-shorts, viral-captions-and-ctas. Use it when: IDEA GENERATION and packaging: the first stop when Joey asks 'what should we post?' for TikTok.

**social-media-skills**: 17 skills: reels-scripting, hook-generator, niche-research, content-matrix, post-writer/formatter/scorer, profile-optimizer, voice-builder, newsletter-voice, pinned-comment, youtube-thumbnail, quote-post, carousels, infographics, analytics dashboard. Use it when: Content PLANNING and STRATEGY: find a niche, build a content matrix (themes x formats), score a draft before posting, optimise the profile, keep a consistent voice.

**anthropic-creative-skills**: Five Anthropic example skills for creative output: algorithmic-art (p5.js generative art with seeds), canvas-design (poster / visual philosophy -> PNG/PDF), slack-gif-creator (optimised animated GIFs), theme-factory (10 ready themes), brand-guidelines. Use it when: Generative background art, poster and thumbnail design, small animated GIF loops, consistent colour/type themes for a channel.

**remotion-skills**: Remotion's own skill set for building videos in React: project creation, best practices, captions, multimedia, elements, interactivity, maps, SaaS templates, rendering, studio, upgrading, markup, plus licence helpers. Use it when: Any Remotion-based route in this repo (style-short, claude-faceless-shorts-creator, explainroo, papercut, paint-mv).

**bang-motion**: A skill for browser motion graphics that move like video, not slides: openers, promos, bumpers, kinetic typography and five explainer styles, built with HTML, CSS, GSAP (and Three.js when needed), 16:9 or 9:16. Use it when: Fast kinetic-type and promo shorts without Remotion: GSAP timelines rendered frame by frame in headless Chrome.

**hypit**: A video-directing runtime and skill built around the Hypit service: author scenes in its markup, mix generated media and components, 'clone a viral video' workflows. Use it when: Reference for a different directing model and for ideas ('replicate structure with new words/B-roll, ship variants').

**diffusionstudio-lottie**: A skill for writing Lottie animations from text (icons, loaders, logo/type animation, lower thirds, data/stat animations, camera moves) and checking them in a local Skia Skottie player. Use it when: Animated logos, loaders, lower thirds and chart reveals as Lottie JSON; compare with `modules/lottie-motion-design.md`.

**animate** (cth9191/animate): draws short explainers, histories and stories in code in one of 7 hand-made looks (cut paper, crosshatch ink, riso print, sketchbook, math, pixel, isometric) with a built-in story grammar, beat-cutting and voice timing. Say: *"45 s history of the bicycle in cut paper"*.

**openmotion** (nexu-io/openmotion): "recreate this video with my own brand". We keep its 9 skills, 289 template references (Motion.md = shot-by-shot timing notes) and design systems as a library; the app itself needs its cloud service, so we render with HyperFrames. Say: *"make it paced like this promo but about my app"*.
