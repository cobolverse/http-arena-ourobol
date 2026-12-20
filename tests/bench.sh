#!/usr/bin/env bash
# A rough speed check on the CI runner: wrk against one image for 10 seconds.
# The runner shares its few CPUs with wrk, so compare pots run here with each
# other, not with the hackathon's bench host.
#   tests/bench.sh <tag> <label>
set -euo pipefail
tag=$1 label=$2
here=$(cd "$(dirname "$0")" && pwd)
docker rm -f pot-bench >/dev/null 2>&1 || true
# run as the HttpArena bench host does (scripts/lib/framework.sh)
docker run -d --name pot-bench --network host \
  --security-opt seccomp=unconfined --ulimit memlock=-1:-1 "$tag" >/dev/null
for _ in $(seq 1 100); do
  if python3 -c 'import socket; socket.create_connection(("127.0.0.1", 8080), timeout=1)' 2>/dev/null; then break; fi
  sleep 0.2
done
wrk -t2 -c256 -d3s -s "$here/bench.lua" http://127.0.0.1:8080/ >/dev/null
rps=$(wrk -t2 -c256 -d10s -s "$here/bench.lua" http://127.0.0.1:8080/ | awk '/Requests\/sec/ {print $2}')
docker rm -f pot-bench >/dev/null
echo "$label: $rps requests/s"
echo "| $label | $rps |" >> "${GITHUB_STEP_SUMMARY:-/dev/null}"
