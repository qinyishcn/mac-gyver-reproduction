#!/bin/bash
# Validate each new capture; retain failed attempts and retry only invalid cells.
set -eu
cd "$(dirname "$0")/.."
py=${ANALYSIS_PYTHON:-$HOME/AIscheduling/plots/bin/python}
test -x "$py"
kind=$1; item=$2; rep=$3
if [[ $kind == p ]]; then run=proactive; else run=frequency; fi
d="raw_data/$kind-$item-$rep"
for attempt in 1 2 3; do
  test ! -e "$d/PASS" || exit 0
  if test -e "$d/CAPTURED" || python3 "scripts/$run.py" "$item" "$rep"; then
    if "$py" - "$kind" "$d" <<'PY'
import sys
sys.path.insert(0,'scripts')
from pathlib import Path
from pro_stats import analyze
from freq_stats import freq
p=Path(sys.argv[2])
(analyze if sys.argv[1]=='p' else freq)(p)
assert (p/'PASS').is_file()
PY
    then exit 0; fi
  fi
  echo "check failed $kind-$item-$rep attempt $attempt"
  if test -d "$d" && test ! -f "$d/PASS"; then
    mv "$d" "raw_data/failed-$kind-$item-$rep-$(date +%s)"
  fi
done
exit 1
