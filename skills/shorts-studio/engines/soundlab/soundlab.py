#!/usr/bin/env python3
"""soundlab.py - one command line for all sound work.

  python3 soundlab.py list                                           what styles / effects / voices exist
  python3 soundlab.py music --style phonk --length 15 --drop-at 4 --out work/music.wav     (+ prints bpm, beat times)
  python3 soundlab.py sfx boing --out work/boing.wav                 audition one effect   (lib:impact:2 = recorded)
  python3 soundlab.py mix work/cues.json --out work/audio.wav [--video work/silent.mp4 --mux work/final.mp4]
  python3 analyze.py work/audio.wav --png work/audio.png             ALWAYS run: tempo, key, loudness, balance, picture
  python3 voice.py --text "..." --voice am_michael --out work/voice.wav   (needs the Kokoro venv: see scripts/setup.sh)
"""
import argparse, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from dsp import write_wav


def main():
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest="cmd", required=True)
    sp.add_parser("list")
    m = sp.add_parser("music"); m.add_argument("--style", required=True); m.add_argument("--length", type=float, default=15.0); m.add_argument("--bpm", type=float)
    m.add_argument("--key"); m.add_argument("--seed", type=int, default=1); m.add_argument("--drop-at", type=float); m.add_argument("--end", default="cut", choices=["cut", "hit", "fade", "loop"])
    m.add_argument("--intensity", type=float, default=0.85); m.add_argument("--voice-room", action="store_true"); m.add_argument("--out", required=True)
    s = sp.add_parser("sfx"); s.add_argument("name"); s.add_argument("--seed", type=int, default=1); s.add_argument("--out", required=True)
    x = sp.add_parser("mix"); x.add_argument("cue"); x.add_argument("--out", required=True); x.add_argument("--video"); x.add_argument("--mux")
    a = ap.parse_args()
    if a.cmd == "list":
        import musicgen, sfxlib
        print("MUSIC STYLES:"); [print(f"  {k:10s} {v[0]}-{v[1]} bpm, key {v[2]}: {v[3]}") for k, v in musicgen.STYLES.items()]
        d = sfxlib.list_sfx(); print("SYNTH SFX:", ", ".join(d["synth"])); print("RECORDED (lib:<cat>[:n]):", d["recorded_categories"])
    elif a.cmd == "music":
        import musicgen
        r = musicgen.make_music(a.style, a.length, a.bpm, a.key, a.seed, a.drop_at, a.end, a.intensity, None, a.voice_room)
        write_wav(a.out, r["mix"]); json.dump(r["meta"], open(os.path.splitext(a.out)[0] + ".json", "w"))
        print({k: v for k, v in r["meta"].items() if k not in ("beats", "bar_times", "energy")}, "->", a.out)
    elif a.cmd == "sfx":
        import sfxlib
        write_wav(a.out, sfxlib.sfx(a.name, a.seed)); print("wrote", a.out)
    elif a.cmd == "mix":
        import mixer
        cue = json.load(open(a.cue)); mix, rep = mixer.build(cue, os.path.dirname(os.path.abspath(a.cue)))
        write_wav(a.out, mix); json.dump(rep, open(os.path.splitext(a.out)[0] + ".report.json", "w"), indent=1)
        print({k: v for k, v in rep.items() if k != "beats"})
        if a.video and a.mux:
            mixer.mux(a.video, a.out, a.mux); print("muxed ->", a.mux)


if __name__ == "__main__":
    main()
