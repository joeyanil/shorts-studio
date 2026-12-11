# MODULE: motionclone (copy the motion of a reference video into a new AI-generated video)

## PURPOSE
MotionClone (training-free, NeurIPS-style research code) takes the motion (camera move or object move) from a reference video and applies it to a NEW video made by a diffusion model (Stable Diffusion 1.5 + AnimateDiff motion modules + RealisticVision; image-to-video and sketch-to-video via SparseCtrl). Reference kept: `vendor/motionclone-reference/` (README, configs).

## STATUS HERE: NOT RUNNABLE IN THE CHAT SANDBOX
Needs a CUDA GPU (about 12+ GB), conda, and model weights from Hugging Face and Civitai, which are blocked here (also no GPU). Nothing to render in chat. Skipped and documented, as agreed. It only runs on Joey's own GPU PC or a rented GPU.

## WHEN TO USE
- Joey wants AI-generated footage (a realistic clip) that follows a reference move: "make a new scene with the same dolly push-in / same dance".
- Otherwise use our sandbox equivalents below.

## RUN IT ON A GPU MACHINE (copy-paste, from the README)
```
git clone https://github.com/Bujiazi/MotionClone && cd MotionClone
conda env create -f environment.yaml && conda activate motionclone     # python 3.11.3
git lfs install && git clone https://huggingface.co/runwayml/stable-diffusion-v1-5 models/StableDiffusion/
# RealisticVision V5.1 .safetensors -> models/DreamBooth_LoRA ; AnimateDiff v3_sd15 adapter + mm modules -> models/ ; SparseCtrl rgb+scribble -> models/SparseCtrl
python t2v_video_sample.py --inference_config configs/t2v_camera.yaml --examples configs/t2v_camera.jsonl   # camera motion
python t2v_video_sample.py --inference_config configs/t2v_object.yaml --examples configs/t2v_object.jsonl   # object motion
python i2v_video_sample.py --inference_config configs/i2v_rgb.yaml --examples configs/i2v_rgb.jsonl         # image-to-video
```
Edit the `.jsonl` (prompt, reference video path, seed). Output is a short low-res clip (~16 frames at 512): upscale/interpolate with ffmpeg afterwards (`minterpolate`, `scale`), then caption and sound it with this skill. Upload the clip into chat and we treat it like any footage.

## OUR SANDBOX EQUIVALENTS ("clone the motion" without a GPU)
- Measure the reference: `vendor/reverse-video` (measure.py: shot lengths, camera moves, zoom/pan speeds) and `vendor/ff-tracking` (point tracking) give numbers.
- Re-create the camera move in the 3D engine: `look()` keyframes through `modules/theatre.md` curves; copy easing and duration from the measurements.
- Re-create body motion: record with FreeMoCap (`modules/freemocap.md`) and replay on the characters.
- Style the look from a reference: `modules/style-short.md`.

## GOTCHAS
- Research licence/terms: check the repo's LICENSE and the model licences (SD 1.5, AnimateDiff, RealisticVision) before posting commercially.
- Quality is research-grade: 16 frames, flicker; fine as a b-roll accent, not as the main show.

## SKIPPED
Everything executable (GPU + blocked weights). Only README and configs kept for reference.

## CREDIT
LPengYang/MotionClone (Ling, Bu et al.); built on AnimateDiff and FreeControl.
