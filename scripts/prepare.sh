#!/bin/bash
source "$(dirname "$0")/env.sh"
mkdir -p "$E/scenarios"
cp -r "$R/examples_macemu/common" "$E/"
cd "$R/examples_macemu"
sed -e 's/macemu-example/mgexp/g;s/macemu-net/mgexp-net/g;s/container_name: oai-/container_name: mg-/g;s/macemu-ran:latest/mg-local:ran/g;s/macemu-traffic:latest/mg-local:ran/g' \
    -e '/^    build:$/,+2d' -e '/^    cpuset: /a\    ulimits:\n      memlock: -1' compose.yaml > "$E/compose.yaml"
sed -e 's/macemu-example/mgexp/g;s/ran-base:latest/mg-local:ran/g;s/--build/--no-build/g;s/down --remove-orphans/down -t 2 -v --remove-orphans/' \
    -e 's/SECONDS + 180/SECONDS + 75/' -e '/Startup failed;/a\    mkdir -p "$MACEMU_RESULTS_DIR/failed-$scenario"; docker logs mg-gnb > "$MACEMU_RESULTS_DIR/failed-$scenario/gnb.log" 2>\&1 || true; docker logs mgexp-ue-0 > "$MACEMU_RESULTS_DIR/failed-$scenario/ue.log" 2>\&1 || true' run.sh > "$E/run.sh"
sed -e 's/macemu-example/mgexp/g' -e '/^window_end=/a\echo "$window_start $window_end" > "$result_dir/window.txt"\ndocker exec mg-ext-dn tar czf - -C /tmp/macemu-mgen . > "$result_dir/ul.tgz"\ndocker exec "$traffic_container" tar czf - -C /tmp/macemu-mgen . > "$result_dir/dl.tgz"' mgen.sh > "$E/mgen.sh"
sed -i '/^    MACEMU_CHANNEL_CONFIG:/a\    MACEMU_SLOT_SLEEP_MARGIN_US: "250"' "$E/compose.yaml"
sed -i '/^    image: mysql:8.0/a\    tmpfs: ["/var/lib/mysql:size=1g"]' "$E/compose.yaml"
sed -i '/^      MYSQL_DATABASE:/a\      MYSQL_INITDB_SKIP_TZINFO: "1"' "$E/compose.yaml"
python3 "$S/fast.py" "$E"
chmod +x "$E/"*.sh
docker compose -f "$E/compose.yaml" config -q
