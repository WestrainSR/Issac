#!/usr/bin/env bash
set -euo pipefail

CHECK_INTERVAL="${CHECK_INTERVAL:-60}"
source "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/env.sh"

while true; do
  running="$(nvidia-smi --query-compute-apps=pid,process_name,used_memory --format=csv,noheader | sed '/^[[:space:]]*$/d')"
  if [[ -z "${running}" ]]; then
    break
  fi
  echo "[$(date '+%F %T')] GPU is busy; waiting ${CHECK_INTERVAL}s before starting Go2 mixed-terrain training."
  echo "${running}"
  sleep "${CHECK_INTERVAL}"
done

exec "${SCRIPT_DIR}/train_go2_mixed_terrain.sh" "$@"
