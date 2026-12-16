#!/bin/sh
# gpu_connect.sh : open the Colab mailbox and say if the worker is alive.
#   export GITHUB_TOKEN='<fine-grained token, Contents read+write on shorts-studio>'   (env only, never a file)
#   sh scripts/gpu/gpu_connect.sh      exit 0 = worker alive, 3 = not confirmed (ask Joey to run the Colab cell), 2 = no token
# ONE repo: the mailbox is the gpu-mailbox BRANCH of shorts-studio itself (engines/colab-bridge/config.json).
# worker.py + bridge.py live on main in engines/colab-bridge/ and are copied onto that branch here.
HERE=$(cd "$(dirname "$0")/../.." && pwd); CB="$HERE/engines/colab-bridge"
BR=${COLAB_BRIDGE_DIR:-/tmp/gpu-mailbox}
MB=$(python3 -c "import json;print(json.load(open('$CB/config.json'))['mailbox_repo'])")
BRANCH=$(python3 -c "import json;print(json.load(open('$CB/config.json'))['branch'])")
URL=${MAILBOX_URL:-https://github.com/$MB.git}
export MAILBOX_BRANCH=$BRANCH
[ -n "$GITHUB_TOKEN" ] || [ -n "$MAILBOX_URL" ] || { echo "NEED: GITHUB_TOKEN in the environment (Joey pastes it in chat; keep it in an env var only)"; exit 2; }
H="AUTHORIZATION: basic $(printf 'x-access-token:%s' "${GITHUB_TOKEN:-none}" | base64 -w0)"
G() { git -c "http.extraheader=$H" "$@"; }
if [ -d "$BR/.git" ]; then G -C "$BR" pull -q --rebase origin "$BRANCH" 2>&1 | tail -2
elif G ls-remote --exit-code --heads "$URL" "$BRANCH" >/dev/null 2>&1; then
  G clone -q --depth 1 --single-branch --branch "$BRANCH" "$URL" "$BR" 2>&1 | tail -2
else
  echo "mailbox branch '$BRANCH' does not exist yet: creating it (orphan branch, nothing from main is copied)"
  rm -rf "$BR"; mkdir -p "$BR"; git -C "$BR" init -q -b "$BRANCH"; git -C "$BR" remote add origin "$URL"
  mkdir -p "$BR/jobs" "$BR/results" "$BR/status" "$BR/tools"; : > "$BR/jobs/.keep"; : > "$BR/results/.keep"
  printf '# gpu-mailbox\nPost box for the Colab T4 worker. Disposable. Logic lives on main in engines/colab-bridge/.\n' > "$BR/README.md"
  cp "$CB/worker.py" "$BR/worker.py"; cp "$CB/bridge.py" "$BR/tools/bridge.py"
  git -C "$BR" add -A && git -C "$BR" -c user.name=claude -c user.email=noreply@anthropic.com commit -q -m "gpu-mailbox: create"
  G -C "$BR" push -q origin "$BRANCH" 2>&1 | tail -2
fi
[ -d "$BR/.git" ] || { echo "mailbox clone failed (read /root/.ccr/README.md for proxy notes)"; exit 1; }
git -C "$BR" config user.name claude; git -C "$BR" config user.email noreply@anthropic.com
mkdir -p "$BR/tools" "$BR/jobs" "$BR/results" "$BR/status"
CH=0
cmp -s "$CB/worker.py" "$BR/worker.py" || { cp "$CB/worker.py" "$BR/worker.py"; CH=1; }
cmp -s "$CB/bridge.py" "$BR/tools/bridge.py" || { cp "$CB/bridge.py" "$BR/tools/bridge.py"; CH=1; }
if [ "$CH" = 1 ]; then
  git -C "$BR" add worker.py tools/bridge.py && git -C "$BR" commit -q -m "sync worker+bridge from shorts-studio main" && G -C "$BR" push -q origin "HEAD:$BRANCH" 2>&1 | tail -1
  echo "mailbox: worker/bridge synced from shorts-studio (if the Colab cell is already running, it keeps the OLD worker until Joey re-runs the cell)"; fi
cd "$BR" && python3 tools/bridge.py status
