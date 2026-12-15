# MODULE: viral-video-decomposer (break a viral video into shot-level structure, mechanics and reusable variables)

## PURPOSE
Given links, screenshots, transcripts or a reference video, produces a shot-by-shot table, why-it-works mechanics, reusable structure, batch topic variables, script/storyboard/prompt and a JSON brief (Chinese-first).

## WHEN
Idea generation by reverse engineering what already works: Joey pastes a transcript or describes a viral video, Claude extracts the structure and writes 3 fresh variants in our look.

## SETUP
`skills/shorts-studio/vendor/viral-video-decomposer`. Read, NOT run in this session (no start check yet): run `sh scripts/probe.sh`, then a one-still test before relying on it. Works on text/screenshots Joey supplies (it cannot download from TikTok/YouTube here).

## RECIPES
Ask Joey for a transcript or screenshots of the reference; decompose; map the structure onto an original idea (never copy the content).

## GOTCHAS
Reuse structure only, not someone's content.

## SKIPPED
Media removed (images, audio, video, fonts); code, docs and templates kept.

## CREDIT
https://github.com/sharon-laicc/viral-video-decomposer (MIT)
