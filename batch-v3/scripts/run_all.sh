#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
for n in 1 5;do python3 scripts/run.py smoke "$n" 0;done
for r in {0..4};do python3 scripts/run.py steady 8 "$r";done
python3 scripts/capacity.py
python3 scripts/matrix_runner.py
