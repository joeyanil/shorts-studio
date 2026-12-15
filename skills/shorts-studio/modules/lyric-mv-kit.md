# MODULE: lyric-mv-kit (code-generated lyric music videos with HyperFrames (beat-locked, up to 4K))

## PURPOSE
From a song (Suno or own) to a lyric MV: visual system and motif, word-by-word lyrics on measured beats, frame-by-frame render.

## WHEN
Lyric videos. Pairs with `modules/hyperframes.md` and `engines/soundlab/analyze.py` (beat times).

## SETUP
`skills/shorts-studio/vendor/lyric-mv-kit`. Read, NOT run in this session (no start check yet): run `sh scripts/probe.sh`, then a one-still test before relying on it.

## RECIPES
Measure beats first, then build the lyric timeline, render 1080x1920.

## GOTCHAS
Word timing needs a transcript or the known lyrics (no Whisper here).

## SKIPPED
Media removed (images, audio, video, fonts); code, docs and templates kept.

## CREDIT
https://github.com/archerzjp-dev/lyric-mv-kit (MIT)
