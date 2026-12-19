#!/usr/bin/env python3
"""make_audio.py - music (2 parts, switching at the whip into the Freefall story) + effects from events.json + voice -> audio/mix/mix.wav
Every effect time comes from build/events.json, the SAME list the scenes were built from, so picture and sound cannot drift apart."""
import json, os, sys, numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LAB = os.path.abspath(os.path.join(ROOT, "../../skills/shorts-studio/engines/soundlab")); sys.path.insert(0, LAB)
from dsp import SR, ns, read_wav, write_wav, st, integrated, true_peak
import musicgen, mixer

tl = json.load(open(f"{ROOT}/audio/voice/timeline.refined.json")); LENGTH = round(tl["duration"], 3)
ev = json.load(open(f"{ROOT}/build/events.json"))
scenes = {l.split()[0]: l for l in open(f"{ROOT}/build/scenes.txt").read().split("\n") if l.strip()} if os.path.exists(f"{ROOT}/build/scenes.txt") else {}
SWITCH = float(json.load(open(f"{ROOT}/build/scene_table.json"))["S13"]["from"])      # whip into the night / Freefall story

# ---- music: part A (playful, a bit anxious) -> part B (upbeat) joined on the whip
def part(style, length, seed, end, intensity):
    r = musicgen.make_music(style, length, None, None, seed, None, end, intensity, None, True); return r["mix"], r["meta"]
A, ma = part("comedy", SWITCH + .30, 4, "cut", .8); B, mb = part("upbeat", LENGTH - SWITCH + .10, 6, "fade", .9)
N = ns(LENGTH); music = np.zeros((2, N)); xf = ns(.12)
a = st(A)[:, :ns(SWITCH) + xf]; music[:, :a.shape[1]] += a * np.concatenate([np.ones(a.shape[1] - xf), np.linspace(1, 0, xf)])[None, :]
b = st(B)[:, :N - ns(SWITCH) + xf]; i0 = ns(SWITCH) - xf; w = b.shape[1]; fade = np.minimum(1, np.arange(w) / xf)
music[:, i0:i0 + w] += b[:, :N - i0] * fade[None, :N - i0] if i0 + w > N else b * fade[None, :]
os.makedirs(f"{ROOT}/audio/music", exist_ok=True); write_wav(f"{ROOT}/audio/music/music.wav", music)

# ---- semantic effect names (used by the scenes) -> sound-library / synth names
MAP = {
 "impact": ("lib:impact:impactsoft-heavy-000", 0), "boom": ("lib:impact:lowfrequency-explosion-000", 0), "thud": ("lib:impact:impactsoft-heavy-001", 0), "stamp": ("lib:impact:524817", 0),
 "sting": ("stinger_dramatic", 0), "tick": ("lib:tick:0", 0), "counter": ("lib:typing:data-reveal", 0), "pop": ("lib:pop:pop-in-sfx", 0), "click": ("lib:click:click-001", 0), "shutter": ("shutter", 0),
 "ding": ("lib:ding:confirmation-001", 0), "whoosh": ("lib:whoosh:0", 0), "swoosh": ("lib:transition:swoosh-v2", 0), "tape": ("lib:transition:swipe-various", 0), "riser": ("lib:riser:685256", 0),
 "sparkle": ("chime_up", 0), "confetti": ("success", 0), "sad": ("womp", 0), "coins": ("lib:ding:glass-001", 0), "coin": ("lib:ding:lil-pip", 0), "clap": ("clap_hands", 0), "rip": ("zip", 0),
 "marker": ("swoosh_up", 0), "alarm": ("error", 0), "switch": ("lib:click:toggle-001", 0), "key": ("lib:click:select-002", 0), "typing": ("lib:typing:79388", 0)}
sfx = []
for e in ev:
    name, seed = MAP[e["sfx"]]
    sfx.append(dict(t=round(e["t"], 4), name=name, level="normal", gain_db=e["gain"] + 8, seed=seed + int(e["t"] * 10) % 3, pan=0))
cue = dict(length=LENGTH, voice=dict(file="audio/voice/voice.wav", gain_db=0), music=dict(file="audio/music/music.wav", under_voice_db=-9.0), sfx=sfx, beds=[dict(name="room_tone", gain_db=-44)], master=dict(lufs=-14.0, ceiling_dbtp=-1.5))
json.dump(cue, open(f"{ROOT}/build/cue.json", "w"), indent=1)
mix, rep = mixer.build(cue, ROOT)
os.makedirs(f"{ROOT}/audio/mix", exist_ok=True); write_wav(f"{ROOT}/audio/mix/mix.wav", mix)
rep["music_a"] = {k: ma[k] for k in ("style", "bpm", "key")}; rep["music_b"] = {k: mb[k] for k in ("style", "bpm", "key")}; rep["switch_at"] = SWITCH
json.dump(rep, open(f"{ROOT}/qa/audio_report.json", "w"), indent=1, default=str); print(json.dumps({k: rep[k] for k in ("lufs", "true_peak_dbtp", "seconds", "music_a", "music_b", "switch_at")}, default=str)); print("\n".join(rep["layers"]))
