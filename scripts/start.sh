#!/bin/bash
source "$(dirname "$0")/env.sh"
cd "$R"
scenario=${1:-static-pf-1-80}
if [[ -n $(docker ps -aq --filter label=com.docker.compose.project=mgexp) ]]; then
  echo "mgexp already exists. Stop it first." >&2
  exit 1
fi
python3 "$S/scenario.py" "$scenario"
"$E/run.sh" up "$scenario"
