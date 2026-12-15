# MODULE: claude-faceless-shorts-creator (faceless vertical shorts (1080x1920, ~40 s) as TSX/Remotion beats with word-synced captions and SFX audition)

## PURPOSE
Five skills: make-short (topic -> script + beats.json -> TSX beats over a persistent canvas -> phone-scale QA -> render -> voice with word-synced captions -> SFX audition -> music bed), make-ai-short, suggest-sfx, make-vox, vidtsx-2d-generator.

## WHEN
A full pipeline for niche explainer shorts (chess, maths, dev tips, Excel). Good structure to copy: beats.json plus phone-scale QA.

## SETUP
`skills/shorts-studio/vendor/claude-faceless-shorts-creator`. Read, NOT run in this session (no start check yet): run `sh scripts/probe.sh`, then a one-still test before relying on it. Remotion 4 (lockfile audited). Replace ElevenLabs with our Kokoro voice and word times (`engines/soundlab`, `scripts/srt_to_words.py`). Remotion needs CHROME_BIN and REMOTION_GL=swangle (see `modules/style-short.md`).

## RECIPES
Take the make-short workflow: topic -> script -> beats -> stills -> phone check -> voice -> captions -> SFX (`suggest-sfx` can use our `assets/sfx`).

## GOTCHAS
ElevenLabs steps are paid: skip.

## SKIPPED
Media removed (images, audio, video, fonts); code, docs and templates kept.

## CREDIT
https://github.com/hassancs91/claude-faceless-shorts-creator (MIT)
