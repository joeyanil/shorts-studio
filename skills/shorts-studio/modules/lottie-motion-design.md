# MODULE: LottieFiles motion-design (emotion -> motion, Disney numbers, choreography)

Source: https://github.com/LottieFiles/motion-design-skill (MIT, 1 skill: director/ + patterns/ + reference/). Overlaps ~60 % with iart motion principles
(modules/iart-motion-skills.md section 2 - read that first); this module keeps only what is NEW or sharper, and shows how to use it on 3D characters and overlays.

## PURPOSE
Pick the right motion for the FEELING of a beat, then give numbers for squash/stretch, anticipation, follow-through, stagger and layered depth. Works for any moving thing: a text pop,
a 3D character's reaction in engines/three3d (film files), a card in an HTML overlay.

## WHEN TO USE
Whenever a beat has an emotion to sell (surprise, awkward silence, smug, impact, sadness) and you must choose timing/ease/path. Also for diagnosing "feels cheap".

## RECIPES / KNOBS
### Emotion -> motion (use as the first decision of every beat)
| Emotion | Character | Path | Easing | Duration |
|---|---|---|---|---|
| Joy | bouncy, arcs, overshoot | curved, upward | ease-out-back | 200-400 ms |
| Calm | smooth flowing | gentle curves | sine in-out | 500-1000 |
| Urgency | sharp, fast, direct | straight | ease-out | 100-200 |
| Sadness / weight | slow, drooping | downward | cubic in-out | 600-1200 |
| Surprise / impact | sudden, expanding | radial out | ease-out-expo | 150-300 |
| Confidence | direct, decisive | straight horizontal | ease-out | 200-400 |
| Curiosity | exploratory, varied | circular/mixed | varied | 300-500 |
| Tenderness | soft | tiny curves | soft in-out | 600-1000 |
Paths: angular = tense/mechanical, curved = friendly, spiral = whimsical, vertical up = growth/win, vertical down = settling/loss, radial out = explosion, radial in = focus.
Colour pairing for overlays: blue trust/calm, green success (transition TO green, don't start there), red alert (flash then settle; horizontal shake), orange energy, purple mystery/premium, yellow quick pulses.
DEADPAN COMEDY RULE (3D skits): the reaction is mostly STILLNESS - hold 0.3-0.6 s with only a tiny drop/blink, then one decisive move. Sad/serious = 600 ms+; happy = 200-400 ms.

### Disney 12 in numbers
- Squash/stretch: squash scale ~[1.2, 0.8], stretch ~[0.85, 1.15], keep volume (width +20 % -> height down). Impact 2-4 f (30-65 ms), recover 4-8 f (65-130 ms). None for premium/luxury.
- Anticipation: opposite small move 100-200 ms, 10-20 % of the main action (button dips 3 %, card shifts 5-10 px). Skip under 150 ms.
- Staging: dim non-heroes to 40-60 % opacity (+2-4 px blur), hero enters 100-200 ms AFTER its supporting elements, one primary action per beat.
- Follow-through: children lag 50-150 ms behind parent, stop times offset 100-200 ms; lower spring stiffness = more trail.
- Arcs: 10-20 px perpendicular offset at path midpoint (5 px corporate, 20+ playful). Secondary action: 30-50 % of primary amplitude, 50-100 ms later, different easing.
- Timing: entrances 30-50 % longer than exits (exit = 65-75 % of enter). Exaggeration: playful 15-25 %, energetic 20-30 %, corporate 0-5 %, premium 0; overshoot 10-30 %, rotation +-5-15 deg.
- Linear ONLY for rotation, progress bars, timers, loops.
Recipes: button press = anticipation + squash/stretch + follow-through + secondary; success = exaggeration + secondary + squash + appeal; error shake = timing + slow-in/out, NO exaggeration (300-400 ms).

### Springs and materials
| Feel | stiffness | damping |   | Material | duration x | overshoot |
|---|---|---|---|---|---|---|
| very stiff | 400+ | 25-30 | | rigid (metal) | 1.2 | 0 % |
| standard | 250-350 | 18-24 | | elastic (rubber) | 0.8 | 15-25 % |
| bouncy | 150-250 | 10-15 | | fluid (water) | 1.5 | 5 % |
| very bouncy | 100-200 | 5-10 | | paper/card | 1.0 | 3-5 % |
| gentle | 100-150 | 20-25 | | smoke / glass | 2.0 / 0.9 | 0 |
Distance scaling: 50 px 0.8x | 100 px 1.0x | 200 px 1.3x | 300 px 1.5x | 400 px 1.6x | full screen 1.8-2.0x. Overshoot budget: success 5-10 %, error 0, celebration 15-25 %.
Extra easings: MD3 emphasized (0.05,0.7,0.1,1) for entrances, MD3 accelerate (0.3,0,1,1) exits, bounce settle (0.175,0.885,0.32,1.275), elastic snap (0.68,-0.55,0.265,1.55) for dramatic.

### Choreography (multi-element scenes, e.g. a title card with 5 pieces)
- Lead with the hero (largest displacement, boldest ease); everything else subtler. All elements enter from the SAME direction/origin (mixed directions = chaos).
- Counter-motion: hero enters left -> background shifts right at 20-30 % speed; hero lifts -> shadow spreads + softens 20-30 %.
- Sequence: setup 20-30 % | action 30-40 % | resolution 30-40 % of the beat; 100-200 ms stillness after resolution before the next motion. Four acts: anticipation 10-20 %, action 30-50 %, settle, rest.
- Stagger: micro 20-40 ms (<200 total), standard 50-100 (<400), dramatic 100-200 (<600), wave 30-60 (<500). Total stagger < 500 ms. Same easing family for all, vary only the start time; last item may overshoot slightly (punctuation).
- Shared trigger: everything starts within 50 ms of each other but may land staggered.
- Depth through speed: foreground 1.0x, midground 0.5x, background 0.2x displacement (parallax; also correct for 3D camera moves).
- Attention: leading motion (animate target before context), pointing motion toward the CTA, ambient motion in the periphery only.

### 8-step pre-flight (run per beat)
emotion? -> personality (Playful/Premium/Corporate/Energetic) -> primary property -> duration -> easing family -> hero -> secondary+ambient layers -> 1/3 rules.

## GOTCHAS / SKIPPED
- UI-centric examples (modals, forms, hover latency tables) are irrelevant to shorts - ignored. "Creator MCP" (LottieFiles file export) needs an account: skipped; Lottie JSON/dotLottie export is NOT possible here.
- Everything is in ms; convert with frames = ms * 30 / 1000 (3D film files use seconds).

## CREDIT
LottieFiles/motion-design-skill, MIT.

## VENDORED AT (added in the final sync)
`vendor/lottie-motion-design/` = the full LottieFiles motion-design-skill repo (text/code; media left out).
