# Skydive vs Freefall - handoff (saved 2026-12-19, sandbox limit)

Video: 1080x1920, 30 fps, 67.03 s, TikTok. Narrator = Bean, an ORIGINAL paper-cut character (not Clawd). Voice am_michael (Kokoro).

## Done (all CPU, no GPU needed)
- research/facts.md (every number sourced), script/script.json (26 lines), audio/voice (voice.wav, timeline.json, timeline.refined.json)
- visuals/: lib.js, bean.js, props.js, anim.js, scenes_a.js (S01-S08), scenes_b.js (S09-S24), scenes.js, render.js
- build/: voice.py, refine_words.py (word times snapped to real audio onsets), make_audio.py (music A->B, 95 sfx from build/events.json, mix -14.1 LUFS), events.json, scene_table.json, cue.json
- audio/mix/mix.wav is the finished soundtrack. Draft stills of all 24 scenes were reviewed; layout fixes applied.
- Speed measured: full-res render about 0.13 s/frame here (150 frames = 19.6 s), so ~2011 frames is ~5 min on CPU; Joey asked to use Colab for the final render.

## Next (in order)
1. cd visuals && npm install (node_modules is not saved) then: node render.js info
2. Render final in chunks on Colab: node render.js chunk F0 F1 --scale 1 --out ../renders/final/cNNN.mp4 (frames 0-2011, 300 per chunk), concat, mux with audio/mix/mix.wav
3. QA gates (not written yet): safe-zone text boxes, determinism (same frame twice = same hash), sfx time == picture event time, loudness -14 LUFS, no black/frozen frames, audio/video length within 40 ms, contact sheet + 2 review passes
4. Known to check: S12 caption vs props overlap, S17 face crop, S07 race props are plain, banner count vs skill (10-18)
5. Post notes: turn on TikTok "AI-generated content" label; keep "fan-made, not affiliated" in the caption.
