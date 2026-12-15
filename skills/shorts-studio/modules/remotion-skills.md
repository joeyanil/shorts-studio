# MODULE: remotion-skills (official Remotion agent skills: create, captions, render, studio, best practices, maps, SaaS, upgrade)

## PURPOSE
Remotion's own skill set for building videos in React: project creation, best practices, captions, multimedia, elements, interactivity, maps, SaaS templates, rendering, studio, upgrading, markup, plus licence helpers.

## WHEN
Any Remotion-based route in this repo (style-short, claude-faceless-shorts-creator, explainroo, papercut, paint-mv). Read `remotion-best-practices` and `remotion-captions` first; they save hours.

## SETUP
`skills/shorts-studio/vendor/remotion-skills`. Read, NOT run in this session (no start check yet): run `sh scripts/probe.sh`, then a one-still test before relying on it. Remotion in this sandbox: set CHROME_BIN=/usr/bin/google-chrome and REMOTION_GL=swangle; stills are cheap, full renders slow on 2 CPUs.

## RECIPES
`remotion-best-practices` for structure and performance, `remotion-captions` for word-timed captions (feed words.json), `remotion-render` for CLI flags (concurrency 2).

## GOTCHAS
Remotion licensing: free for individuals and small teams, a company licence is required for larger for-profit companies: read `remotion-license`. Joey as a student creator is normally fine, but tell him if the channel grows into a company.

## SKIPPED
Media removed (images, audio, video, fonts); code, docs and templates kept.

## CREDIT
https://github.com/remotion-dev/skills (see Remotion licence)
