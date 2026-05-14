#!/usr/bin/env bash
set -euo pipefail

source "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/env.sh"

TASK="${TASK:-Isaac-Velocity-Rough-Unitree-Go2-v0}"
NUM_ENVS="${NUM_ENVS:-1024}"
MAX_ITERATIONS="${MAX_ITERATIONS:-1500}"
LOGGER="${LOGGER:-tensorboard}"
RUN_NAME="${RUN_NAME:-}"

cd "${ISAACLAB_HOME}"

args=(
  scripts/reinforcement_learning/rsl_rl/train.py
  --task "${TASK}"
  --headless
  --num_envs "${NUM_ENVS}"
  --max_iterations "${MAX_ITERATIONS}"
  --logger "${LOGGER}"
)

if [[ -n "${RUN_NAME}" ]]; then
  args+=(--run_name "${RUN_NAME}")
fi

exec ./isaaclab.sh -p "${args[@]}" "$@"
