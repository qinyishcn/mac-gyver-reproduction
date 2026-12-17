#!/bin/bash
source "$(dirname "$0")/env.sh"
name=${1:-static-pf-1-80}
mode=${2:-udp}
if docker ps -aq --filter label=com.docker.compose.project=mgexp | grep -q .; then
  echo "mgexp already exists. Stop it first." >&2; exit 1
fi
trap 'bash "$S/stop.sh"' EXIT
bash "$S/start.sh" "$name"
bash "$S/measure.sh" "$name" "$mode"
