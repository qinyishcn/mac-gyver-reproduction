#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
for n in 1 10;do test -f raw_data/pilot-$n-0/PASS;done
sha256sum --check provenance/frozen.sha
sha256sum --check provenance/compiled.sha
python3 -u scripts/run.py formal
test "$(find raw_data/formal-* -name PASS |wc -l)" -eq 30
if [[ -f analysis/all.sh ]];then bash analysis/all.sh;fi
