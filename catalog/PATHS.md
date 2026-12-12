# PATHS: which folders (and `get_repo.sh` profile) each job needs
Sizes measured 2026-12-12. Paths are inside `skills/shorts-studio/`. Core (always, ~1 MB): `catalog docs projects` + `modules scripts library`.

| Profile | Folders | Size | Use it for | Module |
|---|---|---|---|---|
| core | modules/ scripts/ library/ (+ root catalog, docs, projects) | 0.6 MB + docs | Planning, ideas, history, project folders | all `modules/*.md` |
| three3d | engines/three3d | 9.6 MB | Deadpan 3D character skits (TOP PRIORITY) | three3d-shorts |
| sound | engines/soundlab, assets/ (sfx) | 12 MB | Voice, music, effects, mix, measure | sound-studio |
| cartoon | vendor/cartoon-shorts 1.2, claude-animation-base 1.2, claude-animated-shorts 0.9, claude-3d-animated-shorts 0.6, style-short 1.8 | 5.7 MB | Flat cartoons, painted storybook, 3D-in-painted-world, Remotion kit | cartoon-shorts, painted-2d-claude-animation-base, style-short |
| motion | vendor/hyperframes 5.0, motionmaxxing 6.1, onetake 4.4, js-canvas-animation, barty-motion-graphics 3.2, motion-graphics-pdf, motionvideo | 19 MB | Kinetic text, promos, explainers, UI demos, true motion blur | hyperframes, motionmaxxing, onetake, motion-graphics-barty |
| lemo | vendor/lemo-opuscar | 37 MB | 99 film styles, director method, real instruments | lemo-opuscar |
| scenario | vendor/scenario-skills | 2.1 MB | Beat-synced kinetic type, lyric video, loops, text cards | scenario-skills |
| edit | vendor/ffmpeg-skill 3.6, ghost-editor 11, claude-shorts 1.1, reverse-video 2.3 | 18 MB | Edit/cut/reverse/caption existing clips, ffmpeg recipes | (see INDEX) |
| fx | vendor/sakuga-vfx 1.4, pixelfx 3.1, theatre-reference, friction-reference 0.7, lottie-motion-design, ff-tracking 2.4 | 8 MB | Anime VFX, pixel effects, easing, tracking | sakuga-vfx, pixelfx, theatre, friction |
| packs | vendor/iart-motion-skills | 3.2 MB | 14 craft packs: retention, chat story, ads, explainers | (see INDEX) |
| mocap | vendor/freemocap-reference, motionclone-reference, motionframe | 11 MB | PC-only notes: webcam mocap, AI video transfer | freemocap, motionclone |
| all | everything | ~120 MB | Only when a job needs many parts, or when adding/auditing modules | |

Add one folder by hand: `git sparse-checkout add skills/shorts-studio/vendor/<name>`.
