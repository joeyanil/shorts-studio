# MODULE: explainroo (explainer video with local voice-over (no API key), Remotion)

## PURPOSE
An explainer-video tool with a local voice made on this computer; Remotion project and a skill.

## WHEN
Explainer, how-to and launch videos with built-in local TTS; compare with our Kokoro pipeline.

## SETUP
`skills/shorts-studio/vendor/explainroo`. Read, NOT run in this session (no start check yet): run `sh scripts/probe.sh`, then a one-still test before relying on it. Lockfile: `tar` override applied, audit clean.

## RECIPES
Follow its skill; if the TTS needs a download from a blocked host, use Kokoro.

## GOTCHAS
Remotion renders are slow on 2 CPUs: render stills first.

## SKIPPED
Media removed (images, audio, video, fonts); code, docs and templates kept.

## CREDIT
https://github.com/vincentsch/explainroo (MIT)
