#!/bin/sh
# gpu_connect.sh : clone/update Joey's Colab GPU bridge and say if the worker is alive.
#   export GITHUB_TOKEN='<fine-grained token with Contents read+write on joeyanil/Colab-GPU>'   (env only, never a file)
#   sh scripts/gpu/gpu_connect.sh          exit 0 = worker alive, 3 = not confirmed (ask Joey to run the Colab cell), 2 = no token
BR=${COLAB_BRIDGE_DIR:-/tmp/Colab-GPU}
[ -n "$GITHUB_TOKEN" ] || { echo "NEED: GITHUB_TOKEN in the environment (Joey pastes it in chat; keep it in an env var only)"; exit 2; }
H="AUTHORIZATION: basic $(printf 'x-access-token:%s' "$GITHUB_TOKEN" | base64 -w0)"
if [ -d "$BR/.git" ]; then git -C "$BR" -c http.extraheader="$H" pull -q --rebase 2>&1 | tail -2
else git -c http.extraheader="$H" clone -q https://github.com/joeyanil/Colab-GPU.git "$BR" 2>&1 | tail -2; fi
[ -f "$BR/tools/bridge.py" ] || { echo "bridge clone failed (read /root/.ccr/README.md for proxy notes)"; exit 1; }
cd "$BR" && python3 tools/bridge.py status
