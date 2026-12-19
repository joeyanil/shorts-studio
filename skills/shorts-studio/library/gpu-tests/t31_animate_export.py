# TEST t31_animate_export (CPU runtime is enough): does the `animate` skill export a real MP4 on Colab? (pixel demo piece)
from gputest_helpers import *
sh("rm -rf /tmp/an && git clone -q --depth 1 https://github.com/cth9191/animate.git /tmp/an && cd /tmp/an/plugins/animate/skills/animate && npm i playwright --silent 2>&1 | tail -1; npx playwright install --with-deps chromium 2>&1 | tail -1")
sh("cd /tmp/an/plugins/animate/skills/animate && node tools/build.mjs styles/pixel/demo && node tools/export.mjs styles/pixel/demo --share 2>&1 | tail -8")
sh("find /tmp/an -name 'final*.mp4' -o -name 'share.mp4' | head -3 | xargs -I{} sh -c 'ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate:format=duration -of csv=p=0 {}; cp {} %s/' " % OUT)
