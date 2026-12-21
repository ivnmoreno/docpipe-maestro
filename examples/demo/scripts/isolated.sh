#!/bin/sh
# Use a fresh user + network namespace, never the workstation's listeners.
set -eu
cd "$(dirname "$0")/.."
exec unshare --user --map-root-user --net sh -ec '
  ip link set lo up
  test "$(ip -o link show | wc -l)" = 1
  ! ip route get 192.0.2.1 2>/dev/null || exit 1
  umask 077
  mkdir -p .tmp reports
  export TMPDIR="$(mktemp -d "$PWD/.tmp/session.XXXXXXXX")"
  export PATH="$PWD/.venv/bin:$PATH" LITELLM_LOCAL_MODEL_COST_MAP=true ANONYMIZED_TELEMETRY=False PYTHON_DOTENV_DISABLED=1 OPENBLAS_NUM_THREADS=1
  cleanup() { rm -rf -- "$TMPDIR"; }
  trap cleanup EXIT
  "$@"
' isolated "$@"
