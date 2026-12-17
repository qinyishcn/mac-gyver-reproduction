#!/bin/bash
source "$(dirname "$0")/env.sh"
for loss in ${LOSSES:-96 110}; do
  for policy in ${POLICIES:-pf fixed refined}; do
    name="${PROFILE:-mixed}-$policy-${UES:-32}-$loss"
    echo "$(date -u) $name"
    bash "$S/experiment.sh" "$name" udp > "$L/$name.log" 2>&1 || { tail -30 "$L/$name.log"; exit 1; }
    grep 'measured aggregate' "$L/$name.log"
  done
done
