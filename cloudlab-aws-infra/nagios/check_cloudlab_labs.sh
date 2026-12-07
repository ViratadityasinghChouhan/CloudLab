#!/usr/bin/env bash
# Custom Nagios Plugin for CloudLab: verifies Flask HTTP, Docker daemon, and active student lab container count.
set -euo pipefail

PORT="${1:-5050}"
MAX_LABS="${2:-20}"

if ! curl -fsS --max-time 3 "http://127.0.0.1:${PORT}/" >/dev/null 2>&1; then
  echo "CRITICAL - CloudLab Flask server is unreachable on port ${PORT}"
  exit 2
fi

if ! docker info >/dev/null 2>&1; then
  echo "CRITICAL - Docker daemon is unreachable for student practical labs"
  exit 2
fi

ACTIVE_LABS=$(docker ps -q --filter "name=cloudlab-" | wc -l | tr -d ' ')
if [ "${ACTIVE_LABS}" -ge "${MAX_LABS}" ]; then
  echo "WARNING - High active student lab container count: ${ACTIVE_LABS}/${MAX_LABS} | active_labs=${ACTIVE_LABS};${MAX_LABS};$((MAX_LABS + 10));0"
  exit 1
fi

echo "OK - CloudLab HTTP:${PORT} UP, Docker UP, active_labs=${ACTIVE_LABS} | active_labs=${ACTIVE_LABS};${MAX_LABS};$((MAX_LABS + 10));0"
exit 0
