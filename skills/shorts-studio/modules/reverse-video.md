# MODULE: reverse-video (take a reference video apart into numbers + a style spec)

Source: https://github.com/kelano86/reverse-video (see vendored LICENSE). Vendored in full: vendor/reverse-video/ (SKILL.md, scripts/{measure,listen,strips,compare,fetch,doctor,common}.py, references/{checklist,style-spec,teardown-template}.md, a finished example teardown).

## PURPOSE
Measure what numbers can settle about ANY video (every cut, shot length, camera moves, palette, brightness/blacks, loudness, speech rate, caption timing, SFX/music), then read frames and frame-by-frame strips for the rest, and write a teardown + machine-readable `style.json` + a plan to recreate it. Used to (a) learn why a viral short works, (b) hold OUR film to the same numbers (the style-short loop, modules/style-short.md).

## WHEN TO USE
Joey says "reverse this video", "how is this edited", "make mine like this", "study this channel's style", or we want a before/after check of our own render against a reference. Needs a VIDEO FILE (see limits).

## TESTED HERE
- `python3 -I vendor/reverse-video/scripts/doctor.py`: ffmpeg/ffprobe/node/numpy/scipy/pillow/opencv/onnxruntime OK. Missing in the sandbox: faster-whisper, torch/transformers (AST+CLAP listening), demucs, yt-dlp, shapely/pyclipper (OCR), YuNet face model (403).
- LIGHT MODE WORKS (about 15 s for a 15 s 1080x1920 clip, no models):
  `mkdir w && cp clip.mp4 w/video.mp4 && python3 -I scripts/measure.py w --stems off --ocr off`
  gives: format/fps, shots and cuts per minute, shot-length mean/median/p10/p90, cut types (new/jump/punch/transition), camera moves (snap zoom, push in, handheld), push rate, palette, brightness/black/white/saturation/warmth, LUFS, LRA, true peak, shot list with timecodes, and images: pacing_map.png, shot boards, contact sheets, hook_5s.jpg, palette.jpg. On our own paycut film it read -14.2 LUFS / -0.9 dBTP (same as our meter).
  Then use `strips.py w 12.4 --dur 0.8 [--crop x,y,w,h]` for every-frame strips of an animation (entrance type, frames, easing, overshoot).
- PATCH (ffmpeg 6.1): `-/filter:v` (ffmpeg 7 only) replaced by `-filter_script:v` in measure.py; before it the board frames came back empty.
- Without the models: no transcript/word timing (give it a transcript yourself), no face data, no OCR, no named sound effects. Say so in the teardown; tag such rows "not measured".

## LIMITS HERE
YouTube/Instagram/TikTok downloads are blocked in the sandbox: Joey must UPLOAD the reference file(s) (a screen recording of the reel is fine; note a recording of a recording is lower quality and may carry the phone UI). `fetch.py` is not usable. Never ask for his cookies.
Cut detector caveats (their testing): dissolves and slow wipes need eyes; a screen/phone filmed in frame inflates the cut count; a 25 fps recording inside a 60 fps file repeats frames (handled, warned); handheld zooms are "handheld push/pull", `snap zoom` = sudden zoom inside a steady shot.

## THE METHOD (their 12 steps, condensed; SKILL.md has the detail)
1 scope (one video = that video; "the creator's style" needs 3-5 videos, steady rows = style, varies rows = topic) -> 2 fetch (upload) -> 3 measure -> 4 read summary.md then the pacing map (bunching and quiet = the structure) -> 5 LOOK in order: hook_5s, shot boards, sheets, text crops, palette; build a SHOT TAXONOMY (name each composition, count, purpose) -> 6 strips for every animated element (6-12 for a short) -> 7 script: beat map (hook, context, promise, proof, step, re-hook, payoff, CTA), hook anatomy first 3 s / 15 s, retention devices, language stats, CTA, then the FORMULA as a fill-in template in new words -> 8 listen (needs models: skipped here; instead state what we could infer from the waveform/loudness only) -> 9 compare several (compare.py) -> 10 write teardown.md (references/teardown-template.md) and style.json (references/style-spec.md: format, script, pacing, shots, editing, motion elements with frames/easing/overshoot, type, colour, sound, packaging, confidence) -> 11 recreate plan in OUR tools (which engine, which module, numbers) incl. CLASHES with our rules -> 12 check (every number matches measures.json, every "seen" has a timestamp, nothing of theirs copied).
Tag every claim: (measured) (heard) (seen 0:12) (inferred). An untagged rule is unfinished.

## RULES
- Measure before describing; when eyes and numbers disagree run a strip and say which you trust.
- Recreate the STYLE, never the video: structure, rhythm, layout, technique are fair; their footage, music, characters, logos, exact lines, branded look-alikes are not.
- Fonts: say "closest free match, not confirmed".
- The user's rules win; list clashes, he decides.
- Free and local only; no sign-in, no cookies.
- Claude cannot hear: sound rows are model guesses or numbers; Joey's ears decide.

## HOW IT FEEDS OUR SKILL
- Reference upload -> measure -> `style.json` -> choose engine (three3d / style-short / hyperframes / ...) and set targets: cuts per minute, shot length, caption words per chunk and hold, bed-under-voice level, effects per minute.
- After a render: `measure.py` on OUR mix in a NEW work folder (a reused folder returned old numbers in older versions) and compare row by row (steady rows). Use the safe-zone and -14/-1.5 numbers as OUR fixed targets regardless of the reference's loudness.

## CREDIT
kelano86/reverse-video.
