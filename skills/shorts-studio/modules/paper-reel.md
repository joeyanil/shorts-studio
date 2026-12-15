# MODULE: paper-reel (faceless 9:16 explainer reel in cut-paper mascot style, fully local (Kokoro + whisper.cpp + canvas))

## PURPOSE
A free, local pipeline: Kokoro voice, whisper.cpp word timing, canvas + Playwright + ffmpeg; mascot box with hats, typing terminal bar, counter cards, word chips for captions, soft lo-fi bed.

## WHEN
Same cut-paper look as papercut-explainer but built for free local tools, so the closest to our sandbox.

## SETUP
`skills/shorts-studio/vendor/paper-reel`. Read, NOT run in this session (no start check yet): run `sh scripts/probe.sh`, then a one-still test before relying on it. whisper.cpp needs a model from Hugging Face (blocked): get word times from our Kokoro output or `srt_to_words.py` instead.

## RECIPES
Follow the skill; replace the whisper step with Kokoro word times.

## GOTCHAS
Whisper step blocked.

## SKIPPED
Media removed (images, audio, video, fonts); code, docs and templates kept.

## CREDIT
https://github.com/haiderfarooq3/paper-reel (MIT)
