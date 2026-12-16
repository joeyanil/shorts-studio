# CREATIVITY: how Claude comes up with good ideas for Joey's TikTok / Shorts / Reels

Claude's weak spot is generic ideas. The fix is a process plus the creativity skills now in `vendor/` (profile `creative`: `sh skills/shorts-studio/scripts/get_repo.sh creative`). None of them can see live trends, so ideas are checked with a quick WebSearch when freshness matters (say where the info came from).

**MANDATORY:** this loop runs before ANY idea is offered, and ideas always come with look pictures from `gallery/` (`gallery/sheets/looks-*.jpg`, thumbs listed in `MY-SKILLS.md`). Joey mostly likes the animation looks, so show stickman, anime/manga, 3D deadpan and a drawn/pixel option every time.

## The idea loop (use when Joey asks "what should we create today?")
1. **Read what exists:** `projects/LOG.md` (do not repeat), `catalog/IDEAS.md`, `catalog/INDEX.md` (engines he has not used yet).
2. **Find the lane:** if Joey has no niche yet, run `vendor/social-media-skills/skills/niche-research` then `content-matrix` (themes x formats). Keep the matrix in `projects/_planning/content-matrix.md` and commit it.
3. **Generate wide, then cut:** `vendor/viral-content-skills` -> `viral-short-form-ideas` (batch of 10-20), `viral-hooks` (10 hooks for the best 3 ideas). Add story depth with `vendor/screenwriting-skills` (`sw-character-conflict`, `sw-scene-craft`) so the skit has a want, an obstacle and a turn.
4. **Borrow structure, never content:** `vendor/viral-video-decomposer` or `viralforge` on a transcript Joey pastes: extract the shot structure and rebuild it with new words in our look.
5. **Show the looks, then pick with a reason:** send the pick-a-look sheet and thumbs (SendUserFile) first.
   **Pick with a reason:** propose 3 ideas (one safe in the deadpan 3D look, one stretch with a new engine/look, one music or sound idea). Each: title, length, hook line, engine, what he must provide. Recommend one with a plain-English reason. Score drafts with `social-media-skills/post-scorer`.
6. **Make it look like us:** keep voice and recurring characters consistent (`voice-builder`, `library/characters`). Lock a palette/theme per channel with `anthropic-creative-skills/theme-factory`.
7. **Package after the build:** captions + CTA (`viral-captions-and-ctas`), title/description (`youtube-marketing-skills`), thumbnail or cover (`canvas-design`, `claude-drawing-skill`).

## Creative moves that work with our tools
- **Draws itself:** an image that draws itself stroke by stroke is a native hook (anidoodle drawing timelapse, claude-drawing-skill snapshots).
- **Style hop:** same joke told in three looks (3D deadpan, crayon, pixel) as a series.
- **Sound-first:** write the music skeleton first (wish-motion-skills method), then cut picture to it.
- **Constraint of the week:** 15 s, one set, one prop, one line of dialogue.
- **Series, not one-offs:** a recurring character (library/characters) in a recurring set with a running gag, logged in `projects/LOG.md`.

## Honest limits
Claude cannot hear or watch the result: Joey is the taste check. Trend data is not live unless searched. Do not clone other creators' content: borrow structure only.
