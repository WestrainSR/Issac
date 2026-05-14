#!/usr/bin/env python3
# Copyright (c) 2026.
# SPDX-License-Identifier: BSD-3-Clause

"""Evaluate a Unitree Go2 mixed-terrain RSL-RL checkpoint."""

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

parser = argparse.ArgumentParser(description="Evaluate a Unitree Go2 mixed-terrain RSL-RL checkpoint.")
parser.add_argument("--task", type=str, default="Isaac-Velocity-MixedTerrain-Unitree-Go2-Play-v0")
parser.add_argument("--agent", type=str, default="rsl_rl_cfg_entry_point")
parser.add_argument("--num_envs", type=int, default=128)
parser.add_argument("--max_steps", type=int, default=1000)
parser.add_argument("--all_terrain_levels", action="store_true", default=False)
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
    if args_cli.all_terrain_levels:
        env_cfg.scene.terrain.max_init_terrain_level = None
    env_cfg.seed = agent_cfg.seed
    env_cfg.sim.device = args_cli.device if args_cli.device is not None else env_cfg.sim.device

    task_name = args_cli.task.split(":")[-1]
    log_root_path = os.path.abspath(os.path.join("logs", "rsl_rl", agent_cfg.experiment_name))
    if args_cli.checkpoint:
        resume_path = retrieve_file_path(args_cli.checkpoint)
    else:
        resume_path = get_checkpoint_path(log_root_path, agent_cfg.load_run, agent_cfg.load_checkpoint)

    print(f"[INFO] Evaluating task: {task_name}")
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
    terrain = base_env.scene.terrain
    dt = base_env.step_dt

    first_reset_seen = torch.zeros(env.num_envs, dtype=torch.bool, device=env.device)
    first_reset_step = torch.full((env.num_envs,), args_cli.max_steps, dtype=torch.float32, device=env.device)
    first_base_contact = torch.zeros(env.num_envs, dtype=torch.bool, device=env.device)
    first_timeout = torch.zeros(env.num_envs, dtype=torch.bool, device=env.device)
    ever_base_contact = torch.zeros(env.num_envs, dtype=torch.bool, device=env.device)

    total_reward = 0.0
    total_lin_vel_error = 0.0
    total_yaw_rate_error = 0.0
    total_ang_vel_xy = 0.0
    total_projected_gravity_xy = 0.0
    total_joint_power = 0.0
    total_steps = 0

    for step in range(args_cli.max_steps):
        start_time = time.time()
        with torch.inference_mode():
            actions = policy(obs)
            obs, rewards, dones, _ = env.step(actions)

        command = base_env.command_manager.get_command("base_velocity")
        lin_vel_error = torch.norm(command[:, :2] - robot.data.root_lin_vel_b[:, :2], dim=1)
        yaw_rate_error = torch.abs(command[:, 2] - robot.data.root_ang_vel_b[:, 2])
        ang_vel_xy = torch.norm(robot.data.root_ang_vel_b[:, :2], dim=1)
        projected_gravity_xy = torch.norm(robot.data.projected_gravity_b[:, :2], dim=1)
        joint_power = torch.abs(robot.data.applied_torque * robot.data.joint_vel).sum(dim=1)

        total_reward += rewards.mean().item()
        total_lin_vel_error += lin_vel_error.mean().item()
        total_yaw_rate_error += yaw_rate_error.mean().item()
        total_ang_vel_xy += ang_vel_xy.mean().item()
        total_projected_gravity_xy += projected_gravity_xy.mean().item()
        total_joint_power += joint_power.mean().item()
        total_steps += 1

        terminated = base_env.reset_terminated.clone()
        time_outs = base_env.reset_time_outs.clone()
        ever_base_contact |= terminated
        just_finished = (~first_reset_seen) & (terminated | time_outs)
        first_reset_step[just_finished] = float(step + 1)
        first_base_contact[just_finished] = terminated[just_finished]
        first_timeout[just_finished] = time_outs[just_finished]
        first_reset_seen |= just_finished

        if args_cli.real_time:
            sleep_time = dt - (time.time() - start_time)
            if sleep_time > 0:
                time.sleep(sleep_time)

    full_episode_rate = first_timeout.float().mean().item()
    first_base_contact_rate = first_base_contact.float().mean().item()
    ever_base_contact_rate = ever_base_contact.float().mean().item()
    mean_first_episode_steps = first_reset_step.mean().item()
    mean_terrain_level = terrain.terrain_levels.float().mean().item() if hasattr(terrain, "terrain_levels") else float("nan")
    max_terrain_level = terrain.max_terrain_level - 1 if hasattr(terrain, "max_terrain_level") else float("nan")

    print("[RESULT] full_episode_timeout_rate: {:.1f}%".format(100.0 * full_episode_rate))
    print("[RESULT] first_episode_base_contact_rate: {:.1f}%".format(100.0 * first_base_contact_rate))
    print("[RESULT] ever_base_contact_rate: {:.1f}%".format(100.0 * ever_base_contact_rate))
    print("[RESULT] mean_first_episode_length_steps: {:.1f} / {}".format(mean_first_episode_steps, args_cli.max_steps))
    print("[RESULT] mean_reward_per_step: {:.4f}".format(total_reward / total_steps))
    print("[RESULT] mean_lin_vel_error_mps: {:.4f}".format(total_lin_vel_error / total_steps))
    print("[RESULT] mean_yaw_rate_error_radps: {:.4f}".format(total_yaw_rate_error / total_steps))
    print("[RESULT] mean_ang_vel_xy_radps: {:.4f}".format(total_ang_vel_xy / total_steps))
    print("[RESULT] mean_projected_gravity_xy: {:.4f}".format(total_projected_gravity_xy / total_steps))
    print("[RESULT] mean_joint_power_proxy: {:.4f}".format(total_joint_power / total_steps))
    print("[RESULT] mean_final_terrain_level: {:.2f}".format(mean_terrain_level))
    print("[RESULT] max_terrain_level_index: {}".format(max_terrain_level))
    print("[RESULT] eval_steps: {}, num_envs: {}".format(args_cli.max_steps, env.num_envs))
    env.close()


if __name__ == "__main__":
    main()
    simulation_app.close()
