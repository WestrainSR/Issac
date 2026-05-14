# Isaac Lab / Unitree Go2 使用手册

本文档记录当前服务器账号 `westrain` 下的 Isaac Lab 使用方式。目标是：在服务器上训练和评测宇树四足机器人策略，并在本地 Windows 电脑上查看训练曲线和仿真画面。

## 1. 环境位置

当前环境是隔离安装的，不使用系统 Python，也不使用 conda `base` 环境。

```text
Conda 环境: /home/westrain/miniforge3/envs/isaaclab
Isaac Lab:  /home/westrain/robotics/projects/IsaacLab
常用脚本:   /home/westrain/robotics/projects/IsaacLab/westrain/bin
训练日志:   /home/westrain/robotics/projects/IsaacLab/logs/rsl_rl
临时日志:   /home/westrain/robotics/tmp/isaaclab/logs
```

已验证版本：

```text
Isaac Sim: 5.1.0
Isaac Lab: v2.3.2
Python:    3.11
PyTorch:   2.7.0 + CUDA 12.8
GPU:       NVIDIA GeForce RTX 5090
```

## 2. 进入环境

推荐使用封装好的 shell 脚本：

```bash
/home/westrain/robotics/projects/IsaacLab/westrain/bin/isaaclab_shell.sh
```

手动进入也可以：

```bash
source /home/westrain/miniforge3/etc/profile.d/conda.sh
conda activate isaaclab
cd /home/westrain/robotics/projects/IsaacLab
```

确认当前 Python 不要跑偏：

```bash
which python
python -c "import torch; print(torch.__version__, torch.version.cuda, torch.cuda.is_available())"
```

期望 Python 路径包含：

```text
/home/westrain/miniforge3/envs/isaaclab/bin/python
```

## 3. 常用任务名

当前内置的 Unitree Go2 任务：

```text
Isaac-Velocity-Flat-Unitree-Go2-v0
Isaac-Velocity-Flat-Unitree-Go2-Play-v0
Isaac-Velocity-Rough-Unitree-Go2-v0
Isaac-Velocity-Rough-Unitree-Go2-Play-v0
```

列出所有 Isaac Lab 环境：

```bash
source /home/westrain/miniforge3/etc/profile.d/conda.sh
conda activate isaaclab
cd /home/westrain/robotics/projects/IsaacLab
./isaaclab.sh -p scripts/environments/list_envs.py
```

只看 Unitree 相关任务：

```bash
./isaaclab.sh -p scripts/environments/list_envs.py | rg Unitree
```

## 4. 训练

默认训练 rough terrain Go2：

```bash
/home/westrain/robotics/projects/IsaacLab/westrain/bin/train_go2.sh
```

默认参数：

```text
TASK=Isaac-Velocity-Rough-Unitree-Go2-v0
NUM_ENVS=1024
MAX_ITERATIONS=1500
LOGGER=tensorboard
```

小规模冒烟测试：

```bash
NUM_ENVS=64 MAX_ITERATIONS=1 RUN_NAME=smoke /home/westrain/robotics/projects/IsaacLab/westrain/bin/train_go2.sh
```

平地 Go2 训练：

```bash
TASK=Isaac-Velocity-Flat-Unitree-Go2-v0 NUM_ENVS=2048 MAX_ITERATIONS=300 /home/westrain/robotics/projects/IsaacLab/westrain/bin/train_go2.sh
```

给训练运行加名字：

```bash
RUN_NAME=go2_rough_baseline_001 /home/westrain/robotics/projects/IsaacLab/westrain/bin/train_go2.sh
```

训练日志会写到：

```text
/home/westrain/robotics/projects/IsaacLab/logs/rsl_rl/<experiment_name>/<time>_<run_name>
```

Go2 rough 默认 experiment name：

```text
unitree_go2_rough
```

Go2 flat 默认 experiment name：

```text
unitree_go2_flat
```

## 4.1 训练 Go2 上楼梯策略

楼梯专项任务已添加：

```text
Isaac-Velocity-Stairs-Unitree-Go2-v0
Isaac-Velocity-Stairs-Unitree-Go2-Play-v0
```

这个任务和原来的 rough/flat 任务相互独立。它使用以 `MeshInvertedPyramidStairsTerrainCfg` 为主的楼梯课程地形，让机器人从低平台向外走并逐级上台阶。

默认楼梯训练：

```bash
/home/westrain/robotics/projects/IsaacLab/westrain/bin/train_go2_stairs.sh
```

默认参数：

```text
TASK=Isaac-Velocity-Stairs-Unitree-Go2-v0
NUM_ENVS=2048
MAX_ITERATIONS=3000
LOGGER=tensorboard
RUN_NAME=stairs_baseline
```

楼梯冒烟测试：

```bash
NUM_ENVS=64 MAX_ITERATIONS=1 RUN_NAME=stairs_smoke /home/westrain/robotics/projects/IsaacLab/westrain/bin/train_go2_stairs.sh
```

如果 GPU 正在被别人使用，使用安全等待脚本：

```bash
CHECK_INTERVAL=120 NUM_ENVS=2048 MAX_ITERATIONS=3000 RUN_NAME=stairs_baseline /home/westrain/robotics/projects/IsaacLab/westrain/bin/wait_and_train_go2_stairs.sh
```

当前已经挂起的楼梯训练队列：

```text
tmux session: go2_stairs_train
run name: stairs_baseline_20260513_194421
log file: /home/westrain/robotics/logs/go2_stairs_train_20260513_194421.log
```

查看队列/训练状态：

```bash
tmux ls
tmux attach -t go2_stairs_train
tail -f /home/westrain/robotics/logs/go2_stairs_train_20260513_194421.log
```

退出 tmux 但保持训练运行：

```text
Ctrl-b
d
```

楼梯训练日志会写到：

```text
/home/westrain/robotics/projects/IsaacLab/logs/rsl_rl/unitree_go2_stairs
```

## 5. 长时间训练

建议用 `tmux`，这样 SSH 断开后训练不会停。

新开训练会话：

```bash
tmux new -s go2_train
```

在 tmux 里启动训练：

```bash
RUN_NAME=go2_rough_001 /home/westrain/robotics/projects/IsaacLab/westrain/bin/train_go2.sh
```

临时退出 tmux，但保持训练运行：

```text
Ctrl-b
d
```

重新进入：

```bash
tmux attach -t go2_train
```

查看已有 tmux 会话：

```bash
tmux ls
```

## 6. 查看训练曲线

服务器上启动 TensorBoard：

```bash
/home/westrain/robotics/projects/IsaacLab/westrain/bin/tensorboard_isaaclab.sh
```

默认监听：

```text
127.0.0.1:6006
```

在 Windows PowerShell 里做 SSH 端口转发：

```powershell
ssh -L 6006:127.0.0.1:6006 westrain@<server-host>
```

然后在 Windows 浏览器打开：

```text
http://127.0.0.1:6006
```

如果本地 6006 被占用，可以换端口。服务器端：

```bash
PORT=6007 /home/westrain/robotics/projects/IsaacLab/westrain/bin/tensorboard_isaaclab.sh
```

Windows 端：

```powershell
ssh -L 6007:127.0.0.1:6007 westrain@<server-host>
```

浏览器打开：

```text
http://127.0.0.1:6007
```

## 7. 查找 checkpoint

列出 Go2 rough 的 checkpoint：

```bash
find /home/westrain/robotics/projects/IsaacLab/logs/rsl_rl/unitree_go2_rough -name "model_*.pt" | sort
```

列出 Go2 flat 的 checkpoint：

```bash
find /home/westrain/robotics/projects/IsaacLab/logs/rsl_rl/unitree_go2_flat -name "model_*.pt" | sort
```

查看最近的 rough checkpoint：

```bash
find /home/westrain/robotics/projects/IsaacLab/logs/rsl_rl/unitree_go2_rough -name "model_*.pt" | sort | tail -1
```

## 8. 评测和播放策略

默认播放 Go2 rough 的最新 checkpoint，并开启 Isaac Sim WebRTC 画面：

```bash
/home/westrain/robotics/projects/IsaacLab/westrain/bin/play_go2.sh
```

指定 checkpoint：

```bash
CHECKPOINT=/home/westrain/robotics/projects/IsaacLab/logs/rsl_rl/unitree_go2_rough/<run>/model_1499.pt /home/westrain/robotics/projects/IsaacLab/westrain/bin/play_go2.sh
```

少量环境评测，方便看画面：

```bash
NUM_ENVS=4 /home/westrain/robotics/projects/IsaacLab/westrain/bin/play_go2.sh
```

播放 flat 任务：

```bash
TASK=Isaac-Velocity-Flat-Unitree-Go2-Play-v0 /home/westrain/robotics/projects/IsaacLab/westrain/bin/play_go2.sh
```

使用官方预训练 checkpoint，如果该任务有发布：

```bash
USE_PRETRAINED_CHECKPOINT=1 /home/westrain/robotics/projects/IsaacLab/westrain/bin/play_go2.sh
```

停止播放：

```text
Ctrl-c
```

### 8.1 播放楼梯策略

播放楼梯任务最新 checkpoint：

```bash
/home/westrain/robotics/projects/IsaacLab/westrain/bin/play_go2_stairs.sh
```

指定 checkpoint：

```bash
CHECKPOINT=/home/westrain/robotics/projects/IsaacLab/logs/rsl_rl/unitree_go2_stairs/<run>/model_2999.pt /home/westrain/robotics/projects/IsaacLab/westrain/bin/play_go2_stairs.sh
```

少量环境看画面：

```bash
NUM_ENVS=4 /home/westrain/robotics/projects/IsaacLab/westrain/bin/play_go2_stairs.sh
```

### 8.2 自动评估楼梯成功率

评估最新楼梯 checkpoint：

```bash
/home/westrain/robotics/projects/IsaacLab/westrain/bin/evaluate_go2_stairs.sh
```

指定 checkpoint：

```bash
CHECKPOINT=/home/westrain/robotics/projects/IsaacLab/logs/rsl_rl/unitree_go2_stairs/<run>/model_2999.pt /home/westrain/robotics/projects/IsaacLab/westrain/bin/evaluate_go2_stairs.sh
```

输出会包含：

```text
stair_success_rate
alive_without_reset_rate
mean_max_distance_m
mean_max_height_gain_m
```

默认成功标准：

```text
水平最大位移 >= 3.2 m
最大高度增益 >= 0.25 m
```

如果最终模型 `stair_success_rate` 不够高，继续从较好的 checkpoint resume，并把 `MAX_ITERATIONS` 加大。

## 9. Windows 查看仿真画面

当前推荐使用 Isaac Sim WebRTC Streaming Client。它不要求 Windows 本地有强 GPU，因为渲染发生在服务器上。

### 9.1 Windows 安装客户端

官方下载页：

```text
https://docs.isaacsim.omniverse.nvidia.com/5.1.0/installation/download.html
```

Isaac Sim 5.1 对应的 Windows WebRTC 客户端是：

```text
Isaac Sim WebRTC Streaming Client 1.1.5
```

直达 Windows 安装包：

```text
https://downloads.isaacsim.nvidia.com/isaacsim-webrtc-streaming-client-1.1.5-windows-x64.exe
```

### 9.2 服务器和 Windows 在同一内网

服务器上启动 play：

```bash
NUM_ENVS=4 LIVESTREAM=2 /home/westrain/robotics/projects/IsaacLab/westrain/bin/play_go2.sh
```

Windows 打开 Isaac Sim WebRTC Streaming Client，在 Server 地址里填服务器内网 IP，例如：

```text
192.168.x.x
```

点击 Connect。第一次启动 Isaac Sim 可能需要几分钟，看到终端出现类似下面的信息后再连接更稳：

```text
Streaming server started.
```

### 9.3 通过公网连接服务器

公网模式需要服务器开放端口：

```text
TCP 49100
UDP 47998
```

服务器上启动：

```bash
PUBLIC_IP=<server-public-ip> LIVESTREAM=1 NUM_ENVS=4 /home/westrain/robotics/projects/IsaacLab/westrain/bin/play_go2.sh
```

Windows WebRTC Client 的 Server 地址填：

```text
<server-public-ip>
```

安全建议：不要把这些端口长期、无范围地暴露在公网。能走内网/VPN 就优先走内网/VPN。

### 9.4 Windows 防火墙

如果 Windows 客户端连不上：

- 确认服务器 play 进程还在运行。
- 确认服务器终端出现了 `Streaming server started.`
- 确认服务器防火墙/云安全组允许 `TCP 49100` 和 `UDP 47998`。
- 在 Windows 防火墙里允许 Isaac Sim WebRTC Streaming Client 通过。
- 同一时间只连接一个 WebRTC Client；官方限制单个 Isaac Sim 实例同时只给一个 client 连接。

## 10. 直接启动 Isaac Sim Streaming App

如果只想启动一个 Isaac Sim streaming 空应用，不跑 Isaac Lab 任务：

```bash
/home/westrain/robotics/projects/IsaacLab/westrain/bin/stream_isaacsim.sh
```

等终端显示 streaming app 已加载后，用 Windows WebRTC Client 连接服务器地址。

## 11. 训练时实时看画面

重训练时通常使用 headless 模式，不建议同时开画面，因为会降低训练速度。更推荐训练保存 checkpoint 后，用 `play_go2.sh` 看效果。

如果确实要边训练边看小规模画面，可以降低环境数并传入 livestream 参数：

```bash
NUM_ENVS=16 MAX_ITERATIONS=50 RUN_NAME=debug_view /home/westrain/robotics/projects/IsaacLab/westrain/bin/train_go2.sh --livestream 2
```

Windows 客户端连接方式同上。重训练不要这样跑，调试阶段可以。

## 12. 录制视频

训练时录制视频：

```bash
NUM_ENVS=64 MAX_ITERATIONS=10 RUN_NAME=video_test /home/westrain/robotics/projects/IsaacLab/westrain/bin/train_go2.sh --video --video_length 200 --video_interval 1000
```

评测时录制视频：

```bash
NUM_ENVS=4 /home/westrain/robotics/projects/IsaacLab/westrain/bin/play_go2.sh --video --video_length 400
```

视频会放在对应 run 目录下的 `videos` 子目录里。

## 13. 常用检查命令

检查 GPU：

```bash
nvidia-smi
```

检查 conda 环境：

```bash
conda info --envs
```

检查 Isaac Lab 包：

```bash
/home/westrain/miniforge3/envs/isaaclab/bin/python -m pip show isaaclab isaacsim torch
```

检查训练日志：

```bash
find /home/westrain/robotics/projects/IsaacLab/logs/rsl_rl -maxdepth 3 -type f | sort | tail -50
```

查看 Isaac Lab 临时日志：

```bash
ls -lt /home/westrain/robotics/tmp/isaaclab/logs | head
```

检查 WebRTC 端口是否监听：

```bash
ss -lntup | rg "49100|47998"
```

## 14. 常见问题

### TensorBoard 打不开

先确认服务器端是否启动：

```bash
/home/westrain/robotics/projects/IsaacLab/westrain/bin/tensorboard_isaaclab.sh
```

再确认 Windows PowerShell 里的 SSH 转发还在运行：

```powershell
ssh -L 6006:127.0.0.1:6006 westrain@<server-host>
```

浏览器访问的是 Windows 本机地址：

```text
http://127.0.0.1:6006
```

### WebRTC 黑屏或连不上

先确认服务器端 play 已经启动：

```bash
NUM_ENVS=4 LIVESTREAM=2 /home/westrain/robotics/projects/IsaacLab/westrain/bin/play_go2.sh
```

再看终端是否出现：

```text
Streaming server started.
```

如果是公网连接，确认启动时用了：

```bash
PUBLIC_IP=<server-public-ip> LIVESTREAM=1
```

还不行时，在 WebRTC Client 里用 Reload，或者重启服务器端 play 进程。

### 找不到 checkpoint

说明还没有训练出模型，或者任务类型不一致。先跑一个小训练：

```bash
NUM_ENVS=64 MAX_ITERATIONS=1 RUN_NAME=smoke /home/westrain/robotics/projects/IsaacLab/westrain/bin/train_go2.sh
```

再查：

```bash
find /home/westrain/robotics/projects/IsaacLab/logs/rsl_rl -name "model_*.pt" | sort | tail
```

### pip check 有 fastapi/starlette 提示

当前环境会报告一个 `fastapi` 和 `starlette` 的包元数据约束提示，这是 Isaac Sim 和 Isaac Lab 精确依赖版本之间的上游 pin 冲突。当前训练、TensorBoard、play/eval、WebRTC 冒烟测试已经通过，不建议为了消除这个提示随意改包版本。

## 15. 不要做的事

不要在 `base` 环境里装 Isaac Lab/Isaac Sim：

```bash
conda activate base
pip install ...
```

不要用 `sudo pip install` 改系统 Python。

不要删除别人的目录或 `/tmp` 里不属于自己的文件。

不要把 TensorBoard 直接绑定到 `0.0.0.0` 长期开公网；优先用 SSH 转发。

不要把 WebRTC 端口长期暴露给整个公网；优先内网/VPN。

## 16. 官方参考

- Isaac Sim 5.1 WebRTC / Livestream Clients: https://docs.isaacsim.omniverse.nvidia.com/5.1.0/installation/manual_livestream_clients.html
- Isaac Sim 5.1 下载页: https://docs.isaacsim.omniverse.nvidia.com/5.1.0/installation/download.html
- Isaac Lab 文档: https://isaac-sim.github.io/IsaacLab/
