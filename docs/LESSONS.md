# Lessons from real sessions (read before building a video)

Newest first. Facts measured in that session; re-check if the setup changed.

## 2026-12-17: Tibeb intro (15 s) and app tour (39 s, Remotion)

### Rendering: do not repeat these
- **Do not default to 4K.** Joey said 700 to 1000 lines is enough: render 1080p unless he asks for more. A heavy Remotion film at 4K was heading for about 2 hours.
- **Never send one big job.** Cut into pieces of a few minutes each (worker kills jobs at 30 min). Worked: 1 setup job (unpacks the project once) + 6 pieces of 195 frames (first took 234 s) + 1 join job.
- **Check the GPU is really drawing.** Headless Chrome on the Colab T4 fell back to SwiftShader/llvmpipe for default, angle-egl and vulkan flags: 0% GPU. angle-egl was 2.5x slower. The GPU only helped with nvenc encoding and Whisper. For HTML/Remotion video the GPU gives little; say so up front.
- Remotion scale must give whole pixel sizes: `4/3` written as 1.3333333333 fails (height 1439.999999964). Use 1 for 1080p.
- Remotion: concurrency must not exceed CPU count. In this sandbox use `MODE=chrome-for-testing` with Playwright's Chromium (its own browser download is blocked).
- Job logs keep only the last 200 KB. A Python warning that prints a line holding base64 data wiped a test report. Keep the data in a variable, silence warnings, write results to `$JOB_OUT/report.txt`.
- Worker heartbeat does not update while a job runs, and output appears only when a job ends. Queue jobs, then let Joey text when done instead of waiting with tool calls.
- Test locally with a few frames only; a long dry run wastes Joey's time.

### Video craft: what Joey liked and asked for
- First try was a generic ad; he wanted a real **introduction to the product**, with one camera journey and flow.
- Next he wanted **real app screens** (run the app locally, capture with Playwright at 3x), more camera moves (3D phone, zooms, parts of the UI lifting out) and **continuous instrument music**, not only clicks.
- He asked to push design far past the first idea. Worked: golden light leading the camera, cuts on the music beat (100 bpm = 18 frames a beat), words rising one by one, screen-wall finale.
- In the Tibeb name, **say "Tibeb" only, never "KSS"** (TTS spelling "Tibbeb"). Female voice Kokoro `af_heart`, captions under.
- Look at a contact sheet before every full render. It caught broken logo and fonts (placeholder text replaced inside base64), mid-transition crops and wrong card crops.
- Offline test writers put filler text in screens (a contradicting "AI analysis" box): read captured screens and tell Joey what was edited or made up.
- Speech can be checked with Whisper (ran on Colab).

### Saving
- This repo is public: nothing private in projects.
- Commit only the files you mean to. Two vendor licence files show as changed from line endings alone; `save_project.sh` swept them in once. Run `git status` first.
