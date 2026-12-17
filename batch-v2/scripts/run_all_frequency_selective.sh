#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
for rep in ${REPS:-0 1 2 3 4}; do
 for p in ${PROFILES:-v0 paper96 mix16 levy v1 v5 mix8 mix24 v2 paper110}; do
  if test -f "raw_data/f-$p-$rep/PASS"; then continue; fi
  echo "$(date -Iseconds) $p $rep"
  bash scripts/run_checked.sh f "$p" "$rep" || echo "FAILED $p $rep"
  if test -e pause-freq; then exit; fi
 done
done
