# Library: reusable building blocks (use these before making new ones)

Everything here is ready to copy into a new video. Paths are inside `skills/shorts-studio/`.

| Block | Where | Use for |
|---|---|---|
| 3D characters (18 presets + sheet image) | `library/characters/cast.json`, `lineup.jpg` | `ctx.character(preset)` in any three3d film; look at `lineup.jpg` to choose people |
| Character sheet film | `engines/three3d/engine/films/cast-lineup.js` | Render a wide contact sheet after editing a preset |
| 3D rig (Mixamo Xbot) | `engines/three3d/engine/assets/rigs/Xbot.glb` | The skeleton and animation clips behind every character |
| Props (140 Kenney + 53 KayKit, CC0) | `engines/three3d/engine/assets/props/`, `library/props/CATALOG.md` | Desks, computers, kitchen, beds, plants, lamps |
| Sets | office (default), home (`&set=home`), track | `engines/three3d/FILM-API.md` |
| Sample films | `engines/three3d/engine/films/paycut.js` (15 s worked example), `smoke.js` (4 s minimal) | Copy as a starting point |
| Fonts | `engines/three3d/engine/film/Anton.ttf`, `Inter-Black.otf`; more via `vendor/lemo-opuscar/tools/fonts_npm.sh` | Captions and titles |
| Cue sheets (15/30/60 s) | `library/cue-sheets/*.json` | Starting sound mixes for `soundlab.py mix` |
| Music tracks (finished, reusable) | `library/music/INDEX.md` | Background music and songs made before: check here first |
| Story template | `library/scripts/deadpan-story-template.md` | Writing the script |
| Sound effects (CC0) | `assets/sfx/`, `assets/sfx/TOP-PICKS.md` | Whooshes, impacts, ui, meme sounds |
| Film styles (99) | `vendor/lemo-opuscar/styles/` | Looks to borrow (palette, camera, type) |
| Effects overlays | `vendor/sakuga-vfx`, `vendor/pixelfx` | Anime bursts, pixel effects |
| Easing curves | `vendor/friction-reference/easings.js` | Pop, elastic, bounce, snap |
| Ready blocks and examples of other engines | `vendor/hyperframes/registry-components` (reusable HTML motion blocks), `vendor/scenario-skills/skills/scenario-kinetic-film/assets/examples`, `vendor/cartoon-shorts/examples` | Copy-and-edit starters |

When you make something new and good (a character, a set, a film, a cue sheet), add it here and list it in this table so the next session finds it.
