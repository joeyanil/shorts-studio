# tibeb-kss-intro
- Created: 2026-12-16   Look/engine: HTML motion graphics (virtual camera), Playwright frames   Length: 15 s   Platform: YouTube (16:9, 4K, asked by Joey)
- Status: final (not posted)
- Hook: This is Tibeb KSS
- Idea: introduction to the platform: teacher uploads, checked questions, practice to mastery, class insights

## Decisions
- Widescreen 3840x2160 (not the usual vertical). Female voice: Kokoro af_heart. Music: soundlab upbeat.
- Spoken as "Tibbeb" for pronunciation; captions show "Tibeb".
- "Learn it all" and "Practice to mastery" were written by Claude, not an official motto.
- Question and chart are labelled EXAMPLE; screens are drawings, not app recordings.

## How to rebuild
1. cd visuals && sh rebuild.sh
2. Submit visuals/tibeb_render.py to the Colab GPU bridge (or LOCAL=1 python3 tibeb_render.py).

## GPU notes
- Job 007 in joeyanil/Colab-GPU: 450 frames drawn in 200 s on the Colab CPU; the GPU only encoded (h264_nvenc).

## Open
- Joey to check by ear: "Tibeb" pronunciation, music/effects balance.
