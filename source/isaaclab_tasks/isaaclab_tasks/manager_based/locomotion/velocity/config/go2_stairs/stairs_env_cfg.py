# Copyright (c) 2022-2026, The Isaac Lab Project Developers.
# SPDX-License-Identifier: BSD-3-Clause

"""Unitree Go2 stair-climbing environment configuration."""

from __future__ import annotations

import math

import isaaclab.terrains as terrain_gen
from isaaclab.managers import RewardTermCfg as RewTerm
from isaaclab.managers import SceneEntityCfg
from isaaclab.terrains import TerrainGeneratorCfg
from isaaclab.utils import configclass

import isaaclab_tasks.manager_based.locomotion.velocity.mdp as mdp
from isaaclab_tasks.manager_based.locomotion.velocity.config.go2.rough_env_cfg import (
    UnitreeGo2RoughEnvCfg,
)


GO2_STAIR_TERRAINS_CFG = TerrainGeneratorCfg(
    size=(8.0, 8.0),
    border_width=20.0,
    num_rows=10,
    num_cols=20,
    horizontal_scale=0.1,
    vertical_scale=0.005,
    slope_threshold=0.75,
    use_cache=False,
    sub_terrains={
        "up_stairs": terrain_gen.MeshInvertedPyramidStairsTerrainCfg(
            proportion=0.85,
            step_height_range=(0.035, 0.17),
            step_width=0.35,
            platform_width=1.6,
            border_width=1.0,
            holes=False,
        ),
        # A small amount of ordinary stairs keeps the policy from overfitting
        # to a single height-field sign and improves checkpoint play stability.
        "down_stairs": terrain_gen.MeshPyramidStairsTerrainCfg(
            proportion=0.15,
            step_height_range=(0.035, 0.14),
            step_width=0.35,
            platform_width=1.6,
            border_width=1.0,
            holes=False,
        ),
    },
)
"""Terrain curriculum focused on climbing out of an inverted stair pyramid."""


@configclass
class UnitreeGo2StairsEnvCfg(UnitreeGo2RoughEnvCfg):
    """Go2 velocity task tuned for learning to climb stairs."""

    def __post_init__(self):
        super().__post_init__()

        self.scene.terrain.terrain_generator = GO2_STAIR_TERRAINS_CFG
        self.scene.terrain.terrain_generator.curriculum = True
        self.scene.terrain.max_init_terrain_level = 2

        # A forward command plus randomized yaw at reset makes the robot climb
        # outward in many directions on the radial stair terrain.
        self.commands.base_velocity.ranges.lin_vel_x = (0.35, 0.85)
        self.commands.base_velocity.ranges.lin_vel_y = (-0.08, 0.08)
        self.commands.base_velocity.ranges.ang_vel_z = (-0.20, 0.20)
        self.commands.base_velocity.ranges.heading = (-math.pi, math.pi)
        self.commands.base_velocity.rel_standing_envs = 0.0
        self.commands.base_velocity.rel_heading_envs = 1.0
        self.commands.base_velocity.heading_control_stiffness = 0.75

        # Broaden the terrain scan a little so the policy sees the next risers.
        self.scene.height_scanner.pattern_cfg.size = [2.0, 1.2]
        self.scene.height_scanner.pattern_cfg.resolution = 0.1

        # Keep resets close to the lower center platform and avoid initial velocity shocks.
        self.events.reset_base.params = {
            "pose_range": {"x": (-0.20, 0.20), "y": (-0.20, 0.20), "yaw": (-3.14, 3.14)},
            "velocity_range": {
                "x": (0.0, 0.0),
                "y": (0.0, 0.0),
                "z": (0.0, 0.0),
                "roll": (0.0, 0.0),
                "pitch": (0.0, 0.0),
                "yaw": (0.0, 0.0),
            },
        }
        self.events.add_base_mass.params["mass_distribution_params"] = (-0.5, 2.0)

        # Slightly favor decisive forward motion and foot clearance. Penalize
        # scuffing/dragging so the learned gait steps onto risers instead of sliding.
        self.rewards.track_lin_vel_xy_exp.weight = 2.0
        self.rewards.track_lin_vel_xy_exp.params["std"] = math.sqrt(0.20)
        self.rewards.track_ang_vel_z_exp.weight = 0.35
        self.rewards.feet_air_time.weight = 0.035
        self.rewards.feet_air_time.params["threshold"] = 0.35
        self.rewards.action_rate_l2.weight = -0.008
        self.rewards.dof_torques_l2.weight = -0.00015
        self.rewards.dof_acc_l2.weight = -2.0e-7
        self.rewards.flat_orientation_l2.weight = -0.10
        self.rewards.dof_pos_limits.weight = -0.10
        self.rewards.feet_slide = RewTerm(
            func=mdp.feet_slide,
            weight=-0.05,
            params={
                "sensor_cfg": SceneEntityCfg("contact_forces", body_names=".*_foot"),
                "asset_cfg": SceneEntityCfg("robot", body_names=".*_foot"),
            },
        )

        self.episode_length_s = 20.0


@configclass
class UnitreeGo2StairsEnvCfg_PLAY(UnitreeGo2StairsEnvCfg):
    """Smaller deterministic scene for visualizing a trained stairs policy."""

    def __post_init__(self):
        super().__post_init__()

        self.scene.num_envs = 16
        self.scene.env_spacing = 2.5
        self.scene.terrain.max_init_terrain_level = None
        self.scene.terrain.terrain_generator = GO2_STAIR_TERRAINS_CFG
        if self.scene.terrain.terrain_generator is not None:
            self.scene.terrain.terrain_generator.num_rows = 5
            self.scene.terrain.terrain_generator.num_cols = 5
            self.scene.terrain.terrain_generator.curriculum = False

        self.observations.policy.enable_corruption = False
        self.events.base_external_force_torque = None
        self.events.push_robot = None

        # Make recorded videos easy to inspect: keep the showcased robot in a
        # deterministic uphill lane and follow it from behind/side.
        self.commands.base_velocity.ranges.lin_vel_x = (0.55, 0.55)
        self.commands.base_velocity.ranges.lin_vel_y = (0.0, 0.0)
        self.commands.base_velocity.ranges.ang_vel_z = (0.0, 0.0)
        self.commands.base_velocity.ranges.heading = (0.0, 0.0)
        self.events.reset_base.params = {
            "pose_range": {"x": (0.0, 0.0), "y": (0.0, 0.0), "yaw": (0.0, 0.0)},
            "velocity_range": {
                "x": (0.0, 0.0),
                "y": (0.0, 0.0),
                "z": (0.0, 0.0),
                "roll": (0.0, 0.0),
                "pitch": (0.0, 0.0),
                "yaw": (0.0, 0.0),
            },
        }
        self.viewer.origin_type = "asset_root"
        self.viewer.env_index = 0
        self.viewer.asset_name = "robot"
        self.viewer.eye = (-3.0, -2.0, 1.35)
        self.viewer.lookat = (0.75, 0.0, 0.25)
