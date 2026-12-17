#!/bin/bash
source "$(dirname "$0")/env.sh"
commit=f8fb5e3e435c42bd4a2938981fdf12a415ff0d85
mkdir -p "$L"
if [[ -n $(docker ps -aq --filter label=com.docker.compose.project=mgexp) ]]; then
  echo "Stop mgexp before rebuilding its binaries." >&2
  exit 1
fi
if [[ ! -d $R/.git ]]; then
  git clone --branch mac-gyver https://github.com/wineslab/MAC-Gyver.git "$R"
  git -C "$R" checkout --detach "$commit"
fi
cd "$R"
test "$(git rev-parse HEAD)" = "$commit"
git submodule update --init --recursive
git submodule status --recursive
if ! docker compose version >/dev/null 2>&1; then
  (mkdir -p "$L/tools/cli-plugins"; cd "$L/tools"; apt-get download docker-compose-v2
   dpkg-deb -x docker-compose-v2_*.deb .
   ln -sf ../usr/libexec/docker/cli-plugins/docker-compose cli-plugins/docker-compose)
  export DOCKER_CONFIG="$L/tools"
fi
if ! docker image inspect mg-local:ran >/dev/null 2>&1; then
  if [[ -e $L/mg-ran.tar.gz ]]; then
    docker load -i "$L/mg-ran.tar.gz"
  else
    mkdir -p "$L/clean/examples_macemu"
    cp examples_macemu/mgen_bind.c "$L/clean/examples_macemu/"
    cp "$S/Dockerfile" "$L/clean/"
    docker build -t mg-local:ran "$L/clean"
  fi
fi
python3 "$S/instrument.py"
docker run --rm -v "$R:/oai-ran" -w /oai-ran/cmake_targets \
  -e GIT_CONFIG_COUNT=1 -e GIT_CONFIG_KEY_0=safe.directory -e GIT_CONFIG_VALUE_0=/oai-ran \
  mg-local:ran ./build_oai --ninja --gNB --nrUE --noavx512 --build-tool-opt "-j${JOBS:-12} -k3" 2>&1 | tee "$L/build-latest.log"
docker run --rm -v "$R:/oai-ran:ro" -w /oai-ran/cmake_targets/ran_build/build mg-local:ran bash -ec '
 for b in nr-softmodem nr-uesoftmodem; do test -x "$b"; ldd "$b"; done
 nm nr-softmodem | grep " B mg_grants"
' > "$L/linkage.log"
if grep -q 'not found' "$L/linkage.log"; then exit 1; fi
bash "$S/prepare.sh"
