"""Reduce per-UE orchestration overhead on a local Docker daemon."""
from pathlib import Path
import sys
p=Path(sys.argv[1])
for name in ['run.sh','mgen.sh']:
    f=p/name
    s=f.read_text().replace('"${compose[@]}" exec -T oai-gnb ip','docker exec mg-gnb ip')
    s=s.replace('  sleep 1\ndone\n\necho "[macemu] waiting for', '  sleep 0.35\ndone\n\necho "[macemu] waiting for').replace('at one-second intervals','with 350 ms pauses')
    s=s.replace('docker rm -f "$container" >/dev/null','echo "$container"').replace('  remove_one_off_containers\n','  remove_one_off_containers | xargs -r -P 8 -n 1 docker rm -f >/dev/null\n')
    if name=='run.sh':
        s=s.replace('  sleep 2\ndone', '  if [ "$num_ues" = 1 ]; then sleep 0.15; else sleep 2; fi\ndone')
        anchor='      if [ "$scenario_mode" = recovery ]; then'
        assert s.count(anchor)==1
        s=s.replace(anchor,'''      # Before traffic only. MACEMU exits with 2 on NAS IDLE.
      if [ "$(docker inspect -f '{{.State.ExitCode}}' "$ue_container")" = 2 ] &&
         docker logs "$ue_container" 2>&1 | grep 'NAS entered IDLE.*exiting for a fresh attach' >/dev/null &&
         [ "$SECONDS" -lt "$deadline" ]; then
        echo "[macemu] retrying UE $ue before measurement after NAS IDLE"
        docker start "$ue_container" >/dev/null
        continue
      fi
''' +anchor)
    f.write_text(s)
f=p/'compose.yaml'
s=f.read_text().replace('      memlock: -1','      memlock: -1\n      core: 0').replace('    container_name: mg-gnb','    container_name: mg-gnb\n    stop_signal: SIGINT')
f.write_text(s)
