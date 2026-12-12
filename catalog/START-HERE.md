# Start here, Joey (how to actually use this)

You do not need to know what each repo does. Claude reads the repo and knows. Do this:

1. Open a new Claude chat and paste: **"Here is my repo: https://github.com/joeyanil/shorts-studio. What should we create today for TikTok?"** (If Claude cannot read the repo link, add: "Use the GitHub connection / clone it with the add_repo tool".)
2. Claude reads `CLAUDE.md`, the catalogue and the ideas, then offers you 3 ideas. Pick one (or say "surprise me").
3. Claude builds it. You wait for the final message and the mp4. Say what you liked or want changed. Claude then logs it in `projects/LOG.md`.

## Good first tries (all need nothing from you)
- **Deadpan 3D, 15 s:** "Make the paycut skit: I pay my boss to quit."
- **Look sheet:** "Show me the 18 characters and pick the best 3 for a coworker gag."
- **Sound only:** "Make a 15 s phonk beat and show me the analysis."
- **Kinetic text:** "15 s hype reel with huge words on the beat, 3 facts about space."

## If something breaks
Tell Claude "run doctor and fix it" (`python3 scripts/doctor.py`, then `bash scripts/setup.sh`). Each new chat starts with an empty sandbox: setup takes 1-2 minutes.

## Things only you can judge
How funny it is, whether the voice feels right, whether the music fits. Claude measures loudness and checks frames, but cannot hear or watch. Tell it what felt off.
