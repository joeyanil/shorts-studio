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
