#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
test -f .batch-copy
if test -e STOP; then unlink STOP; fi
gcc -O2 tests/math.c -lm -o tests/math
tests/math | tee logs/unit
python3 scripts/run.py smoke --ue 3
python3 tests/check.py raw_data/smoke-3-0
python3 scripts/run.py pilot | tee logs/pilot
python3 tests/preflight.py raw_data/pilot-{1,10}-0 >logs/preflight
bash scripts/formal.sh 2>&1 | tee -a logs/formal
