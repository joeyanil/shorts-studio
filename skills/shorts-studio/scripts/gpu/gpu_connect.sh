#!/bin/sh
# gpu_connect.sh : open the GPU mailbox (the gpu-mailbox branch of shorts-studio itself; created on first use) and say if the worker is alive.
#   export GITHUB_TOKEN='<token with Contents read+write on shorts-studio>'   (env var only, never a file)
#   gpu_connect.sh [--need gpu|cpu]   --need gpu: the next job needs a T4;  --need cpu: it only needs RAM/CPU (works on either runtime)
#   exit 0 = worker alive (and right runtime), 3 = not confirmed (ask Joey to run the notebook), 4 = alive but CPU-only while a GPU is needed (ask Joey to restart with the GPU runtime), 2 = no token
HERE=$(cd "$(dirname "$0")/../.." && pwd)
export MAILBOX_DIR=${COLAB_BRIDGE_DIR:-${MAILBOX_DIR:-/tmp/gpu-mailbox}}
exec python3 "$HERE/engines/colab-bridge/bridge.py" status "$@"
