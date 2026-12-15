# MODULE: reelbench-skills (video-sync, video-scrub, video-shots skills (check sync and inspect video quickly))

## PURPOSE
Three skills for inspecting a video: sync checking, scrubbing frames, finding shot boundaries.

## WHEN
QA of our own renders: confirm audio/video sync and cut points without watching.

## SETUP
`skills/shorts-studio/vendor/reelbench-skills`. Read, NOT run in this session (no start check yet): run `sh scripts/probe.sh`, then a one-still test before relying on it.

## RECIPES
Use for QA after `assemble.py`.

## GOTCHAS
Check tool dependencies before relying on it.

## SKIPPED
Media removed (images, audio, video, fonts); code, docs and templates kept.

## CREDIT
https://github.com/eternityspring/reelbench-skills (Apache-2.0)
