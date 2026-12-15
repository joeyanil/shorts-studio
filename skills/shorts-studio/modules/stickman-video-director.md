# MODULE: stickman-video-director (stickman / whiteboard explainers and shorts in 20 styles, from a topic or script)

## PURPOSE
Turns a topic, notes, article or script into a finished 2D stickman or whiteboard animated video (minimal line art, VideoScribe-style whiteboard, Greek myth, thriller, retro CRT, pixel, rubber hose, Ghibli, meme). Engine A writes storyboards and video-model prompts; Engine B (code engine) renders deterministic video itself.

## WHEN
Faceless explainer/story channels and shorts. Stickman is close to our deadpan look (white heads, ink lines), so it is a strong second option and an idea source for story structure.

## SETUP
`skills/shorts-studio/vendor/stickman-video-director`. Read, NOT run in this session (no start check yet): run `sh scripts/probe.sh`, then a one-still test before relying on it. 24 MB of code/docs kept.

## RECIPES
Read `UPSTREAM-SKILL.md`, pick one of the 20 styles, use Engine B (code) so it renders here; pair with Kokoro voice and our captions/mixer.

## GOTCHAS
Engine A needs video-model services: use B only.

## SKIPPED
Media removed (images, audio, video, fonts); code, docs and templates kept.

## CREDIT
https://github.com/kaomei/stickman-video-director (MIT)
