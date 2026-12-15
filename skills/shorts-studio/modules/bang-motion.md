# MODULE: bang-motion (HTML + CSS + GSAP cinematic motion graphics in the browser (promos, openers, kinetic type, 5 explainer styles))

## PURPOSE
A skill for browser motion graphics that move like video, not slides: openers, promos, bumpers, kinetic typography and five explainer styles, built with HTML, CSS, GSAP (and Three.js when needed), 16:9 or 9:16. Written in Indonesian with English code.

## WHEN
Fast kinetic-type and promo shorts without Remotion: GSAP timelines rendered frame by frame in headless Chrome.

## SETUP
`skills/shorts-studio/vendor/bang-motion`. Read, NOT run in this session (no start check yet): run `sh scripts/probe.sh`, then a one-still test before relying on it.

## RECIPES
Read the skill, build one HTML scene with a GSAP timeline, capture frames with Chrome (see `modules/motionmaxxing.md` for the capture approach), encode with `assemble.py`.

## GOTCHAS
GSAP loads from npm: install locally (no CDN in the sandbox).

## SKIPPED
Media removed (images, audio, video, fonts); code, docs and templates kept.

## CREDIT
https://github.com/bangtutorial/bang-motion (see LICENSE)
