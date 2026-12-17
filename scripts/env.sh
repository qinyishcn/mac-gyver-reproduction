set -euo pipefail
S=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
L=${LAB:-$HOME/AIscheduling}
R=$L/MAC-Gyver
E=$R/mg-lab
export MACEMU_RESULTS_DIR=${RESULTS:-$L/results}
if test -x "$L/tools/cli-plugins/docker-compose"; then export DOCKER_CONFIG="$L/tools"; fi
mkdir -p "$MACEMU_RESULTS_DIR"
