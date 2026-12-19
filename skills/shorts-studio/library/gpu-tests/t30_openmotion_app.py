# TEST t30_openmotion_app (OPTIONAL, CPU runtime is enough): can the OpenMotion app start headless inside Colab?
# If this fails, nothing is lost: we use its skills and templates as knowledge and render with HyperFrames.
from gputest_helpers import *
sh("node -v && (node -e \"process.exit(+process.versions.node.split('.')[0] < 22)\" || (curl -fsSL https://deb.nodesource.com/setup_22.x | bash - >/dev/null 2>&1 && apt-get install -y -qq nodejs >/dev/null 2>&1); node -v)")
sh("rm -rf /tmp/om && git clone -q --depth 1 https://github.com/nexu-io/openmotion.git /tmp/om && cd /tmp/om && du -sm . && (timeout 600 npm ci --ignore-scripts --no-audit --no-fund 2>&1 | tail -3)")
sh("cd /tmp/om && node packages/motion-package/cli.mjs check packages/motion-package/examples/product-story | head -5")
sh("cd /tmp/om && (timeout 90 node --experimental-strip-types src/entrypoints/api.ts > /tmp/om_api.log 2>&1 & sleep 25; tail -12 /tmp/om_api.log; curl -s -m 5 localhost:8787/health || curl -s -m 5 localhost:3000/health || echo 'no health answer')")
