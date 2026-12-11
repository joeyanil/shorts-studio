# MODULE: freemocap (webcam motion capture: record yourself, drive the 3D characters)

## PURPOSE
FreeMoCap (AGPL-3.0) is markerless motion capture: 2+ ordinary cameras (webcams/phones) film a person; MediaPipe finds body/hand/face points per camera, calibration triangulates them into 3D. It is a desktop GUI + Python server needing cameras, calibration and model downloads, so it CANNOT run in the chat sandbox. Joey runs it on his own PC; our part is turning its output into character movement for `engines/three3d`.
Docs kept: `vendor/freemocap-reference/` (posthoc-mocap, blender-export, recording-structure, backend-mocap, LICENSE).

## WHEN TO USE
- Joey wants real human acting (a walk, a shrug, a dance, a wave) on the white-head 3D characters instead of hand-posed IK.
- Reference motion for timing: record the gag once, copy its beats.
- Not needed for ordinary talking skits (idle + face moods + arm IK are enough).

## RECIPES
1. On Joey's PC: `pip install freemocap[cpu]` (or `[cuda]` with an NVIDIA GPU), run `freemocap`, calibrate with a charuco board, record, process. Output folder: `~/freemocap_data/recordings/<name>/output/` with `mediapipe_body_3d_xyz.npy` (frames x 33 x 3, millimetres), hand `.npy`s, centre of mass, plus a `.blend` if Blender is installed.
2. Upload the `.npy` to the chat (it is small).
3. `python3 scripts/mocap_to_film.py mediapipe_body_3d_xyz.npy --out engines/three3d/engine/film/mocap.json --report` (smooths, fills gaps, resamples to 30 fps, scales to the character's ~2.0 m, outputs character-local hips/head/wrist/ankle positions + lean + yaw per frame; axes built from the shoulder line so left is always +x).
4. In the film: read `mocap.json`; each frame call `arm(c,'Left', Lw(c, ...f.lw))`, `arm(c,'Right', Lw(c, ...f.rw))`, `hips(c, f.hips[1]-baseline, ...)`, `c.root.rotation.y = f.yaw`. Details in `engines/three3d/FILM-API.md`.
5. Blender route (own PC): the exported `.blend` skeleton can be retargeted to Mixamo-like rigs; not part of our sandbox pipeline.

## KNOBS & NUMBERS
- MediaPipe body indices used: 0 nose, 11/12 shoulders, 13/14 elbows, 15/16 wrists, 23/24 hips, 25/26 knees, 27/28 ankles.
- `--smooth 5` (Hann window frames), `--height 2.0` (our cast), `--up z|y`, `--src-fps`.
- Use `--report`: head y should be about +0.6..0.9 above the hips; ~0 or negative means the up axis is wrong (try `--up y`).

## GOTCHAS
- The converter was tested on synthetic data only (no real capture available in the sandbox): check the first real file with `--report` and 3 stills.
- Only hands/feet/head/hips are used (the rig is IK-driven); no finger or face data.
- AGPL: do not copy FreeMoCap code into MIT parts; we only read its output files.
- Single-camera capture is not what FreeMoCap does; for one phone clip, MediaPipe-style tools need models that are blocked here.

## SKIPPED
Whole application (GUI, cameras, calibration, GPU), Blender addon, docs site.

## CREDIT
freemocap/freemocap (AGPL-3.0). `scripts/mocap_to_film.py` is ours.
