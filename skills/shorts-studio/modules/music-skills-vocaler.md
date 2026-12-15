# MODULE: music-skills-vocaler (instruction-only music skills (chords, melody, structure, prompts for AI music models, mixing feedback))

## PURPOSE
Plain-instruction skills: chord-progression-builder, melody-writer (note names + rhythm), song-structure, hook-writer, lyrics-writer, rhyme-checker, lyric-translator, instrument-selector/expert, genre-expert, mixing-feedback, music-prompt-engineer and ai-song-formatter (Suno/Udio/ACE-Step/ElevenLabs/etc.), youtube-background-music, playlist-video-planner, ad-jingle, game-soundtrack, podcast-intro, music-video-concept, cover-art-director, artist-branding.

## WHEN
Music THINKING for any short: choose chords/structure, write a hook, pick instruments, write the prompt Joey pastes into a music AI, get mix advice from measured numbers. Nothing to install.

## SETUP
`skills/shorts-studio/vendor/music-skills/skills/*/UPSTREAM-SKILL.md` (instruction only).

## RECIPES
Chain: `song-structure` -> `chord-progression-builder` -> `melody-writer` -> write MIDI (music-gen-skill) -> `midi_render.py` -> measure -> `mixing-feedback` using analyze.py output. For a short video: `youtube-background-music` + `hook-writer`.

## GOTCHAS
Advice only; verify numbers with `analyze.py`.

## SKIPPED
Nothing.

## CREDIT
https://github.com/Vocaler-AI/music-skills (MIT)
