#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
py="$HOME/AIscheduling/plots/bin/python"
for d in raw_data/formal-*; do
 test -f "$d/PASS"
 out="processed_data/runs/$(basename "$d")/summary.csv"
 if ! test "$out" -nt analysis/parse.py || [[ $(wc -l < "$out") != 13 ]];then "$py" analysis/parse.py "$d";fi
done
"$py" analysis/aggregate.py
"$py" analysis/plot.py
"$py" analysis/audit.py
"$py" analysis/harq_audit.py
"$py" analysis/tables.py
