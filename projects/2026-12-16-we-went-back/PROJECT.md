# We Went Back (Artemis II beat edit), 2026-12-16
14.4 s, 1080x1920, 30 fps, 150 BPM (1 beat = 12 frames). Photos: NASA (ids in engine.py). Music: original, synthesized in engine.py.
Rebuild: `python3 tools/bridge.py run engine.py` in joeyanil/Colab-GPU (about 40 s on a T4). Env MODE defaults to render; edit to `stills` for a test sheet.
Edit SHOTS (timing, camera, transition), TEXT (captions), PICKS (photo, focus x/y).
Transitions available: zoom, flash, shatter, halftone, whip, glitch. Depth parallax uses Depth-Anything-V2-Small.
Final video: `renders/we_went_back.mp4` (1080x1920, 14.4 s, copied from the old Colab-GPU results/016_moon_final2).
