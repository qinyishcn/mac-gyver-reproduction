#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
base="$(dirname "$PWD")/batch-v2"
test "$(basename "$PWD")" = batch-v2-completion-aware
test "$(git -C "$base/MAC-Gyver" rev-parse HEAD)" = f8fb5e3e435c42bd4a2938981fdf12a415ff0d85
test -e "$base/MAC-Gyver/mg-lab/run.sh"
test ! -e MAC-Gyver
mkdir -p logs raw_data checks provenance
cp -a "$base/MAC-Gyver" .
ln -s "$base/tools" tools
ln -s "$base/model" model
touch .batch-copy
sha256sum MAC-Gyver/cmake_targets/ran_build/build/nr-softmodem >provenance/pristine.sha
python3 scripts/proactive.py 1 0 >logs/check
python3 scripts/install.py
bash scripts/compile.sh
sha256sum MAC-Gyver/cmake_targets/ran_build/build/nr-{ue,}softmodem >provenance/compiled.sha
sha256sum config/design.json >provenance/frozen.sha
