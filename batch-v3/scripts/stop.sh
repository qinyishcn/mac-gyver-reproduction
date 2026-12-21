#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
test -f .batch-copy
touch .pause
echo 'Stop requested after current network group. No active trial will be overwritten.'
