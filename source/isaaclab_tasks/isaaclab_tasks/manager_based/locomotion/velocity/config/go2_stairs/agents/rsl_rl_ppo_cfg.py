# Copyright (c) 2022-2026, The Isaac Lab Project Developers.
# SPDX-License-Identifier: BSD-3-Clause

from isaaclab.utils import configclass
from isaaclab_tasks.manager_based.locomotion.velocity.config.go2.agents.rsl_rl_ppo_cfg import (
    UnitreeGo2RoughPPORunnerCfg,
)


@configclass
class UnitreeGo2StairsPPORunnerCfg(UnitreeGo2RoughPPORunnerCfg):
    """PPO settings for a Go2 policy specialized on stair climbing."""

    def __post_init__(self):
        super().__post_init__()

        self.experiment_name = "unitree_go2_stairs"
        self.run_name = ""
        self.max_iterations = 3000
        self.save_interval = 50
        self.num_steps_per_env = 24

        # Keep the rough-terrain network size. Stairs need the height scan,
        # but a recurrent policy is not required for the first robust baseline.
        self.policy.actor_hidden_dims = [512, 256, 128]
        self.policy.critic_hidden_dims = [512, 256, 128]
        self.policy.activation = "elu"

        self.algorithm.learning_rate = 1.0e-3
        self.algorithm.entropy_coef = 0.01
        self.algorithm.desired_kl = 0.01
