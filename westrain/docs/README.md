# Server Setup Notes

For day-to-day Isaac Lab commands and Windows streaming instructions, read:

```text
/home/westrain/robotics/ISAACLAB_USAGE.md
```

## Current Baseline

- OS: Ubuntu 22.04.5 LTS
- User: `westrain`
- Miniforge: `/home/westrain/miniforge3`
- Conda config: `/home/westrain/.condarc`
- Conda base is not auto-activated.
- Robotics work dirs:
  - `/home/westrain/robotics/projects`
  - `/home/westrain/robotics/workspace`
  - `/home/westrain/robotics/datasets`
  - `/home/westrain/robotics/logs`
  - `/home/westrain/robotics/checkpoints`
  - `/home/westrain/software/installers`
  - `/home/westrain/software/archives`
  - `/home/westrain/software/backups`

## GPU

Run this in a normal SSH shell:

```bash
nvidia-smi
```

Verified on 2026-05-13: RTX 5090 is visible with driver 570.133.07 and CUDA 12.8.

## Conda

Open a new shell, then:

```bash
conda --version
conda info --envs
```

Create project environments under Miniforge. Do not install robotics packages into `base`.

```bash
conda create -n <env-name> python=<version>
conda activate <env-name>
```

For Isaac/Unitree work, choose the Python version according to the exact Isaac Sim or Isaac Lab version before creating the final environment.

## Isaac Lab

Installed on 2026-05-13:

- Conda env: `/home/westrain/miniforge3/envs/isaaclab`
- Python: 3.11
- Isaac Sim: 5.1.0 from pip packages
- Isaac Lab repo: `/home/westrain/robotics/projects/IsaacLab`
- Isaac Lab tag: `v2.3.2`
- PyTorch: 2.7.0 with CUDA 12.8

Activate the isolated environment:

```bash
source /home/westrain/miniforge3/etc/profile.d/conda.sh
conda activate isaaclab
cd /home/westrain/robotics/projects/IsaacLab
```

Shortcut shell:

```bash
/home/westrain/robotics/projects/IsaacLab/westrain/bin/isaaclab_shell.sh
```

Useful Unitree Go2 task names:

```text
Isaac-Velocity-Flat-Unitree-Go2-v0
Isaac-Velocity-Flat-Unitree-Go2-Play-v0
Isaac-Velocity-Rough-Unitree-Go2-v0
Isaac-Velocity-Rough-Unitree-Go2-Play-v0
```

Start a default rough-terrain Go2 training run:

```bash
/home/westrain/robotics/projects/IsaacLab/westrain/bin/train_go2.sh
```

Small debug run:

```bash
NUM_ENVS=64 MAX_ITERATIONS=1 RUN_NAME=smoke /home/westrain/robotics/projects/IsaacLab/westrain/bin/train_go2.sh
```

Override defaults when needed:

```bash
TASK=Isaac-Velocity-Flat-Unitree-Go2-v0 NUM_ENVS=2048 MAX_ITERATIONS=300 /home/westrain/robotics/projects/IsaacLab/westrain/bin/train_go2.sh
```

Play/evaluate the latest checkpoint with Isaac Sim WebRTC streaming enabled:

```bash
/home/westrain/robotics/projects/IsaacLab/westrain/bin/play_go2.sh
```

If the Windows client is not on the same private network, use public livestream mode and set the server public IP:

```bash
PUBLIC_IP=<server-public-ip> LIVESTREAM=1 /home/westrain/robotics/projects/IsaacLab/westrain/bin/play_go2.sh
```

The server/network must allow `TCP 49100` and `UDP 47998` for Isaac Sim WebRTC streaming. Do not expose these ports broadly on the public Internet.

Smoke tests passed on 2026-05-13:

- Headless Go2 rough training with `NUM_ENVS=64 MAX_ITERATIONS=1`
- TensorBoard startup on `127.0.0.1:6006`
- Go2 play/eval startup with WebRTC livestream enabled

Smoke run output:

```text
/home/westrain/robotics/projects/IsaacLab/logs/rsl_rl/unitree_go2_rough/2026-05-13_11-46-16_smoke
```

Known package metadata note: `pip check` currently reports a `fastapi`/`starlette` version constraint conflict caused by exact pins from Isaac Sim and Isaac Lab. Do not change these pins casually; training and play/eval smoke tests passed with the current environment.

## TensorBoard From Windows

On the server:

```bash
/home/westrain/robotics/projects/IsaacLab/westrain/bin/tensorboard_isaaclab.sh
```

On Windows PowerShell:

```powershell
ssh -L 6006:127.0.0.1:6006 westrain@<server-host>
```

Then open:

```text
http://127.0.0.1:6006
```

Using SSH forwarding keeps the service private instead of exposing TensorBoard on the network.

## Long Training Sessions

Use `tmux` so training keeps running after disconnecting:

```bash
tmux new -s train
```

Detach with `Ctrl-b`, then `d`. Reattach:

```bash
tmux attach -t train
```
