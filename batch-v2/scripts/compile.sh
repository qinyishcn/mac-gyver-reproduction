#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
test -f .batch-copy
docker run --rm -v "$PWD/MAC-Gyver:/oai-ran" -w /oai-ran/cmake_targets/ran_build/build mg-local:ran ninja -j8 nr-softmodem nr-uesoftmodem >logs/ninja.log 2>&1
