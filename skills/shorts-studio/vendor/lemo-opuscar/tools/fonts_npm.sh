#!/bin/sh
# [shorts-studio] Fetch OFL fonts from npm (@fontsource) when github.com/google/fonts is blocked (the sandbox returns 403 for it).
# usage: sh fonts_npm.sh <outdir> <fontsource-id>[:weight[:style]] ...   e.g. sh fonts_npm.sh film/fonts dela-gothic-one kanit:900:italic barlow-semi-condensed:700
# Writes <id>-<weight>-<style>.woff2 (latin subset) and fonts.css with ready @font-face rules (family name = id with spaces).
# For a library demo whose fonts.css expects Name.ttf: copy the woff2 over that file name (Chrome reads by content) or edit the url().
set -e
OUT="$1"; shift; [ -n "$OUT" ] && [ $# -gt 0 ] || { sed -n 2,5p "$0"; exit 1; }
mkdir -p "$OUT"; OUT=$(cd "$OUT" && pwd); T=$(mktemp -d); cd "$T"; npm init -y >/dev/null 2>&1
for spec in "$@"; do
  id=${spec%%:*}; rest=${spec#*:}; [ "$rest" = "$spec" ] && rest=""
  w=${rest%%:*}; [ -z "$w" ] && w=400
  st=${rest#*:}; { [ "$st" = "$rest" ] || [ -z "$st" ]; } && st=normal
  npm i "@fontsource/$id" --no-audit --no-fund >/dev/null 2>&1 || { echo "no such fontsource package: $id" >&2; continue; }
  f="node_modules/@fontsource/$id/files/$id-latin-$w-$st.woff2"
  [ -f "$f" ] || { echo "missing $f (weights available:)" >&2; ls node_modules/@fontsource/$id/files | grep latin- | grep woff2$ | tr '\n' ' ' >&2; echo >&2; continue; }
  cp "$f" "$OUT/$id-$w-$st.woff2"
  fam=$(echo "$id" | sed 's/-/ /g')
  echo "@font-face { font-family: '$fam'; font-weight: $w; font-style: $st; src: url($id-$w-$st.woff2) format('woff2'); font-display: block; }" >> "$OUT/fonts.css"
done
rm -rf "$T"
