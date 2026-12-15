# Ideas bank: formats, hooks, and ready-to-build video ideas

Use this when asked "what should we create today?". Pick ideas that are NOT in `projects/LOG.md`. Every idea names the look/engine so the build is immediate. All fit 15, 30 or 60 s.

## Winning short-form shapes
1. **Odd act as fact, then proof** (deadpan 3D): line 1 states a weird thing as normal ("I pay my boss to quit"), doubter mocks, hero calmly answers, the turn lands on the doubter, one real number + one analogy, last line cut mid-sentence to loop.
2. **Wrong-way explainer**: "Everyone says X. Here is why X is backwards" in 3 beats with a visual metaphor.
3. **Countdown / ranking**: 5-3-1 with a punch-in on each number (kinetic type or motion graphics).
4. **One-take fake-out**: sets up a serious scene, ends on a gag; sound drops out for 0.4 s before the reveal.
5. **Chat-story**: text-message thread with typing bubbles, reaction sounds, twist at message 7 (iart text-message pack).
6. **Tiny tutorial**: one trick, 3 steps, screen-style UI cards with ticks (Liquid Glass look).
7. **Lyric / beat edit**: huge words on the beat (scenario kinetic-music-video).
8. **Myth-bust with receipts**: claim card -> source card -> number counter.
9. **Before/after reframe**: video shrinks into a card, answer appears.
10. **Loop**: final frame/line flows into the first.

## Ready-to-build ideas by engine
### Deadpan 3D skit (engines/three3d)
- "My boss accepted my resignation... to pay him" (the 15 s `paycut` example expanded to 30 s).
- "I tried to return a sandwich after 3 years": the clerk calmly checks the receipt, the sandwich has a face on a screen.
- "The meeting that could have been an email": 4 coworkers, one whip-pan per useless sentence, ends on the email arriving.
- "Why you can't tickle yourself": hero explains with a real brain fact while tickling a prop; doubter tries it; the turn.
- "Ant farm landlord": tiny-world camera crane-down, deadpan rent dispute.
- "AI took my job" gag: office set, chair empties piece by piece, the monitor smugly smiles (draw faces on screens).
### 2D cartoon (cartoon-shorts, painted base)
- Underdog sports story in 45 s with a voice-keyed timeline; history in 60 s ("the day a bridge fell for a song").
- Wholesome painted storybook: a snail's marathon, emotional close-up at 80%.
### Motion graphics (hyperframes, motionmaxxing, onetake, scenario kinetic)
- "3 numbers that explain X" counters with Liquid Glass cards.
- Product/app teaser in 15 s: logo reveal, 3 features shown doing the thing, CTA.
- Lyric video for an original soundlab track (phonk 15 s).
### Edits
- Talking-head edit from Joey's phone clip (ghost-editor): captions, sfx, b-roll.
- Podcast -> 3 clips (claude-shorts): needs a transcript/SRT upload.
- Teardown of a viral video he uploads, then recreate its style (reverse-video + style-short).
### Effects spice (use inside any look)
- Anime impact burst + ドン lettering on the punch line (sakuga-vfx); pixel-art "level up" overlay (pixelfx).

## Sound-first ideas (Claude's weak spot, so practise it)
- Silent-office skit where every sound is a foley gag (footsteps, chair, sip).
- 15 s "build the beat" (sound lab music: each element enters on a cut).
- Audio-reactive lyric text on a synth phonk track with analyzer-checked tempo.

## Hook line bank (first 1-2 s)
"I did X and nobody believed me." · "This is what happens if you Y." · "Stop doing X. Do this instead." · "Nobody tells you this about X." · "Day 1 vs day 30." · "POV: you just found out X." · a visual shock (smash cut, scale gag) with no words.

## Checklist before proposing an idea
Does it need anything we cannot do (transcription, downloads, GPU, paid generators)? If yes, pick the nearest ready alternative and say so. Does Joey need to provide anything? Prefer ideas that need nothing.

## New formats unlocked 2026-12-14
- **It draws itself** (anidoodle / claude-drawing-skill): a picture appears stroke by stroke while a deadpan line is spoken; end on the finished image. 15 s, loops.
- **Chalkboard in 30 s** (khan-explainer / handdraw-skill): explain one idea with arrows and circles.
- **Pixel-art mini story** (pixel-art-studio + codixel): 270x480 art x4, RPG dialogue box captions, 12 fps steps.
- **Maths that moves** (Manim): a proof or algorithm in 30 s, Text() not LaTeX.
- **Make-the-song shorts** (music-gen-skill + `midi_render.py`): write a 4-chord loop, render it, make a lyric-less beat video; later add vocals when the sound round brings a singer.
- **Cut-paper explainer** (papercut / paper-reel): explain a new AI tool or app in 30 s.
- **Faceless niche shorts** (claude-faceless-shorts-creator): chess, maths, dev tips; beats.json workflow.
- **Series bible**: pick a niche with `social-media-skills`, make a content matrix, plan 12 episodes, commit it to `projects/_planning/`.
