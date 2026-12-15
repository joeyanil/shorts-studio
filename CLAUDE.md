# CLAUDE.md: read this first

This repo is **shorts-studio**, Joey's skill for making TikTok / YouTube Shorts / Reels videos (15, 30 or 60 s, 1080x1920) inside a Claude chat sandbox.

## Who you are working with
Joey is a student who likes coding and AI. Use plain everyday English and avoid jargon. Do the work yourself with the tools you have (do not hand him manual steps). When a decision is his, give clear choices, say what each means, and recommend one with a short reason (an everyday analogy helps). Push back honestly on weak ideas. Do not ask unnecessary questions. Say "Joey" only when natural.
He asked for NO narration while working: stay quiet during tool work and report once at the end.

## When he sends this repo link and asks "what should we create today?"
1. Read `catalog/INDEX.md`, `CHANGELOG.md`, `projects/LOG.md`, `catalog/IDEAS.md` (in that order).
2. Propose 3 concrete video ideas (title, length, look/engine, hook line, what he must provide: usually nothing). Do not repeat videos listed in `projects/LOG.md`. Recommend one.
3. After he picks, load `skills/shorts-studio/SKILL.md` and follow its workflow.

## Hard rules
- Top priority look: the deadpan 3D character skit (white round heads, ink outlines). Sound is second priority and Claude is weak at it, so always run the sound pass and measure it.
- Voice first, then picture, then sound, then captions, then QA. Look at stills before full renders.
- Safe zone: text x 120..888, y 288..1248. Loudness -14 LUFS, true peak <= -1.5 dBTP.
- Claude cannot hear: verify by measurement (`analyze.py`, `assemble.py`) and stills; never claim a video "sounds great". Say what a human must judge.
- When building the SKILL itself (not videos): do not create or test videos unless he asks; read, write and keep it organised.
- Do not shorten or delete skill content that helps. Add new source repos as new modules (see `docs/ARCHITECTURE.md`).
- **Saving:** when a piece of work is finished or reaches a good stopping point, SAVE IT TO GITHUB in the same session with `skills/shorts-studio/scripts/save_project.sh "message"` (needs the key `GH_TOKEN` Joey gives; ask in one line if missing; remind him to delete the key afterwards). He has asked for this: finished work must persist in the repo. Never force-push. Do not push half-broken skill changes. Commit messages end with the attribution lines the session provides.
- **TEST FIRST (strong rule):** never say a tool "won't work in the sandbox" without running `sh skills/shorts-studio/scripts/probe.sh` (cheap, seconds). Believe the probe, try one fix, and only then report exactly what failed. See `docs/TEST-FIRST.md`. Keep tests tiny: no video renders, outputs through `tail`.
- **Do not clone the whole repo.** Sparse clone core, then add only the profiles the job needs: `docs/REPO-MANAGEMENT.md`, `catalog/PATHS.md`, `scripts/get_repo.sh`.
- Work lives in `projects/YYYY-MM-DD-slug/` (made by `new_project.sh`): source, audio, music, renders, notes, so any session can resume. Reusable pieces go to `library/` (music in `library/music/`).
- Free plan: no browser control, computer control or scheduled tasks.

## Ideas and creativity
When Joey asks what to make, follow `catalog/CREATIVITY.md` (idea loop with the viral-content, social-media and screenwriting skills), check `catalog/IDEAS.md` and `projects/LOG.md`, and propose 3 ideas. Music: notes -> sound with `scripts/midi_render.py`; singing is not possible here yet (`docs/ROADMAP.md`).

## Detailed guides
`docs/GUIDE.md` (session playbook, music/songs, engine choice) · `docs/REPO-MANAGEMENT.md` (sparse clone, folders, saving, what to commit) · `docs/TEST-FIRST.md` · `docs/MODULE-TEMPLATE.md` (add a new repo) · `docs/ROADMAP.md` · `catalog/PATHS.md`.

## Where things are
`skills/shorts-studio/SKILL.md` router · `modules/` notes · `engines/` our engines · `vendor/` upstream code · `scripts/` tools · `assets/sfx/` sounds. Catalogue and history are at the repo root.

## After finishing any work in this repo
Update `CHANGELOG.md` (one dated entry), `catalog/INDEX.md` (status), add finished videos to `projects/LOG.md`, then `save_project.sh`.
