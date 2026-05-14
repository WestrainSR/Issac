#!/usr/bin/env bash
set -euo pipefail

source "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/env.sh"

TASK="${TASK:-Isaac-Velocity-Stairs-Unitree-Go2-v0}"
NUM_ENVS="${NUM_ENVS:-2048}"
MAX_ITERATIONS="${MAX_ITERATIONS:-3000}"
LOGGER="${LOGGER:-tensorboard}"
RUN_NAME="${RUN_NAME:-stairs_baseline}"
SEED="${SEED:-42}"

cd "${ISAACLAB_HOME}"

exec ./isaaclab.sh -p scripts/reinforcement_learning/rsl_rl/train.py \
  --task "${TASK}" \
  --headless \
  --num_envs "${NUM_ENVS}" \
  --max_iterations "${MAX_ITERATIONS}" \
  --logger "${LOGGER}" \
  --run_name "${RUN_NAME}" \
  --seed "${SEED}" \
  "$@"
