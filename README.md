# shorts-studio

A single Claude skill that makes **15 / 30 / 60 second vertical videos (1080x1920) for TikTok, YouTube Shorts and Reels** from inside a Claude chat sandbox: script, 3D or 2D animation, voice-over, music, sound effects, captions and a measured loudness master. No GPU needed.

Built by Joey with Claude. It merges about 25 open-source projects plus our own 3D character engine and sound lab into one consistent toolbox, with one router (`SKILL.md`) that picks the right tool for each idea.

> **GPU:** light work happens in the chat, rendering happens on your Colab T4 (`docs/GPU.md`).

> **Joey: open `MY-SKILLS.md`** for pictures of every skill, video ideas and mixes. Pictures live in `gallery/`.

## Using it (for any Claude session)

Give Claude this repo link and say something like *"what should we create today for TikTok?"*. Claude should:

1. Read `CLAUDE.md` (rules and how to work here), then `catalog/INDEX.md` (everything built, with status), `CHANGELOG.md` (history), `projects/LOG.md` (videos already made) and `catalog/IDEAS.md` (hook and format bank).
2. Suggest 3 fresh ideas that fit what exists and have not been made yet.
3. Load `skills/shorts-studio/SKILL.md`, run `bash scripts/setup.sh`, and build the chosen video.

To use it as an installed skill: copy the folder `skills/shorts-studio/` into your Claude skills location (or upload it as a skill if your plan/org allows).

## What is inside

```
CLAUDE.md                 rules for any Claude working in this repo
README.md                 this file
CHANGELOG.md              what was built and when
catalog/INDEX.md          every engine and module: type, status, what it is good for
catalog/START-HERE.md      how Joey uses this repo (start here)
catalog/WHAT-EACH-REPO-DOES.md  plain-English guide to every source repo
catalog/IDEAS.md          video formats, hooks and ready-to-build ideas per engine
projects/LOG.md           log of finished videos (add one line per video)
projects/<date-slug>/     one working folder per video or song (source, audio, music, renders, notes)
docs/GUIDE.md             detailed playbook: session start, working loop, music/songs, engine choice
docs/REPO-MANAGEMENT.md   sparse clone, folder rules, saving/pushing, what to commit, adding repos
docs/TEST-FIRST.md        the rule: probe before saying a tool will not work (cheap tests)
docs/MODULE-TEMPLATE.md   checklist to add a new source repo
docs/ROADMAP.md           next rounds (sound hearing, new repos)
catalog/PATHS.md          which folders/profile each job needs, with sizes
docs/ARCHITECTURE.md      how the pieces fit, folder conventions, how to add a new source repo
skills/shorts-studio/     THE SKILL
  SKILL.md                router + workflow + specs (start here)
  modules/                one note per source repo or method (purpose, recipes, numbers, gotchas)
  engines/three3d/        our 3D character engine (three.js) and film API
  engines/soundlab/       voice (Kokoro), music, SFX, mixer, analyzer
  library/                reusable characters, props, cue sheets, templates
  vendor/                 full upstream code of each source repo (heavy media removed)
  scripts/                setup, doctor, assemble, captions, mocap converter
  assets/sfx/             CC0 and credited sound effects
```

## Looks it can make

Deadpan 3D character skits (top priority) · 2D cartoon stories · painted storybook animation · kinetic typography and lyric videos · motion-graphics promos and UI demos · talking-head edits · long-video to shorts clipping · anime and pixel-art effect overlays · colour grading · viral-video teardown and recreation. See `catalog/INDEX.md`.

## Honest limits

Claude cannot hear or watch video, so it verifies by measurement and still frames; a human judges taste. No transcription of real recordings (Whisper is blocked in the sandbox), no downloads from YouTube/TikTok/Instagram, no GPU video generation, and no paid cloud generators. Desktop apps (Friction, FreeMoCap) run on your own PC; the skill uses their output.

## Licences

Mostly MIT/Apache. `onetake` is PolyForm Noncommercial; GPL/AGPL material (`motionframe`, `friction-reference`, `freemocap-reference`) stays in its own folder with its LICENSE; lemo-opuscar docs are CC BY-NC with a permission to make your own films; some sampler instruments need credit. Details: `skills/shorts-studio/SKILL.md` section 7 and each module's CREDIT section.
