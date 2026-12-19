#!/bin/sh
# shorts-studio setup: run ONCE per fresh sandbox session (about 1-2 minutes). Safe to re-run.
#   bash scripts/setup.sh            core: python packages + Kokoro voice (needed for any voice-over)
#   bash scripts/setup.sh --engines  also npm-install the Node engines you plan to use (slow; pick with --only below)
#   bash scripts/setup.sh --only three3d,cartoon-shorts,motionmaxxing   npm install just those
# Then:  python3 scripts/doctor.py   (checks everything and prints the env variables each engine needs)
set -e
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
echo "[1/4] python packages"
pip install --break-system-packages -q numpy scipy soundfile soxr pillow 2>&1 | tail -1 || true
echo "[1b] music tools (notes -> instruments, no fluidsynth needed)"
pip install --break-system-packages -q librosa matplotlib 2>&1 | tail -1 || true   # listen.py (how Claude hears)
pip install --break-system-packages -q mido pretty_midi pydub audioop-lts music21 2>&1 | tail -1 || true
pip install --break-system-packages -q --no-deps tinysoundfont 2>&1 | tail -1 || true   # --no-deps: its pyaudio dependency does not build here and is not needed
echo "[2/4] Kokoro voice (offline TTS)"
pip install --break-system-packages -q kokoro-onnx 2>&1 | tail -1 || true
K="${KOKORO_DIR:-$HOME/.cache/shorts-studio/kokoro}"; mkdir -p "$K"
B=https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0
[ -s "$K/kokoro.onnx" ] || curl -fL --retry 3 -o "$K/kokoro.onnx" $B/kokoro-v1.0.int8.onnx     # 92 MB
[ -s "$K/voices.bin" ]  || curl -fL --retry 3 -o "$K/voices.bin"  $B/voices-v1.0.bin           # 28 MB
echo "[3/4] fonts: google/fonts is blocked in the sandbox; use npm fontsource instead:"
echo "      sh vendor/lemo-opuscar/tools/fonts_npm.sh <outdir> <fontsource-id>[:weight[:style]] ...   e.g. anton inter:900"
echo "[4/4] node engines"
case "$1" in
  --engines) ONLY="three3d cartoon-shorts motionmaxxing lemo-opuscar claude-animated-shorts";;
  --only) ONLY=$(echo "$2" | tr ',' ' ');;
  *) ONLY="";;
esac
for e in $ONLY; do
  for d in "$ROOT/engines/$e" "$ROOT/vendor/$e"; do
    if [ -f "$d/package.json" ]; then echo "  npm install in $d"; (cd "$d" && npm install --no-audit --no-fund --silent) || echo "  (failed: $d)"; fi
  done
done
cat <<'ENV'

Environment each engine needs (set in the same shell before running it):
  export CHROME_PATH=/usr/bin/google-chrome            # motionmaxxing, cartoon-shorts
  export CHROME_BIN=/usr/bin/google-chrome REMOTION_GL=swangle   # Remotion (claude-animated-shorts)
  export PLAYWRIGHT_CHROME=/usr/bin/google-chrome LEMO_ANGLE=swiftshader   # lemo-opuscar
  export LEMO_OLD_FFMPEG=1                             # lemo mux.sh on ffmpeg 6.x
  export KOKORO_DIR=$HOME/.cache/shorts-studio/kokoro  # voice model location (default)
ENV
echo "done. next: python3 scripts/doctor.py"
