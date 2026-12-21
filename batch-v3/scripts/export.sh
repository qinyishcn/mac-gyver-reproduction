#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
test -f .batch-copy
dest=${1:?Fresh report checkout batch-v3 path required}
mkdir -p "$dest"/{scripts,experiments,logs,raw_data}
cp -r configs processed_data figures reports src patches provenance tests "$dest"
cp README.md METHODS.md CHANGELOG.md RESULTS.md requirements.txt "$dest"
cp scripts/*.py scripts/*.sh "$dest/scripts"
cp logs/validation.txt "$dest/logs"
cp raw_data/README.md "$dest/raw_data"
for path in experiments/{ai,xr,base,sweep,ablate,extra,stress}-*;do
 cp -r "$path" "$dest/experiments"
done
cd "$dest"
find . -type f ! -name SHA256SUMS ! -path '*/__pycache__/*' -print0 | LC_ALL=C sort -z | xargs -0 sha256sum > SHA256SUMS
sha256sum --quiet -c SHA256SUMS
