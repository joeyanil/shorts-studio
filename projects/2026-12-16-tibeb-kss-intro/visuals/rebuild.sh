#!/bin/sh
# run from this folder, after skills/shorts-studio/scripts/setup.sh
set -e
npm install --silent
python3 voice.py
python3 build.py
SL=../../../skills/shorts-studio/engines/soundlab/soundlab.py
python3 $SL music --style upbeat --length 15 --voice-room --end hit --out music.wav
for n in swoosh_up pop ding boom; do python3 $SL sfx $n --out $n.wav; done
python3 mix.py
python3 mkjob.py   # writes tibeb_render.py
echo "GPU: submit tibeb_render.py with Colab-GPU/tools/bridge.py   |   here: LOCAL=1 python3 tibeb_render.py"
