# MODULE: subtle (animated word-by-word captions, 39 styles, SRT export, beat-synced lyric videos)

## PURPOSE
Local transcription and animated captions (39 styles), editable word timing, text-behind-speaker, keyword highlight, SRT export, visual checks. Uses faster-whisper for transcription.

## WHEN
Caption STYLES to borrow: 39 looks to copy into our `scripts/captions.py` or HTML captions.

## SETUP
`skills/shorts-studio/vendor/subtle`. Read, NOT run in this session (no start check yet): run `sh scripts/probe.sh`, then a one-still test before relying on it. Transcription needs Whisper weights from Hugging Face (blocked): supply words yourself.

## RECIPES
Copy a caption style's CSS/JS; feed `words.json` from `scripts/srt_to_words.py` or Kokoro timestamps.

## GOTCHAS
Whisper blocked.

## SKIPPED
Media removed (images, audio, video, fonts); code, docs and templates kept.

## CREDIT
https://github.com/0xpratzyy/subtle (MIT)
