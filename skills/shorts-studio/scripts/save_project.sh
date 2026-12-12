#!/bin/sh
# save_project.sh "message" [--dry]   commit and push everything new in this repo copy (projects, library, docs, catalog, our changes).
# Safe by design: refuses files over 95 MB (GitHub limit 100 MB), warns over 40 MB, never adds frames/ or node_modules, never force-pushes.
# Needs GH_TOKEN (the key Joey gives) in the environment, or an already-linked GitHub connection. Run from anywhere inside the repo copy.
set -e
MSG="${1:?usage: save_project.sh \"message\" [--dry]}"
cd "$(git rev-parse --show-toplevel)"
for x in projects catalog docs CHANGELOG.md README.md CLAUDE.md skills .gitignore; do [ -e "$x" ] && git add -A -- "$x"; done; true
git reset -q -- '*/frames/*' '*/node_modules/*' 2>/dev/null || true
BIG=$(git diff --cached --name-only -z | xargs -0 -I{} sh -c 'f="{}"; [ -f "$f" ] && s=$(stat -c %s "$f") && [ "$s" -gt 41943040 ] && echo "$s $f"' || true)
if [ -n "$BIG" ]; then echo "$BIG" | while read s f; do
  if [ "$s" -gt 99614720 ]; then echo "TOO BIG (>95 MB), not saved: $f. Shrink it: ffmpeg -i in.mp4 -c:v libx264 -crf 24 -c:a aac -b:a 128k out.mp4"; git reset -q -- "$f"; else echo "warning: large file $((s/1048576)) MB: $f"; fi; done; fi
git diff --cached --quiet && { echo "nothing new to save"; exit 0; }
git diff --cached --stat | tail -8
[ "$2" = "--dry" ] && { echo "(dry run: nothing committed)"; git reset -q; exit 0; }
git commit -q -m "$MSG

Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>
Claude-Session: ${CLAUDE_SESSION_URL:-https://claude.ai/code}"
if [ -n "$GH_TOKEN" ]; then H="Authorization: Basic $(printf 'x-access-token:%s' "$GH_TOKEN" | base64 -w0)"; git -c http.extraHeader="$H" -c http.postBuffer=524288000 push -q origin HEAD:main 2>&1 | grep -v "^remote:" | tail -3
else git push -q origin HEAD:main 2>&1 | grep -v "^remote:" | tail -3; fi
echo "saved: $(git rev-parse --short HEAD)  $MSG"
