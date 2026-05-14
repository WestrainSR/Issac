#!/usr/bin/env bash

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ISAACLAB_HOME="${ISAACLAB_HOME:-$(cd "${SCRIPT_DIR}/../.." && pwd)}"
CONDA_PROFILE="${CONDA_PROFILE:-/home/westrain/miniforge3/etc/profile.d/conda.sh}"
CONDA_ENV="${CONDA_ENV:-isaaclab}"

source "${CONDA_PROFILE}"
conda activate "${CONDA_ENV}"
