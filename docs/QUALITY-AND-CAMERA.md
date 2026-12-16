# QUALITY-AND-CAMERA.md: how to make GPU renders look like cinema, not like a slideshow

Because the heavy drawing happens on Colab, we can spend the pixels. These are the rules Claude applies when writing a film or page. Numbers are starting points; the checked ones are marked.

## A. Motion quality
- **Never linear.** Every move uses an ease (ease-in-out cubic for camera and cards, ease-out for pops, a small overshoot for "bouncy" things). A linear move looks like a PowerPoint.
- **Motion blur is real here.** `quality: standard` draws 4 sub-frames per frame across a 180-degree shutter (`shutter 0.5`) and averages them (verified: a spinning square got smeared edges). For whip pans, snap zooms and fast text slams use `"shutter": 1.0` and `"sub": 8` (a 360-degree look).
- **Supersample for crisp edges.** `premium` draws at 2x and scales down (lanczos): clean outlines, no shimmering on thin ink lines, readable small text.
- **30 fps is the default** (cinematic, cheaper). Use 60 only for UI/scroll-style pieces: doubles the cost.
- **Anticipation + follow-through:** before a big move, a small opposite move (3-6 frames); after it, a settle (overshoot then rest). Hold still for a beat after every reveal (6-12 frames) so the eye can read.
- **Stagger:** several things appearing = offset each by 3-5 frames, never all at once.
- **Deterministic everything:** same time in, same picture out (seed randomness). Required by the renderer.

## B. Camera movement vocabulary (use one motivated move per shot)
| move | what it says | three3d film (`look(pos,target,fov,roll)`) | html page |
|---|---|---|---|
| slow push-in | tension, "listen to this" | move pos toward head 8-15% over the shot, fov 38 to 34 | stage `scale(1 -> 1.06..1.12)` with ease |
| pull-back reveal | the joke / the twist | start tight on the prop, back off to show the room | scale 1.2 -> 1.0 |
| crane-down establish | start of a scene | high pos, 24-28 mm (fov 55-60), tilt down to eye level | translateY + slight scale |
| dolly-zoom (vertigo) | "oh no" moment | pos backs away while fov narrows: `fov = 2*atan(halfHeight/dist)` so the face keeps its size; add a 4-6 degree roll | not recommended |
| whip pan | cut between reactions | hold, 0.28 s fast yaw with roll about 3 degrees, hold; shutter 1.0 | translateX 40% with blur, shutter 1.0 |
| snap zoom (ECU) | the punchline lands | 3-4 frame ease-out fov 40 to 22 on the action | scale 1 -> 1.4 in 4 frames |
| handheld | documentary, realism | add smooth noise: position +-0.01 m at 1-2 Hz, roll +-0.3 degree | translate +-3 px, rotate +-0.15 degree |
| parallax | depth in 2D | n/a | 3-5 layers moving at different speeds (back 0.3x, mid 0.6x, front 1.0x) |
| rack focus | shift attention | `ctx.end(t,{dof:[focusDist, aperture]})`: animate focusDist from one subject to another in 12-20 frames | blur() on the layers |
Rules: shots last 2-3.5 s, every shot has a size, an angle and a move; heads stay the brightest thing; reactions land 0-3 frames BEFORE the spoken word (use `words.json`). More in `engines/three3d/FILM-API.md` (house directing rules).

## C. Picture quality
- Draw at least the final size (1080x1920); premium draws 2160x3840 then scales down.
- **Safe zone** (TikTok/Reels UI covers the edges): text inside x 120..888, y 288..1248 of 1080x1920.
- Keep frame luma about 100-130/255 for 3D, contrast on the text at least 4.5:1, text at least 56 px on 1080 wide.
- Film grain 3-6% and a light vignette hide banding and make flat vector art feel finished (three3d's grade already has both).
- Last frame: never end on a half-faded frame; hold the end card 0.5 s.

## D. Encoding (set in the template, do not change without a reason)
h264, yuv420p, 14 Mbps for standard (20 for premium), `+faststart`, AAC 192k, NVENC p7 on the T4 with a x264 fallback. Check the final file with `gpu_fetch.py` (size, fps, length, audio, loudness -14 +-2.5, no black frames, no frozen frames).

## E. What a GPU could add later (not verified, test with one tiny job and record it in GPU.md section 7)
Frame interpolation (RIFE) to turn 30 fps into smooth 60, AI upscaling (Real-ESRGAN) for old art, depth-aware parallax from a single image, AI video clips for b-roll (480p, 5 s). Never promise these before the test job passes.
