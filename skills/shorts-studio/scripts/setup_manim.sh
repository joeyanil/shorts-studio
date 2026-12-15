#!/bin/sh
# setup_manim.sh   installs Manim Community (3Blue1Brown-style maths animation) in its own private environment.
# Why this way: pip cannot build manim here (no cairo/pango headers, no wheels for Python 3.13). conda-forge is reachable and has ready-made packages, so we use micromamba from there.
# After install:   export PATH=$HOME/.cache/shorts-studio/mm/root/envs/manim/bin:$PATH   then   manim -ql -s --resolution 270,480 scene.py SceneName
# Notes: Text() works (Pango). MathTex/LaTeX does NOT (no TeX installed): use Text() or Unicode maths instead, or add `texlive-core` to the environment (large).
set -e
R="${SHORTS_MM:-$HOME/.cache/shorts-studio/mm}"; mkdir -p "$R"; cd "$R"
if [ ! -x bin/micromamba ]; then
  V=$(python3 - <<'PY'
import json,urllib.request
d=json.load(urllib.request.urlopen("https://conda.anaconda.org/conda-forge/linux-64/current_repodata.json",timeout=90))
print(sorted(k for k in list(d["packages"])+list(d["packages.conda"]) if k.startswith("micromamba-"))[-1])
PY
)
  curl -fsSL -o mm.pkg "https://conda.anaconda.org/conda-forge/linux-64/$V"
  case "$V" in *.conda) python3 -c "import zipfile,sys;zipfile.ZipFile('mm.pkg').extractall('x')"; tar --zstd -xf x/pkg-*.tar.zst bin/micromamba;; *) tar xjf mm.pkg bin/micromamba;; esac
fi
export MAMBA_ROOT_PREFIX="$R/root"
[ -x "$R/root/envs/manim/bin/manim" ] || ./bin/micromamba create -y -q -n manim -c conda-forge python=3.12 manim ffmpeg
echo "manim ready. export PATH=$R/root/envs/manim/bin:\$PATH"
