#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
gcc -Wall tests/test.c -lm -o logs/test
logs/test
for n in 1 5;do python3 scripts/run.py smoke "$n" 0;done
