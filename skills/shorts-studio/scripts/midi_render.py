#!/usr/bin/env python3
"""midi_render.py song.mid out.wav [--sf2 path] [--rate 44100] [--tail 1.5] [--gain 0.8]
Turns a MIDI file (notes) into real instrument sound, no fluidsynth needed.
Uses TinySoundFont (pip: `pip install --no-deps tinysoundfont`) + a General MIDI soundfont.
Soundfont search: --sf2, $SF2, /usr/share/sounds/sf2/{TimGM6mb,default-GM}.sf2.
Compose the .mid with `mido` or `pretty_midi` (see vendor/music-gen-skill/scripts/melody_example.py). Drums = channel 10 (index 9).
After rendering, measure: python3 engines/soundlab/analyze.py out.wav"""
import sys, os, argparse
import numpy as np, soundfile as sf, mido, tinysoundfont
ap = argparse.ArgumentParser()
ap.add_argument("midi"); ap.add_argument("out")
ap.add_argument("--sf2"); ap.add_argument("--rate", type=int, default=44100)
ap.add_argument("--tail", type=float, default=1.5); ap.add_argument("--gain", type=float, default=0.8)
a = ap.parse_args()
cands = [a.sf2, os.environ.get("SF2"), "/usr/share/sounds/sf2/TimGM6mb.sf2", "/usr/share/sounds/sf2/default-GM.sf2", "/usr/share/sounds/sf2/FluidR3_GM.sf2"]
sf2 = next((c for c in cands if c and os.path.exists(c)), None)
if not sf2: sys.exit("no soundfont found: pass --sf2 or set SF2 (GM .sf2 file)")
syn = tinysoundfont.Synth(samplerate=a.rate, gain=0)
sid = syn.sfload(sf2)
for ch in range(16):
    syn.program_select(ch, sid, 0, 0) if ch != 9 else syn.program_select(9, sid, 128, 0)
chunks, t_done, now = [], 0.0, 0.0
mid = mido.MidiFile(a.midi)
def render_to(t):
    global t_done
    n = int(round((t - t_done) * a.rate))
    if n > 0:
        chunks.append(np.frombuffer(bytes(syn.generate(n)), dtype=np.float32).reshape(-1, 2).copy()); t_done += n / a.rate
for m in mid:                      # iterating a MidiFile yields messages with delta time in seconds
    now += m.time; render_to(now)
    if m.type == "note_on" and m.velocity > 0: syn.noteon(m.channel, m.note, m.velocity)
    elif m.type in ("note_off", "note_on"): syn.noteoff(m.channel, m.note)
    elif m.type == "program_change": syn.program_select(m.channel, sid, 128 if m.channel == 9 else 0, m.program)
    elif m.type == "control_change": syn.control_change(m.channel, m.control, m.value)
    elif m.type == "pitchwheel": syn.pitch_bend(m.channel, m.pitch + 8192)
render_to(now + a.tail)
y = np.concatenate(chunks) if chunks else np.zeros((1, 2), np.float32)
pk = float(np.abs(y).max()) or 1.0
y = y / pk * a.gain
sf.write(a.out, y, a.rate)
print(f"wrote {a.out}  {len(y)/a.rate:.1f}s  soundfont={os.path.basename(sf2)}  (normalised, peak {a.gain})")
