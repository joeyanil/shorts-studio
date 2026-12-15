# MODULE: music-gen-skill (compose music as MIDI, render with a soundfont (the notes-to-instruments method))

## PURPOSE
Compose notes with `mido`/MIDI (melody, chords, bass, drums on channel 10) and render real instrument sound with a SoundFont; falls back to direct synthesis. Includes `melody_example.py` and `render.sh`.

## WHEN
Original instrumental music for a video when Suno is unavailable: a loop, a bed, a jingle, a simple song backing track.

## SETUP
The upstream render path needs `fluidsynth`, which is NOT installed here. Use our replacement `python3 scripts/midi_render.py song.mid out.wav` (TinySoundFont + the system GM soundfont `/usr/share/sounds/sf2/TimGM6mb.sf2`). TESTED 2026-12-14: tiny chord+kick MIDI -> 3.6 s wav, analyzed by `engines/soundlab/analyze.py`. Setup: `bash scripts/setup.sh` installs mido, pretty_midi, tinysoundfont (`--no-deps`).

## RECIPES
1. Pick key, tempo, progression (see `modules/music-skills-vocaler.md` for chord/melody/structure helpers).
2. Write MIDI with mido following `scripts/melody_example.py` (GM programs: 0 piano, 24 nylon guitar, 32 bass, 48 strings; drums channel 9).
3. `python3 scripts/midi_render.py song.mid music.wav` -> `analyze.py` -> fix clicks/silence at the ends -> mix under voice with the cue sheet (`library/cue-sheets`).

## GOTCHAS
TimGM6mb is small (6 MB): sounds dated but clear. A better GM soundfont (FluidR3_GM, GeneralUser GS) can be passed with `--sf2` if it can be downloaded from an allowed host (check `probe.sh net`). No singing voice: real sung vocals are not possible here (see ROADMAP).

## SKIPPED
fluidsynth/timidity rendering route.

## CREDIT
https://github.com/sirruf/music-gen-skill (MIT)
