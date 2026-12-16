# Video notes: short anime clips on a free T4 (research, 2026-12-16)

Goal: vertical videos under one minute (TikTok), anime style, ideally 720p.

## What the sources say fits a free Colab T4 (about 15 GB VRAM)
- **480p is the practical ceiling.** Documented T4 setups: Wan 2.1 T2V 1.3B (832x480, 81 frames, fits natively), FastWan/Turbo distilled versions (4-8 steps, fastest to iterate), LTX-Video (768x512, 65-97 frames, low memory), CogVideoX-2B/5B with INT8 and CPU offload (720x480, 49 frames).
- **Clip length is about 5 seconds** (81 frames at 16 fps).
- **Does not fit:** original HunyuanVideo (45 GB minimum at 544x960). Other Wan 2.2 and LTX-2.x models are listed above 16 GB.
- **No source gave real render times** for these on a T4. Any number would be a guess; measure with a job (see below).
- A free-T4 user reported a blank output file from CogVideoX-2B (2024), so check outputs, not just exit codes.

## Plan
1. Generate many 3-5 s clips (480p), not one long video. Stitch with ffmpeg (verified installed on Colab).
2. Upscale to 720p afterwards (ffmpeg or an upscaler model) rather than generating at 720p.
3. For anime consistency, consider making keyframes as images (fast on a T4) and animating only the key moments; this is an idea, not tested, and the sources did not cover anime-specific models.
4. Deliver big files via Google Drive or the Colab file panel; videos over 25 MB never travel through git.
5. First step before committing to a model: submit a **benchmark job** that generates one short 480p clip and logs the time and peak VRAM. Record the number in `docs/VERIFIED.md`.

## Rough planning math (not measured)
A one-minute video is roughly 12-20 clips. If one clip takes several minutes on a T4, a full minute could take hours and may span several Colab sessions (12 hours max on free; GPU quota is not published and fluctuates).

## Sources
- https://dev.to/amrendra_singh_c700783152/ai-video-models-on-a-free-t4-gpu-what-fits-and-what-does-not-1ooe
- https://ahmedfayaz.com/blog/colab-kaggle-video-generation-setup
- https://ltx.io/blog/open-video-model-vram-requirements
