# MODULE: claude-skills-base (music-generation and code-to-music skills (music21 + pure-synthesis electronic renderer))

## PURPOSE
Two music skills from a community base of Claude skills: `music-generation` (compose with music21, learn from MIDI, render with real instruments) and `code-to-music` (code -> mp3, with traditional and electronic pipelines). Includes scripts: MIDI utils, drum synthesiser, melodic synthesiser, electronic renderer (no soundfonts), audio validation, presets.

## WHEN
Electronic / lo-fi / house-style backing tracks made fully by synthesis, and a MIDI toolbox (inventory, transform). The pure-synthesis renderer is the part that works here.

## SETUP
`skills/shorts-studio/vendor/claude-skills-base/mnt/skills/examples/music-generation/`. Install: `pip install pydub audioop-lts music21 mido` (done by `scripts/setup.sh`; `audioop-lts` is needed on Python 3.13). TESTED 2026-12-14: `python3 scripts/render_electronic.py in.mid out.mp3 --genre deep_house` produced an mp3. The soundfont path in these scripts uses fluidsynth (absent): use `scripts/midi_render.py` for acoustic instruments.

## RECIPES
`render_electronic.py input.mid output.mp3 --genre deep_house` (see `synthesis_presets.py` for genres), `audio_validate.py` for checks, then our `analyze.py`. Run scripts with `PYTHONDONTWRITEBYTECODE=1` from a scratch folder.

## GOTCHAS
Docx/xlsx/pptx/pdf skills in the same upstream repo were not vendored (we do not need them).

## SKIPPED
Office/PDF skills (not music).

## CREDIT
https://github.com/cam10001110101/claude-skills-base (no licence file in upstream; used as reference, check before redistributing)
