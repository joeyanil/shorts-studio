#!/usr/bin/env python3
"""captions.py - word-pop captions (ASS subtitles) from voice.words.json, burned in with ffmpeg/libass.

  python3 captions.py voice.words.json --out work/captions.ass [--w 1080 --h 1920] [--per 3] [--style pop|clean|bold-box] [--y 0.58]
  ffmpeg -i silent.mp4 -vf "ass=work/captions.ass" ...            (assemble.py does this for you)

Chunks of 1-3 words (breaks at punctuation), one event per spoken word: the chunk stays on screen, the word being said is
yellow and 'pops' (scales 118% -> 100% in 90 ms). Text is centred on x=504 (the middle of the TikTok/Reels/Shorts safe band x120-888)
at 58% of the height: the text's bottom edge stays above y=1248 (HyperFrames' 9:16 safe-zone rule: below it the platform draws caption, handle, buttons).
"""
import argparse, json, re

STYLES = {
    # name: (font, size_ratio_of_height, primary, active, outline_px_ratio, shadow, bold, box)
    "pop": ("DejaVu Sans", 0.052, "&H00FFFFFF", "&H0000E5FF", 0.0085, 0.004, 1, False),
    "clean": ("DejaVu Sans", 0.042, "&H00FFFFFF", "&H00FFFFFF", 0.006, 0.003, 0, False),
    "bold-box": ("DejaVu Sans", 0.050, "&H00FFFFFF", "&H0000E5FF", 0.0, 0.0, 1, True),
}


def ts(t):
    t = max(0.0, t); h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"


def chunks(words, per):
    out, cur = [], []
    for w in words:
        cur.append(w)
        if len(cur) >= per or re.search(r"[.,!?;:]$", w["w"]):
            out.append(cur); cur = []
    if cur: out.append(cur)
    return out


def esc(s):
    return s.replace("\\", "").replace("{", "(").replace("}", ")")


def build(words, W=1080, H=1920, per=3, style="pop", y=0.58, upper=True):
    font, sz, pri, act, ol, sh, bold, box = STYLES[style]
    size = int(H * sz); outline = max(1, int(H * ol)); shadow = int(H * sh)
    bs = 3 if box else 1
    back = "&H99000000" if box else "&H00000000"
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: Cap,{font},{size},{pri},{pri},&H00000000,{back},{bold},0,0,0,100,100,0,0,{bs},{outline if not box else 14},{shadow},5,120,192,0,1

[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
"""
    lines = []
    pos = f"{{\\pos({int(W * 0.467)},{int(H * y)})}}"
    for ch in chunks(words, per):
        for i, w in enumerate(ch):
            t0 = w["start"]; t1 = ch[i + 1]["start"] if i + 1 < len(ch) else w["end"] + 0.25
            txt = []
            for j, v in enumerate(ch):
                s = esc(v["w"].upper() if upper else v["w"])
                if j == i:
                    txt.append(f"{{\\c{act}\\fscx118\\fscy118\\t(0,90,\\fscx100\\fscy100)}}{s}{{\\c{pri}}}")
                else:
                    txt.append(s)
            lines.append(f"Dialogue: 0,{ts(t0)},{ts(t1)},Cap,,0,0,0,,{pos}{' '.join(txt)}")
    return head + "\n".join(lines) + "\n"


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("words"); ap.add_argument("--out", required=True)
    ap.add_argument("--w", type=int, default=1080); ap.add_argument("--h", type=int, default=1920)
    ap.add_argument("--per", type=int, default=3); ap.add_argument("--style", default="pop", choices=list(STYLES))
    ap.add_argument("--y", type=float, default=0.58); ap.add_argument("--no-upper", action="store_true")
    a = ap.parse_args()
    d = json.load(open(a.words))
    open(a.out, "w", encoding="utf-8").write(build(d["words"], a.w, a.h, a.per, a.style, a.y, not a.no_upper))
    print("wrote", a.out, len(d["words"]), "words")
