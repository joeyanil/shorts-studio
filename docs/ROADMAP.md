# ROADMAP

## Next round: sound "hearing" and music (Joey will send more repos)
Problem: Claude cannot hear, so music/voice quality is judged only by measurement. Ideas to merge when the new repos arrive:
- Audio analysis that describes sound in numbers Claude can reason about (beats/tempo, key, spectrum balance, vocal-vs-music masking, loudness curve over time, silence, clipping).
- Better music generation or arranging (sample-based, MIDI, drum/bass/chord generators) and better vocal/sung-voice options that run on CPU.
- Transcription without Hugging Face (a model hosted on GitHub Releases or PyPI wheels that include weights) to get real word times from any audio.
- Beat-synced editing helpers (cuts and hits on the beat).
Procedure for each: `docs/MODULE-TEMPLATE.md`. Test with `probe.sh`-style tiny checks only.

## Done 2026-12-14
- Notes -> real instrument audio works without fluidsynth: `scripts/midi_render.py` (TinySoundFont + system soundfont), electronic synth renderer from `claude-skills-base`. Instrumental music is now possible without Suno.
- Singing is still unsolved here (see Joey's research note in CHANGELOG): English singing models need a GPU or blocked hosts. Options: Joey makes vocals in Suno / on his PC and brings the audio; try `mortiflix-singer` (CPU, English) next round; skip Mandarin-only `ai-voice-sing`.
- Instrumental fixes still to do: remove clicks (short fades), trim trailing silence, brighten the high end (EQ/exciter) in `engines/soundlab`.

## Known gaps (also in CHANGELOG)
- No full video has been rendered yet by the skill (Joey asked to build first). First real video = real test: expect small fixes, record them in CHANGELOG.
- Last 5 character presets not visually checked. FreeMoCap converter only synthetic-tested.
- Remotion-based engines slow in this sandbox (stills fine, full renders long).
- Earshot not installed; Scenario cloud skills skipped (paid service).

## Done 2026-12-16
- MY-SKILLS.md + gallery (pictures of every skill), mandatory idea protocol with pictures, check_repo.py, polish_audio.py, HandDraw build verified.

## Still open
- A GPU route exists: another session rendered the Tibeb intro through a Colab GPU bridge (Joey's old repo joeyanil/Colab-GPU, now merged into shorts-studio, see `projects/2026-12-16-tibeb-kss-intro/PROJECT.md`). Next sound round: try singing voice (mortiflix-singer) and MotionClone there, then mark them T in `MY-SKILLS.md`.
- Singing voice (try mortiflix-singer on Joey's PC or a GPU session), real-ear check of polish_audio on a real track, full test render of each look (waiting for Joey's go).

## Ideas
- A `library/music/` starter pack of 5-10 original tracks made with soundlab.
- A second 3D set (street, classroom) and more props mapped in `library/props/`.
- A thumbnail maker step.

- First real Colab session: queue t01-t04, t10-t12, t20 via gpu_queue, run gpu_session.py, fix what fails, record PASS lines in docs/GPU.md section 7 and update docs/GPU-CANDIDATES.md.
