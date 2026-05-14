# 本地查看训练曲线和评测画面说明

这份文档用于区分两条远程查看链路：

- 训练曲线：TensorBoard，主要看 reward、termination、terrain level、速度误差等曲线。
- 评测画面：Isaac Sim WebRTC Streaming Client，主要看机器狗在地形上实际走路。

二者不要混在同一个通信流程里处理。TensorBoard 走 HTTP/SSH 端口转发，WebRTC 走 Isaac Sim 的 streaming 端口。

## 1. 看训练曲线

### 服务器端启动 TensorBoard

在服务器上运行：

```bash
/home/westrain/robotics/projects/IsaacLab/westrain/bin/tensorboard_isaaclab.sh
```

默认会监听：

```text
127.0.0.1:6006
```

训练日志目录通常在：

```text
/home/westrain/robotics/projects/IsaacLab/logs/rsl_rl/
```

本次混合地形训练目录：

```text
/home/westrain/robotics/projects/IsaacLab/logs/rsl_rl/unitree_go2_mixed_terrain/2026-05-14_02-50-18_mixed_stable_from_stairs_20260514
```

### 本地电脑建立 SSH 转发

在本地 Windows PowerShell / macOS Terminal / Linux Terminal 运行：

```bash
ssh -L 6006:127.0.0.1:6006 westrain@<server-host>
```

然后本地浏览器打开：

```text
http://127.0.0.1:6006
```

### 如果本地 6006 被占用

本地换一个端口，比如 16006：

```bash
ssh -L 16006:127.0.0.1:6006 westrain@<server-host>
```

浏览器打开：

```text
http://127.0.0.1:16006
```

### 曲线重点看什么

混合地形训练重点看：

```text
Episode_Reward/track_lin_vel_xy_exp
Episode_Reward/track_ang_vel_z_exp
Episode_Reward/lin_vel_z_l2
Episode_Reward/ang_vel_xy_l2
Episode_Reward/dof_torques_l2
Episode_Reward/dof_acc_l2
Episode_Reward/action_rate_l2
Episode_Reward/joint_power_l1
Episode_Reward/excessive_base_tilt_l2
Episode_Reward/feet_slide
Episode_Termination/base_contact
Curriculum/terrain_levels
Metrics/base_velocity/error_vel_xy
Metrics/base_velocity/error_vel_yaw
```

简单判断：

- `base_contact` 越低越好，接近 0 表示不容易摔。
- `terrain_levels` 越高表示课程推进到更难地形。
- `error_vel_xy`、`error_vel_yaw` 越低表示速度跟踪越稳。
- `joint_power_l1`、`dof_torques_l2`、`dof_acc_l2` 越低通常表示能耗和动作冲击更小。
- `ang_vel_xy_l2`、`excessive_base_tilt_l2` 越低表示姿态更稳。

## 2. 看评测/回放画面

画面使用 Isaac Sim WebRTC，不走 TensorBoard，也不走浏览器 HTTP 端口。

本地需要安装：

```text
Isaac Sim WebRTC Streaming Client 1.1.5
```

Windows 安装包：

```text
https://downloads.isaacsim.nvidia.com/isaacsim-webrtc-streaming-client-1.1.5-windows-x64.exe
```

### 推荐：同一内网或 VPN

服务器端启动混合地形回放：

```bash
CHECKPOINT=/home/westrain/robotics/projects/IsaacLab/logs/rsl_rl/unitree_go2_mixed_terrain/2026-05-14_02-50-18_mixed_stable_from_stairs_20260514/model_10998.pt \
NUM_ENVS=8 \
LIVESTREAM=2 \
/home/westrain/robotics/projects/IsaacLab/westrain/bin/play_go2_mixed_terrain.sh
```

等服务器终端出现类似：

```text
Streaming server started.
```

本地打开 Isaac Sim WebRTC Streaming Client，Server 地址填服务器内网 IP：

```text
192.168.x.x
```

点击 Connect。

### 公网方式

不推荐长期公网暴露。必须公网连接时，服务器需要开放：

```text
TCP 49100
UDP 47998
```

服务器端启动：

```bash
PUBLIC_IP=<server-public-ip> \
LIVESTREAM=1 \
NUM_ENVS=8 \
CHECKPOINT=/home/westrain/robotics/projects/IsaacLab/logs/rsl_rl/unitree_go2_mixed_terrain/2026-05-14_02-50-18_mixed_stable_from_stairs_20260514/model_10998.pt \
/home/westrain/robotics/projects/IsaacLab/westrain/bin/play_go2_mixed_terrain.sh
```

本地 WebRTC Client 的 Server 地址填：

```text
<server-public-ip>
```

### 看完整训练地形，而不是 Play 场景

默认 `play_go2_mixed_terrain.sh` 用的是 Play 环境，场景较小，更适合快速看效果。

如果要看完整训练地形：

```bash
TASK=Isaac-Velocity-MixedTerrain-Unitree-Go2-v0 \
NUM_ENVS=4 \
LIVESTREAM=2 \
CHECKPOINT=/home/westrain/robotics/projects/IsaacLab/logs/rsl_rl/unitree_go2_mixed_terrain/2026-05-14_02-50-18_mixed_stable_from_stairs_20260514/model_10998.pt \
/home/westrain/robotics/projects/IsaacLab/westrain/bin/play_go2_mixed_terrain.sh
```

完整训练地形更重，建议 `NUM_ENVS=4` 起步。

## 3. 数值评测和画面回放的区别

数值评测：

```bash
CHECKPOINT=/home/westrain/robotics/projects/IsaacLab/logs/rsl_rl/unitree_go2_mixed_terrain/2026-05-14_02-50-18_mixed_stable_from_stairs_20260514/model_10998.pt \
/home/westrain/robotics/projects/IsaacLab/westrain/bin/evaluate_go2_mixed_terrain.sh
```

这个命令是 headless，输出成功率、base contact、速度误差、姿态和能耗指标，不显示画面。

画面回放：

```bash
CHECKPOINT=/home/westrain/robotics/projects/IsaacLab/logs/rsl_rl/unitree_go2_mixed_terrain/2026-05-14_02-50-18_mixed_stable_from_stairs_20260514/model_10998.pt \
NUM_ENVS=8 \
LIVESTREAM=2 \
/home/westrain/robotics/projects/IsaacLab/westrain/bin/play_go2_mixed_terrain.sh
```

这个命令会启动 Isaac Sim WebRTC 画面，用本地 WebRTC Client 连接。

## 4. 建议给本地 Codex 的通信流程划分

建议本地侧把功能拆成两个入口，不要复用同一个“查看”按钮：

### 查看训练曲线

本地侧只负责：

1. 确认服务器 TensorBoard 已启动，或远程执行 `/home/westrain/robotics/projects/IsaacLab/westrain/bin/tensorboard_isaaclab.sh`。
2. 建立 SSH local forward：本地端口到服务器 `127.0.0.1:6006`。
3. 打开本地浏览器 `http://127.0.0.1:<local-port>`。

不要在这个流程里启动 Isaac Sim 或 WebRTC。

### 查看评测画面

本地侧只负责：

1. 远程执行 `play_go2_mixed_terrain.sh`，带上 checkpoint、`NUM_ENVS`、`LIVESTREAM`。
2. 等服务器输出 `Streaming server started.`。
3. 打开本地 Isaac Sim WebRTC Streaming Client。
4. 按内网/VPN 或公网模式填写 Server 地址。

不要在这个流程里打开 TensorBoard。

### 跑数值评测

本地侧只负责：

1. 远程执行 `evaluate_go2_mixed_terrain.sh`。
2. 收集终端里的 `[RESULT]` 行。
3. 把结果显示成表格或保存到本地记录。

不要期待这个流程返回视频画面。

## 5. 常用最终模型路径

当前混合地形最终模型：

```text
/home/westrain/robotics/projects/IsaacLab/logs/rsl_rl/unitree_go2_mixed_terrain/2026-05-14_02-50-18_mixed_stable_from_stairs_20260514/model_10998.pt
```

## 6. 常见问题

### WebRTC 连不上

先在服务器确认 play 进程还在：

```bash
ps aux | rg "play.py|isaaclab|isaacsim"
```

检查端口：

```bash
ss -lntup | rg "49100|47998"
```

确认本地 WebRTC Client 只连一个实例。同一个 Isaac Sim 实例通常只支持一个客户端连接。

### TensorBoard 打不开

确认服务器 TensorBoard 进程：

```bash
ps aux | rg tensorboard
```

确认 SSH 转发还在。浏览器访问的是本地地址，不是服务器地址：

```text
http://127.0.0.1:6006
```

### 数值评测没有画面

这是正常的。`evaluate_go2_mixed_terrain.sh` 是 headless 测评。如果要画面，用 `play_go2_mixed_terrain.sh`。
