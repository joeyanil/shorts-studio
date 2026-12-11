# MODULE: motion-graphics-pdf ("Motion Graphics with Claude Code", a 20-page guide by Damiano Caudullo, 14 tested prompts)

## PURPOSE
A prompt-driven workflow: Claude writes animation as a small web page (HTML + GSAP), a tool (HyperFrames) renders it frame by frame to MP4. The guide gives the process, 10 named motion moves, 4 ready style blocks, 6 use-case prompts, a sound rule and fix-it tips. Full text: `vendor/motion-graphics-pdf/guide-text.txt`; style blocks: `vendor/motion-graphics-pdf/style-blocks.md`. The engine behind it is `vendor/hyperframes` (see `modules/hyperframes.md`).

## WHEN TO USE
- Text-only 15 s vertical videos, product/SaaS promos, cards and counters over a talking clip, any "make it look designed" request. Pick one of the four looks, keep it for the whole video.
- Method for iterating: get a base you like, then change one moment at a time ("when I say X, show Y": say the moment in words, not seconds).

## THE 10 MOVES (name them in prompts)
Rise (fade in + up a little), Pop (scale from small with overshoot), Count-up, Checklist tick, Typewriter, Slide-in, Blur-in, Punch-in (whole frame zooms fast: for the line to remember), Reframe (video shrinks into a card, something new appears), Bar fill.

## THE 4 LOOKS (details in style-blocks.md)
1. Kinetic Type: black, white all-caps Archivo Black, one accent #c6ff3d per screen, words slam in on the beat (power4.out 0.25-0.4 s), mix slide/stretch/split. Hooks and punchy scripts.
2. Liquid Glass: frosted cards (80% white, 30 px blur, 32 px radius), drifting pastel blobs, Inter, green #34c759 only for ticks, calm power3.out, nothing bounces.
3. Editorial Grain: paper #efe8dc + animated SVG noise ~12%, Instrument Serif upright+italic, ink #1a1a1a + red #c2412d, rotated cut-outs, imperfect timing. Heavy files: render with `--crf 23`.
4. Pop Bold: flat #c6ff3d/#8a3cff/#ff4fd8/#111, 4 px outlines, hard 8 px shadows, Bricolage Grotesque 800, back.out(2.5) bounce, spinning stickers.

## RECIPES (in our sandbox)
- Base text-only prompt: 1080x1920 at 30 fps, exact words kept, ONE SENTENCE PER SCREEN, wrap long lines to 2-3 lines, keep text inside the middle 80% of the width (we use the stricter safe zone x120..888, y288..1248), STYLE block pasted under.
- Product/launch structure: 0-2 s logo reveal; 2-9 s three features, each SHOWING the product doing it (build app screen/phone/logo in HTML+CSS); end card with one line + call to action. Use the user's real numbers, never invent.
- Graphics over a clip: transcribe first, keep video untouched, one graphic per important moment on the exact word, nothing in the first 3 seconds, nothing on the face, out of the bottom third (captions) and the side 10%.
- Overlay for another editor: transparent export, solid cards (frosted blur disappears with nothing behind): ProRes 4444 `--format mov` or PNG sequence.
- Fix-its: wrong font → put the file in `fonts/` and say "use the font file in fonts"; text cut off → middle 80%; card covers captions → move above caption area; timing off up to ~1 s with speech-to-text → say the word it should land on; huge file → `--crf 23`.
- Render flags (HyperFrames): `--fps 60`, `--resolution 4k`, `--format mov|png-sequence`, `-o name`.

## SOUND RULE (from the guide)
Tiny clicks on things that matter only: a tick per list item, a counter sound while a number rolls, one chime on the last card. NO sound when cards slide in/leave, NO whooshes. Effects sit ~20 dB under the voice. Use our soundlab UI/tick/chime generators (`modules/sound-studio.md`); this rule is for the clean "design-y" looks. The deadpan 3D and meme styles use impacts/whooshes instead.

## GOTCHAS
- Whisper/whisper-cpp (speech-to-text) is not available here (Hugging Face blocked): get a transcript or SRT from Joey, or use estimated word timings from soundlab Kokoro voice-over. Without exact word times, anchor on the voice file's measured speech segments.
- The guide's setup prompt is for Mac/Windows (Homebrew/winget): skip. In the sandbox use `modules/hyperframes.md` and `scripts/setup.sh`.
- Kit files (sfx, fonts, clip.mp4) were not part of the PDF: fonts come from npm (`fonts_npm.sh`).

## SKIPPED
Install steps for Mac/Windows, author promo.

## CREDIT
Damiano Caudullo (@damianodesu), "Motion Graphics with Claude Code" PDF guide.
