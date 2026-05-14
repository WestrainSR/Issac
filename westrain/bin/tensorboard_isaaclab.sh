#!/usr/bin/env bash
set -euo pipefail

source "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/env.sh"

LOGDIR="${LOGDIR:-${ISAACLAB_HOME}/logs/rsl_rl}"
HOST="${HOST:-127.0.0.1}"
PORT="${PORT:-6006}"

exec tensorboard --logdir "${LOGDIR}" --host "${HOST}" --port "${PORT}" "$@"
