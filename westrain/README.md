# Westrain Go2 Isaac Lab Workspace

This directory contains the project-specific Unitree Go2 training, playback, evaluation, and viewing helpers for this Isaac Lab checkout.

## Layout

- `bin/`: shell entrypoints for train, play, TensorBoard, WebRTC streaming, and evaluation.
- `scripts/`: Python evaluation scripts.
- `docs/`: local usage notes and remote viewing workflow.

All shell entrypoints resolve `ISAACLAB_HOME` from this repository by default. Override `ISAACLAB_HOME`, `CONDA_PROFILE`, or `CONDA_ENV` when running on another machine.

## Common Commands

Train mixed terrain:

```bash
westrain/bin/train_go2_mixed_terrain.sh
```

Play the final mixed-terrain checkpoint with WebRTC:

```bash
CHECKPOINT=logs/rsl_rl/unitree_go2_mixed_terrain/2026-05-14_02-50-18_mixed_stable_from_stairs_20260514/model_10998.pt \
NUM_ENVS=8 \
LIVESTREAM=2 \
westrain/bin/play_go2_mixed_terrain.sh
```

Evaluate the final mixed-terrain checkpoint:

```bash
CHECKPOINT=logs/rsl_rl/unitree_go2_mixed_terrain/2026-05-14_02-50-18_mixed_stable_from_stairs_20260514/model_10998.pt \
westrain/bin/evaluate_go2_mixed_terrain.sh
```
