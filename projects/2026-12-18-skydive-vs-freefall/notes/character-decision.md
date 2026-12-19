# Character decision: who presents the video

Written 2026-12-19. Documentation only. Nothing was rebuilt.

## The character Joey wants
**Clawd**, the small orange block character (Anthropic's Claude Code mascot), as in Joey's photo of the 3D-printed figure:
- square orange body, small block arms on both sides, short block legs
- black ">  <" eyes
- tangible, toy-like, minimal

**Bean is retired** (mint paper-cut, leaf sprout, big white eyes). Clawd is on screen for the whole film and does all the acting. Screens, diagrams and product shots only support him.

## What already exists in this repo

| Option | Where | What it is | Good | Limit |
|---|---|---|---|---|
| A. Clawd, painted 2D | `vendor/claude-animation-base/src/clawd.js` (MIT) | Clawd: 10x6 body, 4 legs, arm nubs. 31 ready emotions, 5 turn views, hats | The `squeeze` eyes are exactly ">  <". Best acting kit: surprised, smug, suspicious, shy, proud, nervous, angry, confused, laugh. Works now | Flat watercolour and ink look, not the glossy 3D toy. Its rulebook bans text inside the picture (captions and UI would be added separately). Software rendering is slow (3 to 5 s per frame measured in the module notes) |
| B. Clawd, 3D film | `vendor/onetake/cases/clawd-desktop-19s` | A finished film: extruded 3D Clawd acts as the mouse pointer on a glass desktop. Method in `vendor/onetake/references/3d.md` | Closest to Joey's photo. The idea (Clawd operates a computer) fits our story perfectly | Film only. The Blender model and source are not public, so there is no ready rig to reuse |
| C. Clawd, pixel | `vendor/lemo-opuscar/styles/living-screencast/demo/clawd.js`, `vendor/pdoomvideo/src/clawd.js` | 18x10 pixel Clawd with arm and leg poses | Good for a screen-recording look | Pixel style, not Joey's photo |
| Not suitable | `engines/three3d` (white round heads, Mixamo rig only), hyperframes `mascot-rig`, paper-reel box mascot | Other mascots | | Different characters |

## Recommendation
**Build Clawd as a simple 3D block character** (his shape is just boxes: body, two arm blocks, four leg blocks, two ">  <" eyes) in Three.js, lit and filmed like the 3D look in `onetake/references/3d.md`, and use the **emotion list and acting rules from Option A** to drive his faces and body.
Why: it matches the photo best and keeps one character all the way through. It is the same character, not a new one. The limit is honest: no ready 3D rig exists in the repo, so this needs one new small model file.

Fallback if Joey wants speed or a lower render cost: **Option A** as it is (ready today, strongest acting).

## Joey to decide
1. 3D Clawd (recommended), painted 2D Clawd (fastest), or pixel Clawd?
2. Not until Joey approves the script.

## Licence note
Clawd belongs to Anthropic. The repo marks Clawd files as excluded from its open licences (`vendor/lemo-opuscar/LICENSES/LicenseRef-Clawd.txt`). This is a fan video: keep "fan-made, not affiliated" in the caption, as the old handoff already planned.
