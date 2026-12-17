#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
for rep in ${REPS:-0 1 2 3 4}; do
 for n in ${UES:-1 10 3 5 7 9}; do
  test ! -f "raw_data/p-$n-$rep/PASS" || continue
  echo "$(date -Iseconds) $n $rep"
  bash scripts/run_checked.sh p "$n" "$rep" || echo "FAILED $n $rep"
  test ! -e pause-pro || exit 0
 done
done
