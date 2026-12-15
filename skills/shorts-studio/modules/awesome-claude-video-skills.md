# MODULE: awesome-claude-video-skills (curated list of 600+ Claude video skills (what is worth taking, what we already have))

## PURPOSE
A catalogue (README + `data/skills.json`) of video-related Claude skills by type, with stars. We used it to pick extra repos for video, music and creativity.

## WHEN
Look here when Joey asks 'is there a skill for X?' before searching the web. Candidates already taken are listed in `catalog/INDEX.md`; ideas not taken are in `catalog/CANDIDATES.md`.

## SETUP
`skills/shorts-studio/vendor/awesome-claude-video-skills/data/skills.json` (parse with python).

## RECIPES
`python3 -c "import json;d=json.load(open('data/skills.json'));print(len(d))"` then filter by keyword.

## GOTCHAS
List may be stale: re-clone the repo if it matters.

## SKIPPED
Images (assets) removed.

## CREDIT
https://github.com/zhuyansen/awesome-claude-video-skills
