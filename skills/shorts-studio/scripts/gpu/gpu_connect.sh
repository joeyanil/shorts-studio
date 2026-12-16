#!/bin/sh
# gpu_connect.sh : set up the Colab mailbox from what lives INSIDE shorts-studio, and say if the worker is alive.
#   export GITHUB_TOKEN='<fine-grained token, Contents read+write on the mailbox repo>'   (env only, never a file)
#   sh scripts/gpu/gpu_connect.sh      exit 0 = worker alive, 3 = not confirmed (ask Joey to run the Colab cell), 2 = no token
# The mailbox repo (name in engines/colab-bridge/config.json) is just a post box. worker.py, bridge.py and the
# docs are vendored in engines/colab-bridge/, so a Claude given ONLY the shorts-studio link has everything.
HERE=$(cd "$(dirname "$0")/../.." && pwd); CB="$HERE/engines/colab-bridge"
BR=${COLAB_BRIDGE_DIR:-/tmp/Colab-GPU}
MB=$(python3 -c "import json;print(json.load(open('$CB/config.json'))['mailbox_repo'])")
[ -n "$GITHUB_TOKEN" ] || { echo "NEED: GITHUB_TOKEN in the environment (Joey pastes it in chat; keep it in an env var only)"; exit 2; }
H="AUTHORIZATION: basic $(printf 'x-access-token:%s' "$GITHUB_TOKEN" | base64 -w0)"
if [ -d "$BR/.git" ]; then git -C "$BR" -c http.extraheader="$H" pull -q --rebase 2>&1 | tail -2
else git -c http.extraheader="$H" clone -q "https://github.com/$MB.git" "$BR" 2>&1 | tail -2; fi
[ -d "$BR/.git" ] || { echo "mailbox clone failed (read /root/.ccr/README.md for proxy notes)"; exit 1; }
# seed or refresh the mailbox with our vendored worker + bridge (so the mailbox never drifts from shorts-studio)
mkdir -p "$BR/tools" "$BR/jobs" "$BR/results" "$BR/status"
CH=0
cmp -s "$CB/worker.py" "$BR/worker.py" || { cp "$CB/worker.py" "$BR/worker.py"; CH=1; }
cmp -s "$CB/bridge.py" "$BR/tools/bridge.py" || { cp "$CB/bridge.py" "$BR/tools/bridge.py"; CH=1; }
if [ "$CH" = 1 ]; then
  git -C "$BR" add worker.py tools/bridge.py && git -C "$BR" -c user.name=claude -c user.email=noreply@anthropic.com commit -q -m "sync worker+bridge from shorts-studio" && \
  git -C "$BR" -c http.extraheader="$H" push -q origin HEAD:main 2>&1 | tail -1; echo "mailbox: worker/bridge synced from shorts-studio"; fi
cd "$BR" && python3 tools/bridge.py status
