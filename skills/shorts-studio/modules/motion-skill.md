# MODULE: motion-skill (reference image -> animated video through cloud models (Nano Banana + Seedance 2.0))

## PURPOSE
A /motion skill: reference image -> Nano Banana generates key frames -> Seedance 2.0 turns them into a video with a flat 'motion' graphic look. It is a prompt workflow around two paid cloud services.

## WHEN
Reference / inspiration only. It cannot run in this sandbox: it needs the Nano Banana and Seedance APIs, which are paid and on blocked hosts. Read it for the key-frame-then-video method and the prompt style.

## SETUP
`skills/shorts-studio/vendor/motion-skill/UPSTREAM-SKILL.md` and README. Nothing to install here.

## RECIPES
Steal the method: (1) design 3-5 key frames of one consistent style, (2) describe motion between frames in one sentence each, (3) keep the same palette and camera language. Rebuild the look with our engines (anidoodle, huashu, motionmaxxing) instead.

## GOTCHAS
PC/cloud only. Joey can use it himself with a Seedance account and paste results back; then Claude can edit, caption and mix them (`modules/ffmpeg-skill.md`, `scripts/assemble.py`).

## SKIPPED
Showcase videos (media removed).

## CREDIT
https://github.com/LunaAI519/motion-skill (MIT)
