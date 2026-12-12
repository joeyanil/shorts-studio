#!/bin/sh
# get_repo.sh: fetch ONLY what you need from the shorts-studio repo (the full repo is ~120 MB, the core is ~1 MB).
#   sh get_repo.sh                      core only (router, modules, scripts, library, catalog, docs, projects)
#   sh get_repo.sh three3d sound        core + the 3D engine + sound lab and sound effects
#   sh get_repo.sh all                  everything (only when you really need every vendor repo)
# Run it again with more profiles to ADD parts to an existing copy (it also pulls the latest commit).
# Folder: $SHORTS_DIR (default $HOME/shorts-studio). Private repo: export GH_TOKEN=<key Joey gives> first (never written to disk).
# Profiles (what each adds):  see docs/GUIDE.md section 3. Names:
#   three3d      engines/three3d                      (3D character engine, props, rig, sample films)   ~10 MB
#   sound        engines/soundlab + assets/sfx        (voice, music, sfx, mixer, analyzer, sound files)  ~12 MB
#   cartoon      vendor/cartoon-shorts vendor/claude-animation-base vendor/claude-animated-shorts vendor/claude-3d-animated-shorts vendor/style-short
#   motion       vendor/hyperframes vendor/motionmaxxing vendor/onetake vendor/js-canvas-animation vendor/barty-motion-graphics vendor/motion-graphics-pdf vendor/motionvideo
#   lemo         vendor/lemo-opuscar                  (99 film styles + sampler; 37 MB)
#   scenario     vendor/scenario-skills               (kinetic type, lyric video, loops, text cards, colour grade)
#   edit         vendor/ffmpeg-skill vendor/ghost-editor vendor/claude-shorts vendor/reverse-video
#   fx           vendor/sakuga-vfx vendor/pixelfx vendor/theatre-reference vendor/friction-reference vendor/lottie-motion-design vendor/ff-tracking
#   packs        vendor/iart-motion-skills            (14 craft packs: retention, chat story, explainers, ads)
#   mocap        vendor/freemocap-reference vendor/motionclone-reference vendor/motionframe
set -e
URL=https://github.com/joeyanil/shorts-studio.git
DEST="${SHORTS_DIR:-$HOME/shorts-studio}"
S=skills/shorts-studio
CORE="catalog docs projects $S/modules $S/scripts $S/library"
DIRS="$CORE"
for p in "$@"; do
  case "$p" in
    core) ;;
    three3d)  DIRS="$DIRS $S/engines/three3d";;
    sound)    DIRS="$DIRS $S/engines/soundlab $S/assets";;
    cartoon)  DIRS="$DIRS $S/vendor/cartoon-shorts $S/vendor/claude-animation-base $S/vendor/claude-animated-shorts $S/vendor/claude-3d-animated-shorts $S/vendor/style-short";;
    motion)   DIRS="$DIRS $S/vendor/hyperframes $S/vendor/motionmaxxing $S/vendor/onetake $S/vendor/js-canvas-animation $S/vendor/barty-motion-graphics $S/vendor/motion-graphics-pdf $S/vendor/motionvideo";;
    lemo)     DIRS="$DIRS $S/vendor/lemo-opuscar";;
    scenario) DIRS="$DIRS $S/vendor/scenario-skills";;
    edit)     DIRS="$DIRS $S/vendor/ffmpeg-skill $S/vendor/ghost-editor $S/vendor/claude-shorts $S/vendor/reverse-video";;
    fx)       DIRS="$DIRS $S/vendor/sakuga-vfx $S/vendor/pixelfx $S/vendor/theatre-reference $S/vendor/friction-reference $S/vendor/lottie-motion-design $S/vendor/ff-tracking";;
    packs)    DIRS="$DIRS $S/vendor/iart-motion-skills";;
    mocap)    DIRS="$DIRS $S/vendor/freemocap-reference $S/vendor/motionclone-reference $S/vendor/motionframe";;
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
