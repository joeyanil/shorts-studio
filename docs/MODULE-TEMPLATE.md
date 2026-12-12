# ADD A NEW SOURCE REPO (checklist + template)

1. **Read it fully first:** README, SKILL.md (if any), scripts, licence. Note what runs in this sandbox (probe it: `docs/TEST-FIRST.md`) and what does not.
2. **Vendor it:** copy into `skills/shorts-studio/vendor/<name>/` with `git clone --depth 1` then remove `.git`, big media (images/video/audio over ~1 MB that are not needed), `node_modules`. Keep code, docs, templates, small examples, LICENSE. Rename any `SKILL.md` to `UPSTREAM-SKILL.md` (the skill packager allows one SKILL.md). Keep upstream file names otherwise. Do not shorten useful content.
3. **Security:** if it has a lockfile run `npm audit --package-lock-only` (or `cargo audit`), upgrade what you can, mention leftovers.
4. **Write `modules/<name>.md`** with these headings:
```
# MODULE: <name> (one-line what it is)
## PURPOSE      what it makes / does, in plain words
## WHEN         when to choose it over the others (and when not)
## SETUP        exact install/env commands that were tested
## RECIPES      2-5 copy-paste routes, shortest first
## KNOBS        the options that matter
## GOTCHAS      sandbox limits, known errors and fixes
## SKIPPED      parts not usable here and why
## CREDIT       repo URL + licence
```
5. **Wire it in:** row in `skills/shorts-studio/SKILL.md` router table (keep file under 500 lines); rows in `catalog/INDEX.md`, `catalog/WHAT-EACH-REPO-DOES.md` (plain English), `catalog/PATHS.md` (size + profile); a profile line in `scripts/get_repo.sh`; ideas in `catalog/IDEAS.md`.
6. **Tiny check** that it starts (one still or one command, never a full video), record the result in the module and INDEX status (READY / READY (lite) / REFERENCE / PC-ONLY).
7. **CHANGELOG** entry, then `scripts/save_project.sh "add <name> module"`.
