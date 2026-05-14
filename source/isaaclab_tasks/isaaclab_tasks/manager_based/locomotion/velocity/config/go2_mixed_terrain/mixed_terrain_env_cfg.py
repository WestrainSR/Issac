# Copyright (c) 2022-2026, The Isaac Lab Project Developers.
# SPDX-License-Identifier: BSD-3-Clause

"""Unitree Go2 mixed slope and stair environment configuration."""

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


GO2_MIXED_TERRAINS_CFG = TerrainGeneratorCfg(
    size=(8.0, 8.0),
    border_width=20.0,
    num_rows=12,
    num_cols=24,
    horizontal_scale=0.1,
    vertical_scale=0.005,
    slope_threshold=0.75,
    difficulty_range=(0.0, 1.0),
    use_cache=False,
    sub_terrains={
        "up_stairs": terrain_gen.MeshInvertedPyramidStairsTerrainCfg(
            proportion=0.24,
            step_height_range=(0.035, 0.18),
            step_width=0.35,
            platform_width=1.6,
            border_width=1.0,
            holes=False,
        ),
        "down_stairs": terrain_gen.MeshPyramidStairsTerrainCfg(
            proportion=0.24,
            step_height_range=(0.035, 0.16),
            step_width=0.35,
            platform_width=1.6,
            border_width=1.0,
            holes=False,
        ),
        "up_slope": terrain_gen.HfInvertedPyramidSlopedTerrainCfg(
            proportion=0.22,
            slope_range=(0.03, 0.38),
            platform_width=1.6,
            border_width=0.25,
        ),
        "down_slope": terrain_gen.HfPyramidSlopedTerrainCfg(
            proportion=0.22,
            slope_range=(0.03, 0.38),
            platform_width=1.6,
            border_width=0.25,
        ),
        "flat_transition": terrain_gen.MeshPlaneTerrainCfg(proportion=0.08),
    },
)
"""Terrain curriculum with uphill/downhill ramps and upstairs/downstairs."""


@configclass
class UnitreeGo2MixedTerrainEnvCfg(UnitreeGo2RoughEnvCfg):
    """Go2 velocity task tuned for stable movement on slopes and stairs."""

    def __post_init__(self):
        super().__post_init__()

        self.scene.terrain.terrain_generator = GO2_MIXED_TERRAINS_CFG
        self.scene.terrain.terrain_generator.curriculum = True
        self.scene.terrain.max_init_terrain_level = 2

        # Positive body-frame x velocity plus a random world heading makes the
        # robot move outward from the center: uphill/downhill depends on terrain type.
        self.commands.base_velocity.ranges.lin_vel_x = (0.22, 0.78)
        self.commands.base_velocity.ranges.lin_vel_y = (-0.06, 0.06)
        self.commands.base_velocity.ranges.ang_vel_z = (-0.18, 0.18)
        self.commands.base_velocity.ranges.heading = (-math.pi, math.pi)
        self.commands.base_velocity.rel_standing_envs = 0.0
        self.commands.base_velocity.rel_heading_envs = 1.0
        self.commands.base_velocity.heading_control_stiffness = 0.90

        # Keep the same scan shape as the stair baseline so we can warm-start
        # from the trained stair checkpoint without changing observation size.
        self.scene.height_scanner.pattern_cfg.size = [2.0, 1.2]
        self.scene.height_scanner.pattern_cfg.resolution = 0.1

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
        self.events.physics_material.params["static_friction_range"] = (0.70, 1.25)
        self.events.physics_material.params["dynamic_friction_range"] = (0.50, 1.05)
        self.events.add_base_mass.params["mass_distribution_params"] = (-0.5, 1.5)

        self.rewards.track_lin_vel_xy_exp.weight = 1.9
        self.rewards.track_lin_vel_xy_exp.params["std"] = math.sqrt(0.20)
        self.rewards.track_ang_vel_z_exp.weight = 0.30
        self.rewards.lin_vel_z_l2.weight = -2.0
        self.rewards.ang_vel_xy_l2.weight = -0.14
        self.rewards.feet_air_time.weight = 0.024
        self.rewards.feet_air_time.params["threshold"] = 0.30
        self.rewards.action_rate_l2.weight = -0.014
        self.rewards.dof_torques_l2.weight = -0.00012
        self.rewards.dof_acc_l2.weight = -2.6e-7
        self.rewards.flat_orientation_l2.weight = -0.04
        self.rewards.dof_pos_limits.weight = -0.12
        self.rewards.dof_vel_l2 = RewTerm(func=mdp.joint_vel_l2, weight=-8.0e-5)
        self.rewards.joint_power_l1 = RewTerm(func=mdp.joint_power_l1, weight=-2.5e-5)
        self.rewards.action_l2 = RewTerm(func=mdp.action_l2, weight=-0.002)
        self.rewards.excessive_base_tilt_l2 = RewTerm(
            func=mdp.excessive_base_tilt_l2,
            weight=-1.2,
            params={"threshold": 0.42},
        )
        self.rewards.base_height_l2 = RewTerm(
            func=mdp.base_height_l2,
            weight=-0.04,
            params={
                "target_height": 0.34,
                "sensor_cfg": SceneEntityCfg("height_scanner"),
            },
        )
        self.rewards.feet_slide = RewTerm(
            func=mdp.feet_slide,
            weight=-0.08,
            params={
                "sensor_cfg": SceneEntityCfg("contact_forces", body_names=".*_foot"),
                "asset_cfg": SceneEntityCfg("robot", body_names=".*_foot"),
            },
        )
        self.rewards.undesired_contacts = RewTerm(
            func=mdp.undesired_contacts,
            weight=-0.35,
            params={
                "sensor_cfg": SceneEntityCfg("contact_forces", body_names=".*_(thigh|calf)"),
                "threshold": 1.5,
            },
        )
        self.rewards.termination_penalty = RewTerm(func=mdp.is_terminated, weight=-5.0)

        self.episode_length_s = 20.0


@configclass
class UnitreeGo2MixedTerrainEnvCfg_PLAY(UnitreeGo2MixedTerrainEnvCfg):
    """Smaller scene for visualizing a trained mixed-terrain policy."""

    def __post_init__(self):
        super().__post_init__()

        self.scene.num_envs = 32
        self.scene.env_spacing = 2.5
        self.scene.terrain.max_init_terrain_level = None
        self.scene.terrain.terrain_generator = GO2_MIXED_TERRAINS_CFG
        if self.scene.terrain.terrain_generator is not None:
            self.scene.terrain.terrain_generator.num_rows = 4
            self.scene.terrain.terrain_generator.num_cols = 8
            self.scene.terrain.terrain_generator.curriculum = True

        self.observations.policy.enable_corruption = False
        self.events.base_external_force_torque = None
        self.events.push_robot = None

        self.commands.base_velocity.ranges.lin_vel_x = (0.55, 0.55)
        self.commands.base_velocity.ranges.lin_vel_y = (0.0, 0.0)
        self.commands.base_velocity.ranges.ang_vel_z = (0.0, 0.0)
        self.commands.base_velocity.ranges.heading = (-math.pi, math.pi)
        self.events.reset_base.params = {
            "pose_range": {"x": (0.0, 0.0), "y": (0.0, 0.0), "yaw": (-3.14, 3.14)},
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
