# TEST t10_whisper_words: faster-whisper large-v3 word timestamps on a sandbox-made voice asset (--asset voice.wav, known text).
# Compare printed words with the known script. Needs ~4 GB VRAM (float16). Written from memory; may need a small fix on first run.
from gputest_helpers import *
import json, time; pip("faster-whisper")
from faster_whisper import WhisperModel
t=time.time(); m = WhisperModel("large-v3", device="cuda", compute_type="float16"); note("load", round(time.time()-t,1), "s")
seg, info = m.transcribe(asset("voice.wav"), word_timestamps=True, language="en")
words = [{"w": w.word.strip(), "s": round(w.start,2), "e": round(w.end,2)} for s in seg for w in s.words]
json.dump(words, open(OUT+"/words.json","w")); note(len(words), "words", info.language, "peak vram +%.1f GB" % vram_gb()); print(" ".join(x["w"] for x in words))
