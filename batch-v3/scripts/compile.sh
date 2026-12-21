#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
test -f .batch-copy
cp src/*.h MAC-Gyver/openair2/LAYER2/NR_MAC_gNB/
docker run --rm -v "$PWD/MAC-Gyver:/oai-ran" -w /oai-ran/cmake_targets/ran_build/build mg-local:ran ninja -j8 nr-softmodem nr-uesoftmodem >logs/ninja.log 2>&1
