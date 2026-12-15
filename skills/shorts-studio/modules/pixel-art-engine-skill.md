# MODULE: pixel-art-engine-skill (design spec for a Canvas pixel-art video engine (skill text only, pasted by Joey))

## PURPOSE
Rules and API sketch for an indie-game pixel look: 480x270 art upscaled x4, palettes (day/dusk/night) with Bayer dithering, parallax, auto-outlined characters with 16 expressions, walk/jump, emote bubbles, dither/diamond/iris/block transitions, RPG dialogue-box captions.

## WHEN
Use the RULES to direct any pixel video (pixel discipline, motion on 12 fps steps, punch-in medium shots, transitions at every seam, text only in the caption box). The engine code itself was not supplied.

## SETUP
`skills/shorts-studio/vendor/pixel-art-engine-skill/UPSTREAM-SKILL.md`. No code. If Joey sends the engine repo later, vendor it and replace this note.

## RECIPES
Build with pixel-art-studio / codixel / anidoodle(pixel) and apply these rules; for vertical use 270x480 art x4.

## GOTCHAS
Do not pretend the API (`punch`, `say`, `pip`, `juno`...) exists here.

## SKIPPED
Engine code (never provided).

## CREDIT
Pasted by Joey from his video-clone project.
