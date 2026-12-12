# TEST FIRST: never say "that won't work here" without running a probe

**Why this exists:** Claude sometimes refuses a job because it *assumes* a tool (3D engine, Chrome, ffmpeg effects, Kokoro voice, npm packages) cannot run in the chat sandbox. In this sandbox they all do (last checked 2026-12-12). A guess is not a reason to refuse.

## The rule (strong)
1. **Before you refuse, skip a feature, or tell Joey something is impossible, run a probe.** One command: `sh skills/shorts-studio/scripts/probe.sh [names]`.
2. **Believe the probe, not memory.** `ok` means it works here. `FAIL` means read the cause printed next to it, try ONE sensible fix (install, set an env var from the module note), probe again.
3. **Only if it still fails** tell Joey exactly: what you ran, what it printed, what you think the cause is, and what you will use instead. Never write just "not supported in the sandbox".
4. **Keep tests tiny so they cost no tokens:** a few seconds, output through `tail -3`, a `timeout` on everything, **no video renders**, at most ONE small still (e.g. 270x480, `--fast 1`) when the real question is "does the engine draw".
5. Say what was tested ("probe: chrome ok, ffmpeg drawtext ok") in one line. Do not paste logs.

## Known real limits (these are tested facts, so no probe needed, but say them honestly)
- Blocked hosts: Hugging Face (so no Whisper / no AI model downloads), YouTube/TikTok/Instagram downloads, most CDNs, apt, GitHub REST API. Reachable: GitHub git/releases, npm, PyPI.
- No GPU: no AI video generation (MotionClone and similar are PC-only). Claude cannot hear or watch video: verify by measurement and stills.
- Free plan: no browser control, computer control, scheduled tasks.
Everything else: **probe first.**

## Cheap probes (what `probe.sh` does)
| name | checks | cost |
|---|---|---|
| tools | ffmpeg/ffprobe/node/npm/python/git/curl exist; ffmpeg has drawtext, subtitles (libass), loudnorm | ~1 s |
| net | github, npm, PyPI, crates.io, Hugging Face reachable (HTTP code only) | ~5 s |
| chrome | headless Chrome starts and loads a page | ~3 s |
| python | numpy, PIL, scipy, soundfile, cv2, onnxruntime, kokoro_onnx import | ~3 s |
| node | node runs, npm registry reachable | ~2 s |
| kokoro | the two voice model files are downloaded | instant |
| three3d | engine files present, node_modules installed | instant |

## Per-engine "does it start" checks (add only when needed)
- **3D engine:** `cd engines/three3d/engine && npm ci` then `timeout 200 node render_farm.cjs --film films/smoke.js --stills 1 --out /tmp/p --w 270 --h 480 --fast 1 | tail -2` and look at the one still.
- **Voice:** `python3 engines/soundlab/voice.py` with a 3-word line, then `python3 engines/soundlab/analyze.py out.wav | tail -3`.
- **Chrome films (motionmaxxing, cartoon-shorts):** set `CHROME_PATH=/usr/bin/google-chrome`, render one still only.
If the check passes, carry on with the real job. If a module note lists env vars (CHROME_BIN, REMOTION_GL=swangle, LEMO_ANGLE=swiftshader, LEMO_OLD_FFMPEG=1), set them before concluding failure.
