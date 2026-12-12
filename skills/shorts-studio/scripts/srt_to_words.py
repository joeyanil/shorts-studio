#!/usr/bin/env python3
"""srt_to_words.py: turn a transcript (SRT file, or plain text + audio length) into the word-time JSON that captions.py uses.
There is no Whisper in the sandbox (Hugging Face blocked), so word times are ESTIMATED: each subtitle line's time span is shared
among its words, weighted by word length (about +-100-150 ms accuracy). Good enough for pop-on captions; check 3 stills.
Usage:
  python3 srt_to_words.py transcript.srt --out work/voice.words.json
  python3 srt_to_words.py transcript.txt --duration 27.5 [--start 0.3] --out work/voice.words.json    # plain text: one line = one phrase, spread over the duration
Output: {"duration":..., "lines":[{text,start,end}], "words":[{w,start,end}]}   (same shape as engines/soundlab/voice.py)
Then: python3 captions.py work/voice.words.json --out work/captions.ass
"""
import argparse, json, re, sys

def parse_ts(s):
    h, m, rest = s.strip().split(":"); sec, ms = re.split(r"[,.]", rest)
    return int(h) * 3600 + int(m) * 60 + int(sec) + int(ms.ljust(3, "0")[:3]) / 1000

def parse_srt(text):
    out = []
    for block in re.split(r"\n\s*\n", text.strip().replace("\r", "")):
        ls = [l for l in block.split("\n") if l.strip()]
        for i, l in enumerate(ls):
            if "-->" in l:
                a, b = [parse_ts(x) for x in l.split("-->")]
                out.append((a, b, " ".join(ls[i + 1:]).strip())); break
    return out

def spread(a, b, text):
    ws = text.split()
    if not ws: return []
    wts = [max(2, len(re.sub(r"\W", "", w))) + 1 for w in ws]; tot = sum(wts); t = a; res = []
    for w, k in zip(ws, wts):
        d = (b - a) * k / tot; res.append(dict(w=w, start=round(t, 3), end=round(t + d, 3))); t += d
    return res

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("src"); ap.add_argument("--out", required=True)
    ap.add_argument("--duration", type=float); ap.add_argument("--start", type=float, default=0.0)
    a = ap.parse_args(); raw = open(a.src, encoding="utf-8").read()
    if "-->" in raw: segs = parse_srt(raw)
    else:
        lines = [l.strip() for l in raw.split("\n") if l.strip()]
        if not a.duration: sys.exit("plain text needs --duration (seconds of speech)")
        w = [max(1, len(l.split())) for l in lines]; tot = sum(w); t = a.start; segs = []
        for l, k in zip(lines, w):
            d = (a.duration - a.start) * k / tot; segs.append((t, t + d, l)); t += d
    words = [x for s in segs for x in spread(*s)]
    meta = dict(duration=round(segs[-1][1], 3), lines=[dict(text=s[2], start=round(s[0], 3), end=round(s[1], 3)) for s in segs], words=words)
    json.dump(meta, open(a.out, "w"), indent=1, ensure_ascii=False)
    print(f"{len(words)} words, {len(segs)} lines, {meta['duration']} s -> {a.out}")

if __name__ == "__main__":
    main()
