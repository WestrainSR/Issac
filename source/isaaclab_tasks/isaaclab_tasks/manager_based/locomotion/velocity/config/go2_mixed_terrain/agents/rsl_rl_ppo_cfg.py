# Copyright (c) 2022-2026, The Isaac Lab Project Developers.
# SPDX-License-Identifier: BSD-3-Clause

from isaaclab.utils import configclass
from isaaclab_tasks.manager_based.locomotion.velocity.config.go2.agents.rsl_rl_ppo_cfg import (
    UnitreeGo2RoughPPORunnerCfg,
)


@configclass
class UnitreeGo2MixedTerrainPPORunnerCfg(UnitreeGo2RoughPPORunnerCfg):
    """PPO settings for Go2 mixed slope/stair locomotion."""

    def __post_init__(self):
        super().__post_init__()

        self.experiment_name = "unitree_go2_mixed_terrain"
        self.run_name = ""
        self.max_iterations = 8000
        self.save_interval = 100
        self.num_steps_per_env = 32

        # Same architecture as the stair baseline so a trained stairs policy can
        # be used as a warm start for the broader terrain curriculum.
        self.policy.init_noise_std = 0.8
        self.policy.actor_hidden_dims = [512, 256, 128]
        self.policy.critic_hidden_dims = [512, 256, 128]
        self.policy.activation = "elu"

        self.algorithm.learning_rate = 6.0e-4
        self.algorithm.entropy_coef = 0.006
        self.algorithm.desired_kl = 0.008
