# TEST t12_musicgen_small: 10 s instrumental from text with facebook/musicgen-small (transformers). ~2-3 GB VRAM. Written from memory.
from gputest_helpers import *
pip("transformers", "accelerate", "scipy")
import torch, scipy.io.wavfile as w
from transformers import AutoProcessor, MusicgenForConditionalGeneration
pr = AutoProcessor.from_pretrained("facebook/musicgen-small"); m = MusicgenForConditionalGeneration.from_pretrained("facebook/musicgen-small").to("cuda")
inp = pr(text=["lo-fi chill beat, soft piano, vinyl crackle, 90 bpm"], padding=True, return_tensors="pt").to("cuda")
a = m.generate(**inp, do_sample=True, guidance_scale=3, max_new_tokens=512)
w.write(OUT+"/musicgen.wav", m.config.audio_encoder.sampling_rate, a[0,0].cpu().numpy()); note("vram +%.1f GB" % vram_gb())
