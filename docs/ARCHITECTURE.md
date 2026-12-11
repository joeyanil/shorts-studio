# Architecture and conventions

## Layers
1. **Router**: `skills/shorts-studio/SKILL.md` decides the look and the workflow.
2. **Modules** (`modules/*.md`): one note per source repo or method, always with the same headings: PURPOSE, WHEN TO USE, RECIPES, KNOBS & NUMBERS, GOTCHAS, SKIPPED, CREDIT. They are the distilled, tested knowledge.
3. **Engines** (`engines/`): code we own and extended: `three3d` (pictures) and `soundlab` (sound).
4. **Vendor** (`vendor/<name>/`): complete upstream code and docs, with heavy media removed, so nothing useful is lost. Our patches are marked `[shorts-studio]` in the file.
5. **Scripts** (`scripts/`): glue that works across engines: setup, doctor, assemble, captions, mocap converter.
6. **Assets** (`assets/`): sounds with a manifest and credits.

## Conventions that override upstream defaults
9:16 1080x1920 · 30 fps · safe zone text x120..888, y288..1248 · captions above y1248 · -14 LUFS, true peak <= -1.5 dBTP · voice first · Kokoro voice via soundlab · fonts from npm (`fonts_npm.sh`) because google/fonts is blocked · always look at stills before full renders · verify by measurement, not by claiming it sounds good.

## Adding a new source repo
1. Clone to scratch, read it fully, test only that its tool starts (no demo videos).
2. Copy code and docs to `vendor/<name>/` (drop media, node_modules, caches).
3. Write `modules/<name>.md` using the headings above; say plainly what runs in the sandbox and what does not.
4. Add a row to the router table in `SKILL.md` and to `catalog/INDEX.md`; add ideas to `catalog/IDEAS.md`.
5. Add a CHANGELOG entry.

## Sandbox facts
No GPU, 2 CPUs, about 6 GB RAM; ffmpeg 6.1 (libass, drawtext, loudnorm), Node 22, Python 3.13, system Chrome. Blocked: Hugging Face, google/fonts, YouTube/TikTok/IG, most CDNs, apt. Environment variables per engine are listed in `scripts/setup.sh` output and in SKILL.md section 0.

## Why `UPSTREAM-SKILL.md`
Skill uploads (claude.ai / API) accept exactly one `SKILL.md` per skill. Each vendored repo's own `SKILL.md` is therefore renamed `UPSTREAM-SKILL.md` (content untouched). When a module says "SKILL.md" about a vendored repo, read that file.
