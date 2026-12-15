# MODULE: claude-ai-music-skills (large music-production skill pack (~63 skills): lyrics, mixing, mastering, album planning, release prep)

## PURPOSE
A Claude Code plugin built around Suno: lyric writing/review/refining, prosody and pronunciation checks, album concepts, research agents, mixing and mastering engineers, promo copy, release kit, cover-art direction, plus Python tools (audio analysis, mastering, quality checks) and genre guides (`genres/`, ~10 MB of notes).

## WHEN
The KNOWLEDGE and QA side of music: lyric craft, song structure, genre references, loudness/mastering targets, release checklist. Its sound generation needs Suno (not reachable here): use it to prepare lyrics and prompts, then Joey generates in Suno and brings the audio back for edit/mix/measure.

## SETUP
`skills/shorts-studio/vendor/claude-ai-music-skills`. Python tools in `tools/` (analysis, mastering, QA): Joey's research session ran the analyzer, mastering tool and quality checker successfully in this sandbox (`pip install -r requirements.txt` first). Not re-run in this session.

## RECIPES
- `skills/lyric-writer`, `lyric-reviewer`, `lyric-refiner`, `pronunciation-specialist` for words.
- `skills/mastering-engineer`, `mix-engineer` + `tools/mastering` for loudness (our target for shorts is -14 LUFS, true peak <= -1.5 dBTP).
- `skills/music-video`, `lyric-video`, `promo-writer`, `release-kit` for the release side.
- `genres/` for genre vocabulary to write better music prompts.

## GOTCHAS
Many skills point at Suno and the `/bitwize-music:` plugin commands; ignore those and use the method text. The plugin's database/MCP servers (`servers/`) are not used here.

## SKIPPED
Suno generation (blocked), cloud uploader, migrations/tests dirs trimmed.

## CREDIT
https://github.com/bitwize-music-studio/claude-ai-music-skills (see LICENSE in the folder)
