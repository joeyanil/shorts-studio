# GPU candidates: things that should fit a free Colab T4 but are NOT tested yet
T4 limits: 15 GB VRAM, ~13 GB RAM, ~120 GB disk, 2 CPUs, 30 min per job, files over 25 MB stay on Colab (split into 22 MB parts). Joey confirmed (2026-12-17) the GPU can reach the internet and download anything, so the limit is SIZE and TIME, not access.
Sizes are rough (from model cards and memory); the queued test measures the real number. "Ready test" = a file already exists in `library/gpu-tests/`. Nothing below is PROVEN until a PASS is recorded in a project's `notes/gpu_tests/status.json` (then add a dated line to docs/GPU.md section 7).

## Already verified on the real Colab (by other sessions' jobs, see docs/GPU.md section 7)
GPU torch, Blender renders (Tibi), apt-get, NVENC 4K (Tibeb job 007), pip install in a job, Playwright+Chromium in a job, internet fetch (NASA images), Hugging Face downloads (Depth-Anything-V2-Small, Swin2SR x4), 450 frames of 1080x1920 effects in ~39 s.

## Audio
| Candidate | For | Download / VRAM | Ready test |
|---|---|---|---|
| faster-whisper large-v3 | word-timed captions, check what was said | ~3 GB / ~4 GB | t10_whisper_words |
| Demucs htdemucs | split vocals/drums/bass, remix, karaoke | ~0.3 GB / ~3 GB | t11_demucs |
| MusicGen small / medium | instrumental music from text | 1.5 / 6 GB / 3-8 GB | t12_musicgen_small (medium: change the name) |
| ACE-Step 1.5 | full songs WITH vocals, many languages | ~8 GB / fits low VRAM | not yet |
| DiffRhythm / YuE | song with vocals (heavier, check fit) | large / borderline | not yet |
| Stable Audio Open | sound effects, loops (gated: needs HF licence) | ~5 GB / ~6 GB | not yet |
| F5-TTS / XTTS-v2 / Kokoro GPU | voices (clone ONLY with consent) | 1-2 GB / ~4 GB | not yet |
| Seed-VC / RVC | turn a recorded voice into singing in another voice | 1-3 GB / ~6 GB | not yet |
| CLAP, Qwen2-Audio 4-bit | let Claude "listen": tags/descriptions of a track | 1 / ~6 GB / ~8 GB | not yet |
| Resemble Enhance / AudioSR | clean or sharpen a voice or track | ~2 GB / ~4 GB | not yet |

## Video and images
| Candidate | For | Download / VRAM | Ready test |
|---|---|---|---|
| Wan2.1 T2V 1.3B | 480p AI clip (~2-5 s) | ~15 GB / ~8 GB | t20_wan_t2v_1_3b |
| LTX-Video 2B | fast 768x512 clips, image-to-video | ~10 GB / ~10 GB | not yet |
| CogVideoX-2B / 5B (INT8, offload) | clips, one blank output reported: check the file | 10-20 GB / 10-15 GB | not yet |
| AnimateDiff, Stable Video Diffusion | animate one image | 5-10 GB / 8-14 GB | not yet |
| SDXL-Turbo, Animagine XL | looks and keyframes (anime/stickman style) | 7 GB / 8 GB | not yet |
| FLUX.1-schnell 4-bit | best keyframes, slow | ~12 GB / ~12 GB | not yet |
| ControlNet, IP-Adapter | keep pose or character consistent | 1-3 GB extra | not yet |
| rembg / BiRefNet, SAM2 | cut out characters and objects | 0.2-2 GB / 2-4 GB | not yet |
| RIFE, Real-ESRGAN video | 30 to 60 fps, upscaling | <1 GB / 2-4 GB | not yet |
| Wav2Lip / MuseTalk / LatentSync | lip sync a face to a voice | 1-5 GB / 6-10 GB | not yet |
| Depth-Anything-V2 base/large | stronger photo parallax | 0.4-1.3 GB / 3-5 GB | small is verified |

## Motion and rendering
| Candidate | For | Notes | Ready test |
|---|---|---|---|
| MediaPipe / RTMPose / WHAM pose from one phone video | drive our 3D characters without a webcam rig | small, fits | not yet |
| MotionClone | copy camera/object motion from a reference video | 12 GB+ VRAM: borderline | not yet |
| Blender (binary) | real 3D renders | VERIFIED on the T4 by jobs 022-030 (Tibi); Cycles-on-GPU speed not measured | see past-jobs |
| Headless Chrome with GPU WebGL | faster three3d renders | decides GPU=1 | t02_chrome_webgl |

## Does NOT fit the T4 (skip): HunyuanVideo original (~45 GB), Wan 2.2, LTX-2.x, 14B-class video models, anything needing 24 GB+ VRAM.

How to use: while working a project, `gpu_queue.py add` only the rows that project needs; unknown rows need a new test file written first (copy a `library/gpu-tests/t*.py`).

## Model ears (untested, optional)
Audio-language and tagging models can describe music in words: Qwen2-Audio, MERT (music embeddings), CLAP (text-audio match). Need Hugging Face and a GPU, so Colab only. Not needed while `listen.py` covers notes, rhythm, balance and pitch.
