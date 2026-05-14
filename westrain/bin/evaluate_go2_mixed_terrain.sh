#!/usr/bin/env bash
set -euo pipefail

source "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/env.sh"

NUM_ENVS="${NUM_ENVS:-128}"
MAX_STEPS="${MAX_STEPS:-1000}"
CHECKPOINT="${CHECKPOINT:-}"

cd "${ISAACLAB_HOME}"

args=(
  "${ISAACLAB_HOME}/westrain/scripts/evaluate_go2_mixed_terrain.py"
  --headless
  --num_envs "${NUM_ENVS}"
  --max_steps "${MAX_STEPS}"
)

if [[ -n "${CHECKPOINT}" ]]; then
  args+=(--checkpoint "${CHECKPOINT}")
fi

exec ./isaaclab.sh -p "${args[@]}" "$@"
