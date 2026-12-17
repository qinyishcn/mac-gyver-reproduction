#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
public=${1:?path to batch-v2 in the public report checkout}
py=${ANALYSIS_PYTHON:-$HOME/AIscheduling/plots/bin/python}
"$py" scripts/process_results.py
"$py" scripts/srs_checks.py
"$py" scripts/plot_results.py
"$py" scripts/overview.py
"$py" scripts/package.py "$public"
"$py" scripts/verify.py "$public"
cd "$public"
find scripts runs processed_data figures reports README.md RESULTS.md -type f ! -path '*/__pycache__/*' -print0 | sort -z | xargs -0 sha256sum > SHA256SUMS
sha256sum -c --quiet SHA256SUMS
