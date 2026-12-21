#!/bin/sh
# Probe only after crossing a network namespace boundary. Never fall back to host.
set -eu
cd "$(dirname "$0")/.."
umask 077
namespace=$(readlink /proc/self/ns/net)

if [ "${1:-}" = --inside ]; then
  test "$namespace" != "$2"
  shift 2
elif [ "${GITHUB_ACTIONS:-}" = true ]; then
  # The hosted runner already supplies Docker, OS libraries and test tools.
  # Reuse its binaries and managed CPython at their original absolute paths.
  test "$(id -u)" != 0
  test -n "${STUDIO_IMAGE:?missing runner image}"
  test -n "${UV_PYTHON_INSTALL_DIR:?missing managed Python}"
  test -n "${PLAYWRIGHT_BROWSERS_PATH:?missing Chromium}"
  mkdir -p .tmp reports
  project=$(cd ../.. && pwd -P)
  exec docker run --rm --pull=never --network=none --read-only \
    --cap-drop=ALL --security-opt=no-new-privileges --user "$(id -u):$(id -g)" \
    --tmpfs /tmp:rw,nosuid,nodev,mode=1777 --shm-size=512m \
    --mount type=bind,src=/usr,dst=/usr,readonly \
    --mount "type=bind,src=$project,dst=$project,readonly" \
    --mount "type=bind,src=$PWD/.tmp,dst=$PWD/.tmp" \
    --mount "type=bind,src=$PWD/reports,dst=$PWD/reports" \
    --mount "type=bind,src=$UV_PYTHON_INSTALL_DIR,dst=$UV_PYTHON_INSTALL_DIR,readonly" \
    --mount "type=bind,src=$PLAYWRIGHT_BROWSERS_PATH,dst=$PLAYWRIGHT_BROWSERS_PATH,readonly" \
    --env PLAYWRIGHT_BROWSERS_PATH --env HOME=/tmp --env USER=runner \
    --env PATH=/usr/bin:/usr/sbin:/bin --env PYTHONDONTWRITEBYTECODE=1 \
    --env PYTEST_ADDOPTS="-p no:cacheprovider" --env COVERAGE_FILE="$PWD/reports/.coverage" \
    --workdir "$PWD" "$STUDIO_IMAGE" /bin/sh scripts/isolated.sh --inside "$namespace" "$@"
else
  exec unshare --user --map-root-user --net sh -ec '
    ip link set lo up
    exec scripts/isolated.sh --inside "$@"
  ' isolated "$namespace" "$@"
fi

test "$(ip -o link show | wc -l)" = 1
if ip route get 192.0.2.1 2>/dev/null; then exit 1; fi
mkdir -p .tmp reports
TMPDIR=$(mktemp -d "$PWD/.tmp/session.XXXXXXXX")
export TMPDIR PATH="$PWD/.venv/bin:$PATH" LITELLM_LOCAL_MODEL_COST_MAP=true ANONYMIZED_TELEMETRY=False PYTHON_DOTENV_DISABLED=1 OPENBLAS_NUM_THREADS=1
cleanup() { rm -rf -- "$TMPDIR"; }
trap cleanup EXIT
# A denied syscall or missing tracing facility is a hard failure, even in CI.
strace -f -e connect -o "$TMPDIR/control.trace" python -c 'from tests.support.loopback import isolated; print(isolated())'
grep -q 'inet_addr("192.0.2.1").*ENETUNREACH' "$TMPDIR/control.trace"
"$@"
