# MODULE: claude-shorts (long video -> viral clips: score, approve, snap cuts, reframe, animated captions, export)

Source: https://github.com/AgriciDaniel/claude-shorts (see vendored LICENSE). Vendored: vendor/claude-shorts/ = SKILL.md (10-step pipeline), references/{scoring-rubric, caption-styles, platform-specs, remotion-patterns}.md, scripts/{preflight.sh, transcribe.py, detect_content.py, snap_boundaries.py, compute_reframe.py, export.sh, validate.sh, detect_gpu.sh}, remotion/ (ShortVideo composition; Bold/Bounce/Clean caption components, HookOverlay, ProgressBar, VideoFrame; fonts Montserrat, Bangers, Inter OFL; render.mjs bundle-once-render-many), install/setup scripts (not needed here).

## PURPOSE
The CLIPPER: Joey (or a creator) gives ONE long video (podcast, stream, tutorial) and we cut the best 15-55 s vertical clips from it, with a hook overlay, animated word captions and a progress bar, exported per platform.

## WHEN TO USE
"turn this long video into shorts / clips / reels", "find the best moments", any user-supplied LONG recording. For making new animation from nothing use three3d/style-short instead. For polishing one clip use ffmpeg-skill / ghost-editor.

## TESTED HERE (sandbox)
- `remotion/render.mjs` patched: `openBrowser("chrome", {browserExecutable: $CHROME_BIN, chromiumOptions:{gl: $REMOTION_GL}})`. Setup: `cp -r vendor/claude-shorts /tmp/cs && cd /tmp/cs/remotion && npm install` (198 packages, 5 s). Run with `CHROME_BIN=/usr/bin/google-chrome REMOTION_GL=swangle node remotion/render.mjs --segments seg.json --reframe rf.json --captions tr.json --style bold|bounce|clean --clips-dir clips --output-dir out`.
  Measured: a 5 s 1080x1920 clip with hook + bold captions + progress bar renders in ~49 s (about 10 s per second of video; plan accordingly: a 40 s clip is ~7 min).
- `export.sh` (tiktok profile) and `validate.sh` work; `preflight.sh` works (needs `npm install` done or reports it).
- PATCHES: validate.sh parsed ffprobe CSV badly with newer ffprobe ("1080,x1920,") -> fixed with `head -n1 | tr -d ','`; preflight.sh no longer fails when the Whisper venv is missing (warning only, since transcription is unavailable here); caption `bottom` 350 -> 690 and hook `top` 40 -> 300 so everything sits in OUR safe zone (caption bottom edge y <= 1230, hook starts y >= 300). Verified on a frame: hook at y ~330-385, caption at y ~1185.
- NOT usable here: `transcribe.py` (faster-whisper + Hugging Face weights blocked), GPU/NVENC. `snap_boundaries.py` needs a WhisperX-style transcript (segments[].words[]), so it works only if Joey supplies word-level timing (SRT -> convert) or we make one with our own forced estimates; `compute_reframe.py`/`detect_content.py` need opencv/mediapipe (opencv is present; test before relying).

## THE PIPELINE (kept)
1 PREFLIGHT (preflight.sh: playable, resolution, disk, tools) -> 2 TRANSCRIBE (here: ask Joey for a transcript/SRT; without word times cut on silence + his timestamps) -> 3 DETECT content type (talking-head: face-tracked centre crop; screen: letterboxed layout with cursor tracking, zoom 0.55; podcast: speaker tracking or centre crop) -> 4 ANALYZE: Claude reads the transcript, scores 8-12 candidates (15-55 s) -> 5 PRESENT a table (time, duration, score, hook, why) and ask which segments, caption style, platform -> 6 APPROVE (adjust timecodes; write approved_segments.json) -> 7 SNAP boundaries to word/sentence ends (+300 ms padding, silencedetect, min 5 s / max 60 s) -> 8 PREPARE (stream-copy cut `ffmpeg -ss -to -c copy`, compute reframe) -> 9 RENDER via Remotion (one clip at a time, retry once) -> 10 EXPORT per platform (YouTube Shorts H.264 High 4.2 12 Mbps AAC 192k; TikTok CRF 18 slow AAC 128k; Instagram 4.5 Mbps AAC 128k; all with loudnorm -14 TP -1) -> validate.sh (playable, 1080x1920, audio not silent, size, codec, 3-90 s).
Rules: always preflight, always present segments for approval (never auto-render), keep the user's choices, stream-copy for cutting, report as each segment finishes, offer to clean temp files.

## SCORING RUBRIC (references/scoring-rubric.md; USE THIS for any "which part is best" decision)
final = hook x0.30 + standalone coherence x0.25 + emotional intensity x0.20 + value density x0.15 + payoff x0.10 (each 0-100). Threshold 60; 8-12 candidates from a 30-60 min video; diversify topics; >= 2 min apart.
- Hook archetypes (score): Bold/Contrarian 80-100, Curiosity gap 75-95, Value promise 70-90, Pattern interrupt 70-90, Payoff preview 65-85, Mid-action start 60-80, Hidden knowledge 60-80, Weak/generic ("so today I want to talk about") 10-40. Boosters +5-10: a specific number, a recognisable name, personal experience.
- Coherence red flags: "as I mentioned earlier", "going back to", pronouns with no referent, cut mid-sentence.
- Emotion, value density and payoff tables: see the file (punchline 85-100, CTA 75-90, etc.). Penalise > 30 % filler.
- Hook overlay text: line 1 = 4-8 words, line 2 = 3-6 words; must complement, not repeat, the first spoken words.
- Transcript cleanup for captions: remove fillers (um, uh, you know, like, I mean, basically), fix obvious errors, keep timestamps unchanged.

## CAPTION STYLES (references/caption-styles.md; components in remotion/src/components)
bold: Montserrat 800, 72 px, UPPERCASE, 2-3 words/page, 800 ms combine, white with YELLOW active word (#FFD700), 3 px black outline, pop-in spring {mass 1, damping 12, stiffness 200}. bounce: Bangers 84 px, uppercase, 1-2 words, rotating colours (cyan, magenta, lime, yellow, orange, hot pink), spring {1, 8, 180}, scale 0.7 -> 1.2 -> 1.0. clean: Inter Bold 56 px, normal case, 3-5 words, fade 6 frames, soft shadow. Our own scripts/captions.py has pop|clean|bold-box in ASS for non-Remotion paths; pick Remotion styles when the clip is rendered through Remotion anyway.
Their stated positions (caption 350 px from bottom, hook in top 200 px) are INSIDE the platform UI zone for our rule: patched as above. Their measured platform safe zones (median of 10+ community measurements, 1080x1920): TikTok top 150 / bottom 320 / left 60 / right 120; Shorts 150 / 350 / 60 / 150; Reels 210 / 340 / 40 / 100; universal top 210 / bottom 450 / right 150 (safe area 870x1260). OUR rule (x 120..888, y 288..1248) is stricter on top and bottom; keep ours.
Captions are centred at x 540 here; our convention is x 504 (slightly left of centre because of the right-side button column): shift in the component if Joey wants strict consistency.

## HOW IT FITS
- For footage Joey records or uploads (lecture, podcast, gameplay + voice): this module + modules/ffmpeg-skill.md (cuts, loudness) + modules/ghost-editor.md (take selection/taste rules for talking heads) + modules/reverse-video.md (study a reference).
- Our standard final loudness (-14 LUFS, ceiling -1.5 dBTP) replaces their TP -1 in export.sh: change `TP=-1` to `TP=-1.5` in export.sh when running (not yet patched in the vendored copy because loudnorm two-pass behaviour should be re-validated with check.py after).
- Honest note: this repo gives clip SELECTION (rubric) and captions; the "viral" judgement is Claude's reading of text only: it cannot see the delivery, humour or visuals. Show Joey the candidate table and let him pick.

## CREDIT
AgriciDaniel/claude-shorts (see LICENSE). Fonts OFL.
