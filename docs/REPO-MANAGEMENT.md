# REPO MANAGEMENT: how Claude gets, uses, saves and grows this repo

The repo is ~270 MB and ~9,000 files, mostly upstream code in `vendor/`. **Never clone all of it unless a job really needs every part.**

## 1. Get only what you need (sparse clone)
Only set `GH_TOKEN` when you must push (or the repo is private): `export GH_TOKEN=<key Joey gives>`, and never write it into any file.
Bootstrap on a fresh sandbox (nothing cloned yet), 3 commands:
```
git clone --filter=blob:none --depth 1 --sparse https://github.com/joeyanil/shorts-studio.git ~/shorts-studio
cd ~/shorts-studio && git sparse-checkout set catalog docs projects skills/shorts-studio/scripts skills/shorts-studio/modules skills/shorts-studio/library
sh skills/shorts-studio/scripts/get_repo.sh <profiles>      # adds parts, pulls latest
```
The repo is **private**, so the first clone needs the key. Set it for the shell with environment variables (nothing is written to disk):
```
export GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=http.extraHeader GIT_CONFIG_VALUE_0="Authorization: Basic $(printf 'x-access-token:%s' "$GH_TOKEN" | base64 -w0)"
```
`get_repo.sh` and `save_project.sh` do this for you whenever `GH_TOKEN` is set. Tested 2026-12-13: core clone = 0.7 MB, `three3d sound` adds up to 22 MB.

| Job | Profiles | Size added |
|---|---|---|
| Just plan / suggest ideas / read history | `core` (default) | ~1 MB |
| Deadpan 3D skit (top priority) | `three3d sound` | ~22 MB |
| Any video with voice/music/sfx | `sound` | ~12 MB |
| Cartoon / flat 2D shorts | `cartoon sound` | ~18 MB (cartoon alone ~6 MB) |
| HTML motion graphics, kinetic type, explainers | `motion sound` (+ `scenario` 2 MB, `packs` 3 MB) | ~31 MB (motion alone ~19 MB) |
| Film-look styles (99 styles) | `lemo sound` | ~49 MB |
| Cut / retime / reverse / edit existing clips | `edit` | ~18 MB |
| VFX, pixel art, easing/theatre references | `fx` | ~8 MB |
| Webcam mocap / AI-video notes (PC-only parts) | `mocap` | ~11 MB |
| Hand-drawn / painted / whiteboard looks | `draw sound` | ~46 MB |
| Pixel art | `pixel` | ~2 MB |
| Maths animation (Manim) | `math` + `sh scripts/setup_manim.sh` | ~10 MB + 400 MB env |
| Songs, backing tracks, lyric/music videos | `music sound` | ~36 MB |
| Ideas, hooks, scripts, strategy (no building) | `creative` | ~22 MB |
| Explainer/faceless/Remotion pipelines | `explainer sound` | ~64 MB |
| Everything | `all` | ~270 MB |

Rules: start with `core`, read `skills/shorts-studio/SKILL.md` and the one module note for the chosen route, then add ONLY that route's profile. Re-run `get_repo.sh` to add more; it never re-downloads what it already has. If a note says "see vendor/X", `get_repo.sh` has a profile containing X (see its header) or run `git sparse-checkout add skills/shorts-studio/vendor/X`.

## 2. Where things live (do not mix these up)
| Folder | Holds | Rule |
|---|---|---|
| `catalog/` | INDEX (status), IDEAS, START-HERE, WHAT-EACH-REPO-DOES, PATHS | Keep current after every change |
| `projects/` | One folder per video/song Joey and Claude make; `LOG.md` index | Everything needed to resume or re-render, plus the final video |
| `library/` | Reusable things: characters, prop catalogue, cue sheets, story templates, **music** | Promote reusable pieces from a project here |
| `docs/` | Guides (this file, GUIDE, TEST-FIRST, ARCHITECTURE, ROADMAP, MODULE-TEMPLATE) | |
| `skills/shorts-studio/` | The skill: SKILL.md router, modules/, engines/ (ours), vendor/ (upstream), scripts/, assets/ | Our work goes in engines/modules/scripts/library. `vendor/` is **read-only upstream code**: only change it for a bug fix, mark it `shorts-studio patch` in a comment, and list it in CHANGELOG |
| root | README, CLAUDE.md, CHANGELOG | |

## 3. Saving work (persist everything)
When a piece of work is finished or reaches a good stopping point, **save it to GitHub in the same session** so it is never lost:
```
sh skills/shorts-studio/scripts/save_project.sh "short plain message"      # commit + push
sh skills/shorts-studio/scripts/save_project.sh "message" --dry            # preview only
```
It adds projects/library/catalog/docs/skills changes, skips `frames/` and `node_modules/`, warns on files >40 MB, refuses >95 MB (GitHub's limit is 100 MB: re-encode), commits with the attribution lines and pushes to `main`. It never force-pushes. It needs `GH_TOKEN` (the key Joey gives that session) unless GitHub is already linked. If there is no key, **ask Joey for one in one line**, and tell him to delete it afterwards.
After saving: add a row to `projects/LOG.md`, update `CHANGELOG.md` and `catalog/INDEX.md` if the skill itself changed, then save again.
Commit small and often, each commit one topic ("add boss-quits project", "fix caption position"). Never rewrite history, never delete other people's files, pull before you push (`git pull --rebase origin main`).

## 4. What goes in git and what does not
- **Commit:** scripts, film/scene source, cue sheets, captions, notes, final `renders/*.mp4` (30-60 s at CRF 20-24 is ~5-25 MB), final music (mp3/ogg/wav up to ~20 MB), thumbnails, characters/presets.
- **Do not commit:** `frames/` (thousands of PNG/JPG), `node_modules/`, caches, model files (re-downloaded by setup.sh), WAV stems over ~20 MB (export mp3/ogg), raw screen captures.
- Big final video? `ffmpeg -i in.mp4 -c:v libx264 -crf 24 -preset veryfast -c:a aac -b:a 128k out.mp4`.

## 5. Adding a new source repo (Joey will keep sending more)
Follow `docs/MODULE-TEMPLATE.md`: read it fully, vendor the code into `skills/shorts-studio/vendor/<name>/` (rename its SKILL.md to `UPSTREAM-SKILL.md`, drop big media, keep code and docs), write `modules/<name>.md`, add a router row in `SKILL.md`, rows in `catalog/INDEX.md`, `catalog/WHAT-EACH-REPO-DOES.md`, `catalog/PATHS.md`, a profile line in `scripts/get_repo.sh`, run `npm audit --package-lock-only` where there is a lockfile, then CHANGELOG + save.

## Before every push
`python3 skills/shorts-studio/scripts/check_repo.py` (must print `problems 0`). After adding a skill: module note + tuple in `gallery/skills_data.py` + thumb in `gallery/thumbs/` + `python3 gallery/build_my_skills.py` + a line in `catalog/INDEX.md` + a profile in `get_repo.sh`. The `gallery` folder (about 3 MB with sheets) is part of the core clone so Claude can always show pictures; `MY-SKILLS.md` sits in the repo root.

## The GPU bridge repo
Shorts-studio is its own GPU mailbox: the `gpu-mailbox` branch of this repo (disposable, only jobs/results/status) is what Joey's Colab notebook watches; the worker is `engines/colab-bridge/worker.py` on `main`. `python3 skills/shorts-studio/engines/colab-bridge/bridge.py status` connects (needs `GITHUB_TOKEN`, env var only; creates the branch on first use). Sparse clones of `main` never download the mailbox branch. Run `bridge.py gc --yes` after fetching results. Joey's old Colab-GPU repo is not used.
