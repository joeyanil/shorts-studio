# TEST t20_wan_t2v_1_3b: Wan2.1 T2V 1.3B, 832x480, 33 frames (short on purpose). ~8 GB VRAM, ~3-8 min. Written from memory (diffusers API).
from gputest_helpers import *
pip("diffusers", "transformers", "accelerate", "imageio", "imageio-ffmpeg", "ftfy")
import torch
from diffusers import WanPipeline
from diffusers.utils import export_to_video
pipe = WanPipeline.from_pretrained("Wan-AI/Wan2.1-T2V-1.3B-Diffusers", torch_dtype=torch.bfloat16); pipe.enable_model_cpu_offload()
fr = pipe(prompt="a small white round-headed cartoon character walks across a desk, soft studio light, slow camera push-in", height=480, width=832, num_frames=33, num_inference_steps=25).frames[0]
export_to_video(fr, OUT+"/wan.mp4", fps=16); note("vram peak +%.1f GB" % vram_gb())
