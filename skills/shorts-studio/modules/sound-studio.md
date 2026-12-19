# MODULE: sound-studio (voice, music, effects, mixing: Claude cannot hear, so we measure)

Engine: `engines/soundlab/` (pure numpy/scipy, no downloads except the optional Kokoro voice model and optional real-instrument packs). Recorded CC0 effects: `assets/sfx/` (see `assets/sfx/TOP-PICKS.md` and `LICENSES.md`). Master + captions: `scripts/assemble.py`, `scripts/captions.py`.

## RULES THAT MAKE SHORTS SOUND RIGHT
1. Sound is half the video. Plan it with the story: voice first, then music bed, then effects on every visible action, then room tone.
2. Voice leads. Music sits ~10 dB under voice (the mixer ducks about 5 dB more while speech plays and cuts a pocket at 2.5 kHz). Silence for 0.3-0.5 s before a punch line is a tool: remove the music there.
3. Every cut, whip, reveal, hit and text pop gets a sound, placed 0-3 frames BEFORE the picture event for whooshes/risers and ON it for impacts. Exception: the clean "design" looks (Liquid Glass, Editorial) take only tiny ticks/chimes, no whooshes (see `modules/motion-graphics-pdf.md`).
4. Relative levels vs the voice (p95 loudness): ui tick/blip about -14 dB, whoosh -12, impact -8, meme/voice-gag sound -3. Soundlab `level`: soft -30, normal -24, hit -17 dB RMS per effect, then fine-tune with `gain_db`.
5. Deliver at -14 LUFS integrated, true peak <= -1.5 dBTP (AAC re-encode adds ~0.1-0.4 dB). No clipping, no DC offset, stereo-compatible (check mono fold-down).
6. Always MEASURE: run `analyze.py` on every music bed and every final mix; LOOK at the PNG it writes. Numbers settle technical problems; taste (does it feel good) is Joey's ear: say so in the hand-off.

## COMMANDS (from engines/soundlab, all under 1 minute for a 15-60 s short)
```
python3 soundlab.py list                                         # music styles, synth SFX, recorded categories
python3 soundlab.py music --style phonk --length 15 --drop-at 4 --out work/music.wav   # prints bpm + beat times
python3 soundlab.py sfx boing --out work/boing.wav               # audition one effect ("lib:impact:2" = recorded file)
python3 voice.py --text "Line one. Line two." --voice am_michael --speed 1.05 --out work/voice.wav   # Kokoro + word times json
python3 soundlab.py mix work/cues.json --out work/audio.wav [--video silent.mp4 --mux final.mp4]
python3 analyze.py work/audio.wav --png work/audio.png           # ears: tempo, key, LUFS, true peak, 6-band balance, gaps, verdict
```
Cue sheet (`mixer.py`): `{length, voice:{file,start,gain_db}, music:{style|file, drop_at, seed, end:cut|hit|fade|loop, key, bpm, under_voice_db, gain_db}, sfx:[{t,name,level,pan,gain_db,seed}], beds:[{name,gain_db,start,end}], master:{lufs:-14, ceiling_dbtp:-1.5}}`. Voice file must be 48 kHz mono/stereo wav (voice.py already writes that).

## MUSIC STYLES (musicgen, tempo fitted so the track is a whole number of bars and ENDS ON A BAR LINE at your exact length)
lofi (74-86, calm/storytime) · phonk (132-146, edits, gym, hype) · cinematic (70-96, dramatic facts) · comedy (108-124, bouncy 3D skits) · upbeat (110-124, tips/product) · chiptune (128-150, retro/games) · house (122-127, energy/launches) · mystery (64-84, suspense).
`drop_at` lands a riser + impact on a downbeat at that second: put it on the reveal or punch line. `end`: cut (hard stop on the last beat), hit, fade, loop. Beat times come back in the meta so cuts can land on the beat.

## SOUND EFFECTS
- Synth (exact length/pitch, cartoon): boing bonk slide_up slide_down pop zip ding chime_up chime_down womp record_scratch typing shutter error success glitch slap punch heartbeat tick swoosh_up swoosh_down boom stinger_comedy stinger_dramatic footstep_wood footstep_soft clap_hands gulp cartoon_run.
- Beds: room_tone wind birds crickets water crowd (loop under the whole scene at about -30 dB RMS).
- Recorded CC0 (`lib:<category>[:n]`): ambience click ding glitch impact kit pop riser tick transition typing ui-blip whoosh; plus `assets/sfx/ghost-cc0/` (air horn, vinyl scratch, dark sting, tada, whip crack, oh-no/huh/wow/oof voices, gong, glass break...). Layer a recorded impact + a synth boom on the big moment.
- The `file:` source in a cue accepts any wav (also for music: `music:{file:...}` with an uploaded or sampler-rendered stem).

## REAL INSTRUMENTS (biggest quality upgrade)
`vendor/lemo-opuscar/core/audio/sampler.py`: 97 real instruments (piano, strings, brass, woodwinds, choir, world, drums) with velocity layers and round-robins. Fetch packs: `sh vendor/lemo-opuscar/tools/fetch.sh instruments freepats` (416 MB in ~17 s from GitHub Releases) in a SCRATCH copy; `pip install --break-system-packages soundfile soxr`; `S.note('piano','D4',2.0,vel=.6)`. Use it for emotional scores (cinematic, sad, wholesome); render stems to wav and mix with soundlab as a `music.file`. Licences: all CC0 except piano (CC BY 3.0) and drum_kit (CC BY 4.0), which need a credit line.

## VOICE
Kokoro offline TTS (54 voices, CPU): good defaults am_michael (deadpan guy), af_heart (warm), am_adam (deep), bm_george (British documentary), af_bella (energetic), am_puck (playful). One script line per beat, blank line = longer pause. Word times are ESTIMATED (~60-80 ms): fine for pop-on captions; for a real recording ask Joey for a transcript or SRT (no Whisper here), then run `scripts/srt_to_words.py` (spreads each caption line over its time span, weighted by word length). Voice depth: voice.py applies a chain (high-pass, EQ, loudness -16 LUFS before mixing); for a deeper/younger character use `character(x, semitones, speed)`; keep it subtle. Setup once per session: `bash scripts/setup.sh`.
No Whisper here (Hugging Face blocked): for a real recording, ask Joey for the transcript or SRT.

## HOW TO MAKE A SOUNDTRACK FOR A SKIT (recipe)
1. Read the voice duration from `<voice>.words.json`; set `length` = video length.
2. Pick music style from the mood; set `drop_at` on the turn; `under_voice_db` -10.
3. Add `beds: room_tone -32` (and a scene bed: crowd/wind if it helps).
4. For each visual event add an sfx entry (whoosh before, impact on, tick for UI, boing for rubbery props, record_scratch for the "wait what" stop, `lib:ghost-cc0/...` meme sounds at most one or two).
5. Mix → `analyze.py` → fix what the report says (WARN on balance: too much bass/mud → lower music gain, high-pass; low loudness gap: fine, mixer conforms) → assemble.

## KNOWN LIMITS
- analyze.py's tempo detector can lock on half/double time or a swung groove: trust the generator's own meta for synth music; trust the detector only for uploaded audio, and check against `--expect-bpm`.
- Synth music is clean and generic: great for comedy/lofi/phonk/chiptune/house beds, weaker for realistic orchestral drama: use the sampler stems there.
- Voice cloning, singing and ElevenLabs-quality emotion are not available.
- earshot (VAD) install was denied earlier; not used.

## CREDIT
soundlab from claude-animated-shorts (mromidev, MIT) extended by us; SFX credits in `assets/sfx/TOP-PICKS.md`/`LICENSES.md`; lemo-opuscar sampler (MIT code; sample licences above); Kokoro (Apache-2.0).


## ADDED 2026-12-14: notes -> real instruments, no fluidsynth
`python3 scripts/midi_render.py song.mid out.wav` renders MIDI with TinySoundFont and the system GM soundfont (tested). Compose with mido (`modules/music-gen-skill.md`) or use the pure-synthesis electronic renderer (`modules/claude-skills-base.md`). Music theory helpers: `modules/music-skills-vocaler.md`. Singing voice: not solved here (see `docs/ROADMAP.md`).

## HOW CLAUDE LISTENS (2026-12-19, `engines/soundlab/listen.py`): hearing by reading
Claude cannot hear, but it can read pictures and numbers. `python3 engines/soundlab/listen.py file.wav|mp4 [--voice] [--expect "C5 E5 G5"] [--expect-bpm 120]` writes `<file>_listen/`:
- `sheet.png` (LOOK at it with Read): loudness, mel spectrogram, chromagram with chord names, melody line on a piano roll, rhythm with beats and section lines, all on one time axis.
- `score.txt`: every 0.5 s: loudness, brightness, note, chord, onsets, "stands out" (silence, busy, hissy, bassy).
- `summary.txt`: tempo, key, chords, sections, melody range, silence, clipping, tonal vs noisy, and a pitch check (cents) against the notes a singer or instrument should have hit.
Tested here on a synthetic track with known chords (C Am F G found, key C major, tempo 117 for 120) and a melody played 35 cents flat (reported exactly +35 cents). Run it after every mix and after every generated voice or song; use `analyze.py` for loudness/true-peak targets and `listen.py` for "what is actually in there".
Rules: (1) for a singer's pitch give it the voice ALONE (`--voice`), a full mix has several lines and the tracker follows only the top one; (2) chords from a dense mix are guesses; (3) it tells whether the notes, rhythm, balance and structure are right, NOT whether it is beautiful: say so and let Joey listen; (4) a flat spectrogram top (nothing above ~4 kHz) means dull/muffled, a smeared vertical stripe pattern means noise or distortion, bright rows that wander = out of tune.
Not usable here and why: VoiceStudio (debpalash, AGPL) is an Electron/torch app that downloads its models from Hugging Face (blocked in the sandbox) and generates voices rather than analysing sound, so it was skipped. Model "ears" (audio-language models such as Qwen2-Audio, tagging models such as MERT or CLAP) need a GPU and Hugging Face: possible on Colab, listed as an option in docs/GPU-CANDIDATES.md, but Joey asked for Claude to listen by itself.
