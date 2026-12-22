#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/.."
test -f .batch-copy
touch STOP
echo "Stop requested after current network group. The active group drains and shuts down automatically."
