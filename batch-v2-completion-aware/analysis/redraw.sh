#!/usr/bin/env bash
# Recreate all plots from the downloadable measurement files.
set -euo pipefail
cd "$(dirname "$0")/.."
py="${PYTHON:-$HOME/AIscheduling/plots/bin/python}"
if ! test -f processed_data/pdu_set_log.csv; then
 gzip -cd evidence/rr-pdu_set_log.csv.gz >processed_data/pdu_set_log.csv
 for mode in periodic edge; do gzip -cd "evidence/$mode-pdu_set_log.csv.gz" | tail -n +2 >>processed_data/pdu_set_log.csv;done
fi
if ! test -f processed_data/transactions.csv;then gzip -cd evidence/transactions.csv.gz >processed_data/transactions.csv;fi
"$py" analysis/plot.py
"$py" analysis/tables.py
