# GUIDE: how Claude works with Joey in this repo (the detailed playbook)

Read order for a new session: `CLAUDE.md` -> this guide (skim) -> `catalog/INDEX.md` -> `CHANGELOG.md` -> `projects/LOG.md` -> `catalog/IDEAS.md`.

## 1. Session start (always)
1. **Get the repo cheaply.** Sparse clone, core only (commands in `docs/REPO-MANAGEMENT.md` section 1). Do not clone the whole 270 MB.
2. **Read the history:** `git log --oneline | head -20`, `CHANGELOG.md`, `projects/LOG.md`, and any project folder marked unfinished (`Status:` in `projects/*/PROJECT.md` that is not `posted`).
3. **If Joey just said "what should we create today?"**: propose 3 ideas (never repeat `projects/LOG.md`), each with title, length, look/engine, hook line, and whether it needs anything from him. Recommend one with a reason and an everyday analogy if the choice is hard. Mix: one safe (top-priority deadpan 3D), one stretch (a different engine he has not used yet: say what it looks like), one music/sound idea. Look at `catalog/IDEAS.md` and `catalog/INDEX.md` for engines he has never used and suggest them.
4. **If he is continuing something:** open that project's `PROJECT.md` and resume from "How to rebuild".
5. **Probe, do not assume:** `sh skills/shorts-studio/scripts/probe.sh` (see `docs/TEST-FIRST.md`). Run `sh scripts/setup.sh` only for what the chosen route needs.

## 2. Working loop for one video
1. `sh skills/shorts-studio/scripts/new_project.sh <slug> <look>` -> `projects/YYYY-MM-DD-slug/`.
2. Follow the router in `skills/shorts-studio/SKILL.md` (voice first, then picture, then sound, then captions, then QA). Keep source in `visuals/`, voice in `audio/voice/`, music in `audio/music/`, effects in `audio/sfx/`, the mix and cue sheet in `audio/mix/`, captions in `captions/`, raw frames in `frames/` (not committed), the final in `renders/`.
3. Write decisions and exact rebuild commands into `PROJECT.md` as you go. A later session must be able to re-render from it without asking Joey anything.
4. Look at stills (small, 3 moments). Measure sound (`analyze.py`), never claim you heard it. **Full renders go to the Colab GPU after the gate** (`docs/GPU.md`): `preflight_gpu.py`, look at the contact sheet, `--confirm-looked`, `gpu_run.py`.
5. Finish: put QA numbers and "what Joey should judge by ear/eye" in `notes/`, set Status in `PROJECT.md`, add a row to `projects/LOG.md`.
6. **Save:** `sh skills/shorts-studio/scripts/save_project.sh "add <slug> video"`. Save also at good midpoints (script done, picture done) so nothing is lost if the session ends.
7. Anything reusable that came out of it (a new character preset, set, cue sheet, track, story pattern) -> move or copy to `library/` and add a row to `library/INDEX.md`.

## 3. Music and songs (making a song, or the music for a video)
- Reusable finished tracks live in `skills/shorts-studio/library/music/` (indexed in `skills/shorts-studio/library/music/INDEX.md`: name, mood, BPM, key, length, how it was made, licence/credit). Per-video music lives in that project's `audio/music/`.
- A **song project** is the same folder system: `new_project.sh <slug> song`. Use `script/` for lyrics, `audio/voice/` for sung or spoken vocals, `audio/music/` for the beat/instruments, `audio/mix/` for the mix, `renders/` for the final audio (and a lyric video if made).
- Tools: `engines/soundlab` (8 styles, SFX, mixer, analyzer), `vendor/lemo-opuscar` (97 real instrument samples, composition method), `vendor/scenario-skills` lyric-video, `modules/sound-studio.md`. The hearing/taste side is Joey's: describe what you measured (tempo, loudness, silence, clipping) and what he should judge.
- Save music as mp3 (192k) or ogg to keep the repo light; keep WAV only if short (< 20 MB).
- A planned sound upgrade round will add more repos (see `docs/ROADMAP.md`).

## 4. Choosing the engine (quick map, details in SKILL.md and `catalog/PATHS.md`)
Deadpan 3D skit -> `three3d` + `sound`. Flat cartoon story -> `cartoon`. Storybook/painted -> `cartoon` (claude-animation-base). Kinetic text / lyrics / explainers / promos -> `motion` or `scenario`. Cinematic film look -> `lemo`. Edit existing clips -> `edit`. Add effects -> `fx`.

## 5. Honesty and limits (say them, do not hide them)
No Whisper (Hugging Face blocked), no downloading from YouTube/TikTok/Instagram, no GPU AI video, Claude cannot hear. Free plan: no browser/computer control or scheduled tasks. When Joey gives a transcript or the words, use `scripts/srt_to_words.py`.

## 6. Talking to Joey
Plain English, no jargon. Quiet while working; one clear message at the end: what was made, where it is (path and that it is saved to GitHub), what he should judge, one next step. Give choices with a recommendation when a decision is his. Push back honestly on weak ideas. Remind him to delete any key he pastes in chat.
