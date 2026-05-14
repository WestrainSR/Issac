#!/usr/bin/env bash
set -euo pipefail

source "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/env.sh"

TASK="${TASK:-Isaac-Velocity-MixedTerrain-Unitree-Go2-v0}"
NUM_ENVS="${NUM_ENVS:-2048}"
MAX_ITERATIONS="${MAX_ITERATIONS:-8000}"
LOGGER="${LOGGER:-tensorboard}"
RUN_NAME="${RUN_NAME:-mixed_terrain}"
SEED="${SEED:-43}"
RESUME="${RESUME:-0}"
LOAD_RUN="${LOAD_RUN:-}"
CHECKPOINT="${CHECKPOINT:-}"

cd "${ISAACLAB_HOME}"

args=(
  scripts/reinforcement_learning/rsl_rl/train.py
  --task "${TASK}"
  --headless
  --num_envs "${NUM_ENVS}"
  --max_iterations "${MAX_ITERATIONS}"
  --logger "${LOGGER}"
  --run_name "${RUN_NAME}"
  --seed "${SEED}"
)

if [[ "${RESUME}" == "1" || "${RESUME}" == "true" ]]; then
  args+=(--resume)
fi
if [[ -n "${LOAD_RUN}" ]]; then
  args+=(--load_run "${LOAD_RUN}")
fi
if [[ -n "${CHECKPOINT}" ]]; then
  args+=(--checkpoint "${CHECKPOINT}")
fi

exec ./isaaclab.sh -p "${args[@]}" "$@"
