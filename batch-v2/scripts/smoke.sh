#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
export DOCKER_CONFIG=$PWD/tools MACEMU_RESULTS_DIR=$PWD/logs
d=$PWD/raw_data/smoke
mkdir -p "$d"
cd MAC-Gyver/mg-lab
test -z "$(docker ps -aq --filter label=com.docker.compose.project=mgexp)"
echo 1 >usercount
echo '1 0 1 2 0' >control
mkdir -p scenarios/batch-smoke
cp scenarios/static-auguste-1-80/channel.yaml scenarios/batch-smoke/
sed "/ul_min_mcs:/a\    min_grant_prb: 10" scenarios/static-auguste-1-80/gnb.yaml >scenarios/batch-smoke/gnb.yaml
./run.sh up batch-smoke > "$d/start.log" 2>&1
trap './run.sh down >"$d/down.log" 2>&1' EXIT
docker exec mg-gnb bash -ec 'ip rule add from 12.1.1.2/32 table 100; ip route replace default dev oaitun_ue1 table 100'
docker exec mg-ext-dn ping -n -D -c 120 -s 300 -i 0.053 -W 1 12.1.1.2 >"$d/ping.log"
sleep .2
cp events "$d"/
docker logs mg-gnb >"$d/gnb.log" 2>&1
tail -2 "$d/ping.log"; grep -m1 'learner ready' "$d/gnb.log"; grep -m1 '^G .* 1 ' events
grep -m1 '^U ' events; grep -q '120 received' "$d/ping.log"; touch "$d/PASS"
