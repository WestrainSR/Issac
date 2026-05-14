#!/usr/bin/env bash
set -euo pipefail

source "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/env.sh"

TASK="${TASK:-Isaac-Velocity-Rough-Unitree-Go2-Play-v0}"
NUM_ENVS="${NUM_ENVS:-16}"
LIVESTREAM="${LIVESTREAM:-2}"
REAL_TIME="${REAL_TIME:-1}"
CHECKPOINT="${CHECKPOINT:-}"
USE_PRETRAINED_CHECKPOINT="${USE_PRETRAINED_CHECKPOINT:-0}"

cd "${ISAACLAB_HOME}"

args=(
  scripts/reinforcement_learning/rsl_rl/play.py
  --task "${TASK}"
  --num_envs "${NUM_ENVS}"
  --livestream "${LIVESTREAM}"
)

if [[ "${REAL_TIME}" == "1" ]]; then
  args+=(--real-time)
fi

if [[ -n "${CHECKPOINT}" ]]; then
  args+=(--checkpoint "${CHECKPOINT}")
fi

if [[ "${USE_PRETRAINED_CHECKPOINT}" == "1" ]]; then
  args+=(--use_pretrained_checkpoint)
fi

exec ./isaaclab.sh -p "${args[@]}" "$@"
