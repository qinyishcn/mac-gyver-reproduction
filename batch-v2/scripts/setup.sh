#!/bin/bash
set -euo pipefail
# Input: the pinned and instrumented, working v1 lab. Never edit the source lab.
here=$(cd "$(dirname "$0")" && pwd)
base=${LAB:-$HOME/AIscheduling}
dest=${RESULT_ROOT:-$base/batch-v2}
[[ ! -e "$dest" ]] || { echo "Use a fresh RESULT_ROOT for setup, or resume with run_all_*.sh"; exit 1; }
test "$(git -C "$base/MAC-Gyver" rev-parse HEAD)" = f8fb5e3e435c42bd4a2938981fdf12a415ff0d85
test -f "$base/MAC-Gyver/mg-lab/run.sh"
mkdir -p "$dest"/{scripts,logs,model,raw_data,experiments}
cp "$here"/*.py "$here"/*.sh "$dest/scripts/"
cd "$dest"
cp -a "$base/MAC-Gyver" .
ln -s "$base/tools" tools
touch .batch-copy
for name in static-pf-1-80 static-auguste-1-80; do
 if ! test -f MAC-Gyver/mg-lab/scenarios/$name/gnb.yaml; then
   (cd MAC-Gyver && python3 "$here/../../scripts/scenario.py" "$name")
 fi
done
(cd MAC-Gyver; python3 ../scripts/instrument_batch.py)
python3 scripts/idle_guard.py
python3 scripts/warmup_guard.py
bash scripts/compile.sh
python3.12 -m venv venv
venv/bin/pip install --target="$dest/model/lib" onnxruntime==1.32.0 tokenizers==1.0.0 numpy==2.5.5
hf=https://huggingface.co/Snowflake/snowflake-arctic-embed-xs/resolve/d8c86521100d3556476a063fc2342036d45c106f
curl -fsSL --retry 3 "$hf/tokenizer.json" -o model/tokenizer.json..
curl -fsSL --retry 3 "$hf/onnx/model.onnx" -o model/xs.onnx
echo 'cf2698d30ff05da02c70a088313bad56e5c2f401d734cb24a8390d446111936c  model/xs.onnx' | sha256sum -c -
bash scripts/smoke.sh
