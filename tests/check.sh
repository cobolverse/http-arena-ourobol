#!/usr/bin/env bash
# Build an image from a Dockerfile, run it on port 8080, check it against every
# hackathon rule, and record its answers to the same requests.
#   tests/check.sh <dockerfile> <tag> <answers-file>
set -euo pipefail
dockerfile=$1 tag=$2 out=$3
here=$(cd "$(dirname "$0")" && pwd)
docker build -f "$dockerfile" -t "$tag" .
# run as the HttpArena bench host does (scripts/lib/framework.sh), which lets
# the pot use io_uring
docker rm -f pot-under-test >/dev/null 2>&1 || true
docker run -d --name pot-under-test --network host \
  --security-opt seccomp=unconfined --ulimit memlock=-1:-1 "$tag"
for _ in $(seq 1 100); do
  if python3 -c 'import socket; socket.create_connection(("127.0.0.1", 8080), timeout=1)' 2>/dev/null; then break; fi
  sleep 0.2
done
status=0
python3 "$here/htcpcp.py" validate --port 8080 --seed 2026 || status=1
python3 "$here/record.py" --port 8080 > "$out" || status=1
python3 "$here/edge.py" 8080 > "$out.edge" || status=1
docker logs pot-under-test 2>&1 | tail -20
docker rm -f pot-under-test >/dev/null
exit $status
