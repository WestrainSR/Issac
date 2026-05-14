#!/usr/bin/env python3
# Copyright (c) 2026.
# SPDX-License-Identifier: BSD-3-Clause

"""Evaluate whether a Go2 policy climbs away from the lower stair platform."""

from __future__ import annotations

import argparse
import os
import sys

from isaaclab.app import AppLauncher

ISAACLAB_HOME = os.environ.get("ISAACLAB_HOME", "/home/westrain/robotics/projects/IsaacLab")
RSL_RL_SCRIPT_DIR = os.path.join(ISAACLAB_HOME, "scripts", "reinforcement_learning", "rsl_rl")
if RSL_RL_SCRIPT_DIR not in sys.path:
    sys.path.append(RSL_RL_SCRIPT_DIR)

import cli_args  # isort: skip

parser = argparse.ArgumentParser(description="Evaluate a Unitree Go2 stair-climbing RSL-RL checkpoint.")
parser.add_argument("--task", type=str, default="Isaac-Velocity-Stairs-Unitree-Go2-Play-v0")
parser.add_argument("--agent", type=str, default="rsl_rl_cfg_entry_point")
parser.add_argument("--num_envs", type=int, default=32)
parser.add_argument("--max_steps", type=int, default=800)
parser.add_argument("--success_distance", type=float, default=3.2)
parser.add_argument("--success_height_gain", type=float, default=0.25)
parser.add_argument("--real-time", action="store_true", default=False)
parser.add_argument("--seed", type=int, default=None)
cli_args.add_rsl_rl_args(parser)
AppLauncher.add_app_launcher_args(parser)
args_cli, hydra_args = parser.parse_known_args()
sys.argv = [sys.argv[0]] + hydra_args

app_launcher = AppLauncher(args_cli)
simulation_app = app_launcher.app

import time

import gymnasium as gym
import torch
from rsl_rl.runners import DistillationRunner, OnPolicyRunner

from isaaclab.envs import DirectMARLEnv, multi_agent_to_single_agent
from isaaclab.utils.assets import retrieve_file_path
from isaaclab_rl.rsl_rl import RslRlBaseRunnerCfg, RslRlVecEnvWrapper

import isaaclab_tasks  # noqa: F401
from isaaclab_tasks.utils import get_checkpoint_path
from isaaclab_tasks.utils.hydra import hydra_task_config


@hydra_task_config(args_cli.task, args_cli.agent)
def main(env_cfg, agent_cfg: RslRlBaseRunnerCfg):
    agent_cfg = cli_args.update_rsl_rl_cfg(agent_cfg, args_cli)
    env_cfg.scene.num_envs = args_cli.num_envs
    env_cfg.seed = agent_cfg.seed
    env_cfg.sim.device = args_cli.device if args_cli.device is not None else env_cfg.sim.device

    task_name = args_cli.task.split(":")[-1]
    train_task_name = task_name.replace("-Play", "")
    log_root_path = os.path.abspath(os.path.join("logs", "rsl_rl", agent_cfg.experiment_name))
    if args_cli.checkpoint:
        resume_path = retrieve_file_path(args_cli.checkpoint)
    else:
        resume_path = get_checkpoint_path(log_root_path, agent_cfg.load_run, agent_cfg.load_checkpoint)

    print(f"[INFO] Evaluating task: {task_name} (train task: {train_task_name})")
    print(f"[INFO] Loading checkpoint: {resume_path}")
    env_cfg.log_dir = os.path.dirname(resume_path)

    env = gym.make(args_cli.task, cfg=env_cfg)
    if isinstance(env.unwrapped, DirectMARLEnv):
        env = multi_agent_to_single_agent(env)
    base_env = env.unwrapped
    env = RslRlVecEnvWrapper(env, clip_actions=agent_cfg.clip_actions)

    if agent_cfg.class_name == "OnPolicyRunner":
        runner = OnPolicyRunner(env, agent_cfg.to_dict(), log_dir=None, device=agent_cfg.device)
    elif agent_cfg.class_name == "DistillationRunner":
        runner = DistillationRunner(env, agent_cfg.to_dict(), log_dir=None, device=agent_cfg.device)
    else:
        raise ValueError(f"Unsupported runner class: {agent_cfg.class_name}")
    runner.load(resume_path)
    policy = runner.get_inference_policy(device=env.unwrapped.device)

    obs = env.get_observations()
    robot = base_env.scene["robot"]
    start_pos = robot.data.root_pos_w.clone()
    max_distance = torch.zeros(env.num_envs, device=env.device)
    max_height_gain = torch.zeros(env.num_envs, device=env.device)
    ever_alive = torch.ones(env.num_envs, dtype=torch.bool, device=env.device)
    dt = base_env.step_dt

    for _ in range(args_cli.max_steps):
        start_time = time.time()
        with torch.inference_mode():
            actions = policy(obs)
            obs, _, dones, _ = env.step(actions)
        pos = robot.data.root_pos_w
        distance = torch.norm(pos[:, :2] - start_pos[:, :2], dim=1)
        height_gain = pos[:, 2] - start_pos[:, 2]
        max_distance = torch.maximum(max_distance, distance)
        max_height_gain = torch.maximum(max_height_gain, height_gain)
        ever_alive &= dones == 0
        if args_cli.real_time:
            sleep_time = dt - (time.time() - start_time)
            if sleep_time > 0:
                time.sleep(sleep_time)

    success = (max_distance >= args_cli.success_distance) & (max_height_gain >= args_cli.success_height_gain)
    success_rate = success.float().mean().item()
    alive_rate = ever_alive.float().mean().item()

    print("[RESULT] stair_success_rate: {:.1f}%".format(100.0 * success_rate))
    print("[RESULT] alive_without_reset_rate: {:.1f}%".format(100.0 * alive_rate))
    print("[RESULT] mean_max_distance_m: {:.3f}".format(max_distance.mean().item()))
    print("[RESULT] mean_max_height_gain_m: {:.3f}".format(max_height_gain.mean().item()))
    print("[RESULT] thresholds: distance >= {:.2f} m, height_gain >= {:.2f} m".format(
        args_cli.success_distance, args_cli.success_height_gain
    ))
    env.close()


if __name__ == "__main__":
    main()
    simulation_app.close()
