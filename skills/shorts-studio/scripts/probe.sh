#!/bin/sh
# probe.sh [name ...]   TEST FIRST. Tiny, cheap checks (each a few seconds, tiny output, no video renders).
# Run this BEFORE ever saying "that won't work in the sandbox". Names: tools net chrome python node kokoro three3d  (none = all quick ones)
# Output is one line per check: ok / FAIL / skip. Safe to run any time.
ok(){ echo "ok    $1"; }; bad(){ echo "FAIL  $1  $2"; }; skip(){ echo "skip  $1  $2"; }
want(){ [ -z "$LIST" ] && return 0; case " $LIST " in *" $1 "*) return 0;; esac; return 1; }
LIST="$*"
if want tools; then
  for t in ffmpeg ffprobe node npm python3 git curl; do command -v $t >/dev/null && ok "$t $($t --version 2>&1 | head -1 | cut -c1-40)" || bad "$t" "missing"; done
  ffmpeg -hide_banner -filters 2>/dev/null | grep -q " drawtext " && ok "ffmpeg drawtext" || bad "ffmpeg drawtext" "no text filter"
  ffmpeg -hide_banner -filters 2>/dev/null | grep -q " subtitles " && ok "ffmpeg subtitles(libass)" || bad "ffmpeg subtitles" "no libass"
  ffmpeg -hide_banner -filters 2>/dev/null | grep -q " loudnorm " && ok "ffmpeg loudnorm" || bad "ffmpeg loudnorm" "missing"
fi
if want net; then
  for u in github.com registry.npmjs.org pypi.org crates.io huggingface.co; do
    c=$(curl -s -o /dev/null -m 8 -w '%{http_code}' https://$u 2>/dev/null); case "$c" in 2*|3*|4*) [ "$c" = 403 ] && bad "net $u" "blocked (403)" || ok "net $u ($c)";; *) bad "net $u" "no answer";; esac; done
fi
if want chrome; then
  C="${CHROME_PATH:-$(command -v google-chrome chromium chromium-browser 2>/dev/null | head -1)}"
  if [ -n "$C" ]; then timeout 40 "$C" --headless=new --no-sandbox --disable-gpu --dump-dom 'data:text/html,<p id=a>hi</p>' 2>/dev/null | grep -q 'id="a"' && ok "chrome headless ($C)" || bad "chrome headless" "did not start"; else bad "chrome" "not found (set CHROME_PATH)"; fi
fi
if want python; then
  for m in numpy PIL scipy soundfile cv2 onnxruntime kokoro_onnx; do python3 -c "import $m" 2>/dev/null && ok "py $m" || skip "py $m" "not installed: sh scripts/setup.sh"; done
fi
if want node; then
  node -e "console.log(process.version)" >/dev/null 2>&1 && ok "node runs" || bad node "does not run"
  npm view left-pad version >/dev/null 2>&1 && ok "npm registry reachable" || bad "npm registry" "unreachable"
fi
if want kokoro; then
  K="$HOME/.cache/shorts-studio/kokoro"
  [ -s "$K/kokoro.onnx" ] && [ -s "$K/voices.bin" ] && ok "kokoro model files" || skip "kokoro model files" "run: sh scripts/setup.sh --only kokoro"
fi
if want three3d; then
  R="$(cd "$(dirname "$0")/.." && pwd)/engines/three3d/engine"
  [ -f "$R/render_farm.cjs" ] && ok "three3d engine files present" || skip three3d "not cloned: sh scripts/get_repo.sh three3d"
  [ -d "$R/node_modules/three" ] && ok "three3d node_modules installed" || skip "three3d node_modules" "run: cd $R && npm ci"
fi
if want resources; then
  C=$(nproc 2>/dev/null || echo ?); M=$(awk '/MemTotal/{printf "%.1f",$2/1048576}' /proc/meminfo 2>/dev/null); F=$(awk '/MemAvailable/{printf "%.1f",$2/1048576}' /proc/meminfo 2>/dev/null)
  echo "info  sandbox: $C CPU(s), ${M:-?} GB RAM (${F:-?} GB free). Small and it varies per session: heavy generation (video render/encode, Remotion, Blender, AI models, big audio) goes to Colab, see docs/GPU.md section 0b."
fi
echo "probe done. Rule: if a check says ok, the tool WORKS here. If FAIL, read the cause above, try ONE fix, then tell Joey exactly what failed."
