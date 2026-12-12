#!/bin/sh
# new_project.sh <slug> [look]   create a tidy project folder inside the repo copy: projects/YYYY-MM-DD-<slug>/
# Example: sh scripts/new_project.sh boss-quits deadpan-3d     (kinds of work: video, song; just say what the look/engine is)
set -e
[ -n "$1" ] || { sed -n 2,3p "$0"; exit 1; }
ROOT="$(cd "$(dirname "$0")/../../.." && pwd)"
SLUG=$(echo "$1" | tr 'A-Z ' 'a-z-' | tr -cd 'a-z0-9-'); LOOK="${2:-unspecified}"
P="$ROOT/projects/$(date +%Y-%m-%d)-$SLUG"
[ -e "$P" ] && { echo "exists: $P"; exit 1; }
for d in script visuals audio/voice audio/music audio/sfx audio/mix captions renders frames notes; do mkdir -p "$P/$d"; done
cat > "$P/PROJECT.md" <<EOT
# $SLUG
- Created: $(date +%Y-%m-%d)   Look/engine: $LOOK   Length: ?   Platform: TikTok / Shorts / Reels
- Status: planning   (planning -> scripted -> voiced -> picture -> sound -> captions -> final -> posted)
- Hook:
- Idea / why it works:

## Decisions (Claude: write every choice here so any session can resume)
-

## How to rebuild (exact commands, in order)
1.

## Files
- script/      story and voice lines
- visuals/     film files, scenes, HTML, character presets used (the SOURCE: this is what lets us re-render)
- audio/voice  voice wavs + word times;  audio/music  music or songs made;  audio/sfx  custom effects;  audio/mix  cue sheet + final mix
- captions/    .ass/.srt
- renders/     FINAL mp4 (and a thumbnail). Only finals are committed.
- frames/      raw rendered frames (never committed; recreate from visuals/)
- notes/       feedback from Joey, QA numbers (loudness, peaks), what to change next time
EOT
printf 'frames/\ntmp/\n*.part\nnode_modules/\n' > "$P/.gitignore"
touch "$P/script/.keep" "$P/visuals/.keep" "$P/captions/.keep" "$P/notes/.keep"
echo "$P"
