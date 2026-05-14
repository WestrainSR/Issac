#!/usr/bin/env bash
set -euo pipefail

source "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/env.sh"

exec isaacsim isaacsim.exp.full.streaming --no-window "$@"
