#!/bin/sh
# get_repo.sh: fetch ONLY what you need from the shorts-studio repo (the full repo is ~120 MB, the core is ~1 MB).
#   sh get_repo.sh                      core only (router, modules, scripts, library, catalog, docs, projects, gallery pictures; MY-SKILLS.md is a root file)
#   sh get_repo.sh three3d sound        core + the 3D engine + sound lab and sound effects
#   sh get_repo.sh all                  everything (only when you really need every vendor repo)
# Run it again with more profiles to ADD parts to an existing copy (it also pulls the latest commit).
# Folder: $SHORTS_DIR (default $HOME/shorts-studio). Private repo: export GH_TOKEN=<key Joey gives> first (never written to disk).
# Profiles (what each adds):  see docs/GUIDE.md section 3. Names:
#   three3d      engines/three3d                      (3D character engine, props, rig, sample films)   ~10 MB
#   sound        engines/soundlab + assets/sfx        (voice, music, sfx, mixer, analyzer, sound files)  ~12 MB
#   cartoon      vendor/cartoon-shorts vendor/claude-animation-base vendor/claude-animated-shorts vendor/claude-3d-animated-shorts vendor/style-short
#   motion       vendor/animate vendor/openmotion vendor/hyperframes vendor/motionmaxxing vendor/onetake vendor/js-canvas-animation vendor/barty-motion-graphics vendor/motion-graphics-pdf vendor/motionvideo
#   lemo         vendor/lemo-opuscar                  (99 film styles + sampler; 37 MB)
#   scenario     vendor/scenario-skills               (kinetic type, lyric video, loops, text cards, colour grade)
#   edit         vendor/ffmpeg-skill vendor/ghost-editor vendor/claude-shorts vendor/reverse-video
#   fx           vendor/sakuga-vfx vendor/pixelfx vendor/theatre-reference vendor/friction-reference vendor/lottie-motion-design vendor/ff-tracking
#   packs        vendor/iart-motion-skills            (14 craft packs: retention, chat story, explainers, ads)
#   draw         anidoodle, huashu-art-motion, claude-drawing-skill, handdraw, line-art, khan-explainer, motion-skill, JS animation (9 hand-drawn / painted looks)
#   pixel        pixel-art-studio, codixel, pixel-art-engine-skill, aseprite-plugin
#   math         manim-community, manim-skill, manim-3b1b (maths/diagram animation; run sh scripts/setup_manim.sh to install the engine)
#   music        claude-ai-music-skills, music-gen-skill, claude-skills-base, music-skills, lyric/music-video kits (use with sound)
#   creative     viral-content-skills, social-media-skills, screenwriting-skills, viral decomposer/forge, youtube marketing, make-the-film, anthropic creative skills, video-agent-skills
#   explainer    papercut, paper-reel, explainroo, faceless-shorts, stickman x3, lumreels, vibe-motion, mort1d, bang-motion, remotion-skills, subtle, lottie
#   qa           reelbench-skills, video-shot-analysis
#   mocap        vendor/freemocap-reference vendor/motionclone-reference vendor/motionframe
set -e
URL=https://github.com/joeyanil/shorts-studio.git
DEST="${SHORTS_DIR:-$HOME/shorts-studio}"
S=skills/shorts-studio
CORE="catalog docs projects gallery $S/modules $S/scripts $S/library"
DIRS="$CORE"
for p in "$@"; do
  case "$p" in
    core) ;;
    three3d)  DIRS="$DIRS $S/engines/three3d";;
    sound)    DIRS="$DIRS $S/engines/soundlab $S/assets";;
    cartoon)  DIRS="$DIRS $S/vendor/cartoon-shorts $S/vendor/claude-animation-base $S/vendor/claude-animated-shorts $S/vendor/claude-3d-animated-shorts $S/vendor/style-short";;
    motion)   DIRS="$DIRS $S/vendor/animate $S/vendor/openmotion $S/vendor/hyperframes $S/vendor/motionmaxxing $S/vendor/onetake $S/vendor/js-canvas-animation $S/vendor/barty-motion-graphics $S/vendor/motion-graphics-pdf $S/vendor/motionvideo";;
    lemo)     DIRS="$DIRS $S/vendor/lemo-opuscar";;
    scenario) DIRS="$DIRS $S/vendor/scenario-skills";;
    edit)     DIRS="$DIRS $S/vendor/ffmpeg-skill $S/vendor/ghost-editor $S/vendor/claude-shorts $S/vendor/reverse-video";;
    fx)       DIRS="$DIRS $S/vendor/sakuga-vfx $S/vendor/pixelfx $S/vendor/theatre-reference $S/vendor/friction-reference $S/vendor/lottie-motion-design $S/vendor/ff-tracking";;
    packs)    DIRS="$DIRS $S/vendor/iart-motion-skills";;
    mocap)    DIRS="$DIRS $S/vendor/freemocap-reference $S/vendor/motionclone-reference $S/vendor/motionframe";;
    draw)     DIRS="$DIRS $S/vendor/anidoodle $S/vendor/huashu-art-motion $S/vendor/claude-drawing-skill $S/vendor/handdraw-skill $S/vendor/line-art-animation $S/vendor/khan-explainer $S/vendor/motion-skill $S/vendor/javascript-animation-skills $S/vendor/artemnovitckii-claude-animation-skills $S/vendor/buildwithhanif-claude-animation-skill";;
    pixel)    DIRS="$DIRS $S/vendor/pixel-art-studio $S/vendor/codixel $S/vendor/pixel-art-engine-skill $S/vendor/aseprite-plugin";;
    math)     DIRS="$DIRS $S/vendor/manim-community $S/vendor/manim-skill $S/vendor/manim-3b1b";;
    music)    DIRS="$DIRS $S/vendor/claude-ai-music-skills $S/vendor/music-gen-skill $S/vendor/claude-skills-base $S/vendor/music-skills $S/vendor/lyric-mv-kit $S/vendor/dancing-notes $S/vendor/paint-mv-skills $S/vendor/vocaloid-style-mv-pipeline $S/vendor/claude-mv-skill $S/vendor/pdoomvideo $S/vendor/wish-motion-skills";;
    creative) DIRS="$DIRS $S/vendor/viral-content-skills $S/vendor/social-media-skills $S/vendor/screenwriting-skills $S/vendor/laoxu-video-script $S/vendor/viral-video-decomposer $S/vendor/viralforge $S/vendor/youtube-marketing-skills $S/vendor/make-the-film $S/vendor/anthropic-creative-skills $S/vendor/awesome-claude-video-skills $S/vendor/video-agent-skills $S/vendor/hypit";;
    explainer)DIRS="$DIRS $S/vendor/papercut-explainer $S/vendor/paper-reel $S/vendor/explainroo $S/vendor/claude-faceless-shorts-creator $S/vendor/stickman-video-director $S/vendor/stickman-skill $S/vendor/stick-figure-shorts $S/vendor/lumreels $S/vendor/vibe-motion-skills $S/vendor/mort1d-motion-graphics-skills $S/vendor/bang-motion $S/vendor/remotion-skills $S/vendor/code-video-showcase $S/vendor/motion-graphics-skill $S/vendor/subtle $S/vendor/diffusionstudio-lottie";;
    qa)       DIRS="$DIRS $S/vendor/reelbench-skills $S/vendor/video-shot-analysis-feishu";;
    all)      DIRS="ALL";;
    *) echo "unknown profile: $p (see the header of this script)"; exit 1;;
  esac
done
GIT=git
if [ -n "$GH_TOKEN" ]; then   # token used only through environment variables, never written to disk
  export GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=http.extraHeader GIT_CONFIG_VALUE_0="Authorization: Basic $(printf 'x-access-token:%s' "$GH_TOKEN" | base64 -w0)"
fi
if [ -d "$DEST/.git" ]; then
  cd "$DEST"; $GIT pull -q --ff-only origin main || echo "(could not update: continuing with the copy on disk)"
else
  $GIT clone -q --filter=blob:none --depth 1 --sparse "$URL" "$DEST" || { echo "clone failed. The repo is private: export GH_TOKEN=<key Joey gives> and run again (or ask Joey for a key)."; exit 1; }
  cd "$DEST"
fi
git config user.name  >/dev/null 2>&1 || git config user.name  "Joey"
git config user.email >/dev/null 2>&1 || git config user.email "joeyanil@users.noreply.github.com"
if [ "$DIRS" = "ALL" ]; then git sparse-checkout disable; else git sparse-checkout add $DIRS 2>&1 | tail -1; fi
$GIT checkout -q 2>&1 | tail -1 || true
echo "ready: $DEST  ($(du -sh --exclude=.git . | cut -f1))   profiles: core $*"
echo "next: cat $DEST/CLAUDE.md ; read $DEST/$S/SKILL.md"
