#!/bin/bash
source "$(dirname "$0")/env.sh"
name=${1:?scenario}
mode=${2:-udp}
export MACEMU_SCENARIO="./scenarios/$name"
if [[ "$mode" == ping ]]; then
  d="$MACEMU_RESULTS_DIR/$name-ping-$(date -u +%Y%m%dT%H%M%SZ)"
  mkdir "$d"
  cp "$E/scenarios/$name/"*.yaml "$d/"
  ip=$(docker exec mg-gnb ip -o -4 addr show oaitun_ue1 | awk '{split($4,a,"/");print a[1]}')
  docker exec mg-gnb ip rule add from "$ip/32" table 100
  docker exec mg-gnb ip route replace default dev oaitun_ue1 table 100
  docker exec mg-gnb ip route get 10.72.0.135 from "$ip" > "$d/route.txt"
  probe(){ docker exec mg-ext-dn ping -n -D -i "${INTERVAL:-0.053}" -s 300 -W 1 -c "$1" "$ip"; }
  probe 50 > "$d/warmup.log"
  if [[ "$name" == *-auguste-* ]]; then
    for attempt in {1..8}; do
      if docker logs mg-gnb 2>&1 | grep 'learner ready' >/dev/null; then break; fi
      probe 50 >> "$d/warmup.log"
    done
    if ! docker logs mg-gnb 2>&1 | grep 'learner ready' >/dev/null; then
      docker logs mg-gnb > "$d/gnb.log" 2>&1
      echo 'invalid: learner not ready' > "$d/status.txt"
      exit 1
    fi
  fi
  date +%s.%N > "$d/window.txt"
  probe "${COUNT:-300}" > "$d/ping.log"
  date +%s.%N >> "$d/window.txt"
  docker logs mg-gnb > "$d/gnb.log" 2>&1
  docker logs mg-upf > "$d/upf.log" 2>&1
  tail -3 "$d/ping.log"
  if [[ $name == *-auguste-* ]]; then grep 'learner ready' "$d/gnb.log" | tail -1; fi
  grep -q 'MGSTAT' "$d/gnb.log"
  ! grep -Eq 'Could not send ITTI message|PFCP .* FAILED' "$d/upf.log" || exit 1
  echo valid > "$d/status.txt"
else
  "$E/mgen.sh" "$name"
  d=$(ls -td "$MACEMU_RESULTS_DIR/$name"-2* | head -1)
fi
docker logs mgexp-ue-0 > "$d/ue0.log" 2>&1
docker exec mg-gnb ip -br a > "$d/interfaces.txt"
grep -E '^#define AUGUSTE_(TOLERANCE_PERIODS|LAST_N_SLOTS|ENABLE_FALLBACK|LEARNING_SAMPLES|EWMA_ALPHA) ' "$R/openair2/LAYER2/NR_MAC_gNB/gNB_scheduler_auguste.c" > "$d/auguste.txt"
git -C "$R" rev-parse HEAD > "$d/git_commit.txt"
git -C "$R" diff -- openair2/LAYER2/NR_MAC_gNB > "$d/instrument.patch"
echo "$d"
