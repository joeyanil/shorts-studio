#!/bin/sh
# gpu_connect.sh : open Joey's existing Colab mailbox (repo name in engines/colab-bridge/config.json) and say if the worker is alive.
#   export GITHUB_TOKEN='<token with Contents read+write on the mailbox repo>'   (env only, never a file)
#   exit 0 = worker alive, 3 = not confirmed (ask Joey to run his "Claude integration" notebook), 2 = no token
# Read/clone only: this script changes NOTHING in Joey's Colab repo.
HERE=$(cd "$(dirname "$0")/../.." && pwd); CB="$HERE/engines/colab-bridge"
BR=${COLAB_BRIDGE_DIR:-/tmp/Colab-GPU}
MB=$(python3 -c "import json;print(json.load(open('$CB/config.json'))['mailbox_repo'])")
[ -n "$GITHUB_TOKEN" ] || { echo "NEED: GITHUB_TOKEN in the environment (Joey pastes it in chat; keep it in an env var only)"; exit 2; }
H="AUTHORIZATION: basic $(printf 'x-access-token:%s' "$GITHUB_TOKEN" | base64 -w0)"
if [ -d "$BR/.git" ]; then git -C "$BR" -c "http.extraheader=$H" pull -q --rebase 2>&1 | tail -2
else git -c "http.extraheader=$H" clone -q "https://github.com/$MB.git" "$BR" 2>&1 | tail -2; fi
[ -f "$BR/tools/bridge.py" ] || { echo "mailbox clone failed (read /root/.ccr/README.md for proxy notes)"; exit 1; }
cd "$BR" && python3 tools/bridge.py status
