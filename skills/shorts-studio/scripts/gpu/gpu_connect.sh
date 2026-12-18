#!/bin/sh
# gpu_connect.sh : open the GPU mailbox (the gpu-mailbox branch of shorts-studio itself; created on first use) and say if the worker is alive.
#   export GITHUB_TOKEN='<token with Contents read+write on shorts-studio>'   (env var only, never a file)
#   exit 0 = worker alive, 3 = not confirmed (ask Joey: "Please run the Colab notebook now"), 2 = no token
HERE=$(cd "$(dirname "$0")/../.." && pwd)
export MAILBOX_DIR=${COLAB_BRIDGE_DIR:-${MAILBOX_DIR:-/tmp/gpu-mailbox}}
exec python3 "$HERE/engines/colab-bridge/bridge.py" status
