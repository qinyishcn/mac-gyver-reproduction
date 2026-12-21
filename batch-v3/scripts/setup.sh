#!/bin/bash
set -euo pipefail
src=$(cd "$(dirname "$0")/.." && pwd)
base=${LAB:-$HOME/AIscheduling}
dest=${RESULT_ROOT:-$base/batch-v3-replay}
[[ ! -e "$dest" && -f "$base/batch-v2/.batch-copy" ]]
test -f "$base/batch-v2/model/xs.onnx"
mkdir -p "$dest"/{raw_data,logs,experiments,configs,provenance,figures,processed_data}
cp -r "$src"/{src,tests,scripts,patches,requirements.txt} "$dest/"
cd "$dest"
cp -a "$base/batch-v2/MAC-Gyver" .
test "$(git -C MAC-Gyver rev-parse HEAD)" = f8fb5e3e435c42bd4a2938981fdf12a415ff0d85
ln -s "$base/tools" tools
ln -s "$base/batch-v2/model" model
touch .batch-copy
mkdir -p MAC-Gyver/mg-lab/assist
python3 scripts/install.py
(cd MAC-Gyver && patch --dry-run -R -p1 < ../patches/v2-hooks.patch)
echo 'cf2698d30ff05da02c70a088313bad56e5c2f401d734cb24a8390d446111936c  model/xs.onnx'|sha256sum -c -
python3 -m venv analysis
analysis/bin/pip install -r requirements.txt
echo "cd $dest"
