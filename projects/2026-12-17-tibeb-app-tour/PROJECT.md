# tibeb-app-tour
- Created: 2026-12-17   Engine: Remotion 4   Length: 39 s   Output: 1920x1080, 30 fps   Platform: YouTube
- Status: final (not posted)
- Idea: tour of Tibeb using real app screens, 3D phone camera moves, continuous music. Voice says "Tibeb" only (no KSS).

## Rebuild (from visuals/)
1. npm ci; python3 voice.py; python3 music.py
2. python3 ../../../skills/shorts-studio/scripts/midi_render.py song.mid music.wav; python3 mix.py
3. SCALE=1 BROWSER=<chromium> MODE=chrome-for-testing node render.mjs video out.mp4

## Notes
- Screens captured from a local run with made-up demo students; capture/stub.js is the offline question writer used (not real AI output).
- The AI analysis box was removed from the Insights screen (test filler that contradicted the numbers).
- Colab T4: Chrome drew with software only (0% GPU). 1080p in 6 pieces, about 4 min each; GPU used for nvenc and the Whisper check.
- "Learn it all" and "Practice to mastery" were written by Claude, not an official motto.
