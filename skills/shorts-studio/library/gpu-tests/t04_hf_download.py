# TEST t04_hf_download: can Colab pull from Hugging Face, how fast? (small ungated model)
from gputest_helpers import *
import time; pip("huggingface_hub")
t=time.time()
from huggingface_hub import snapshot_download
p = snapshot_download("hf-internal-testing/tiny-random-gpt2"); note("small ok", p)
t=time.time(); p2 = snapshot_download("openai/whisper-tiny"); note("whisper-tiny", round(time.time()-t,1), "s")
