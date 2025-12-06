"""
Script to train RL model for furniture placement optimization
"""

import os
import sys
import argparse
import logging
import numpy as np
from stable_baselines3 import PPO
from stable_baselines3.common.vec_env import DummyVecEnv
from gymnasium import Env, spaces

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class FurniturePlacementEnv(Env):
    """Gymnasium environment for furniture placement"""
    
    def __init__(self, room_config=None, max_steps=50):
        super(FurniturePlacementEnv, self).__init__()
        
        self.max_steps = max_steps
        self.current_step = 0
        
        # Room configuration
        if room_config is None:
            room_config = {
                'width': 5.0,
                'height': 6.0,
                'area': 30.0
            }
        self.room_config = room_config
        
        # Furniture list
        self.furniture_list = []
        
        # Action space: [furniture_type, x, y, width, height]
        # 0-5: furniture type, 6-7: position (normalized), 8-9: size (normalized)
        self.action_space = spaces.Box(low=0, high=1, shape=(5,), dtype=np.float32)
        
        # Observation space
        self.observation_space = spaces.Box(
            low=0, high=1,
            shape=(10,),  # Room area, furniture count, utilization, etc.
            dtype=np.float32
        )
        
    def reset(self, seed=None):
        super().reset(seed=seed)
        self.current_step = 0
        self.furniture_list = []
        return self._get_obs(), {}
    
    def _get_obs(self):
        """Get observation"""
        utilization = self._calculate_utilization()
        obs = np.array([
            self.room_config['width'] / 10.0,
            self.room_config['height'] / 10.0,
            len(self.furniture_list) / 20.0,
            utilization,
            self.current_step / self.max_steps,
            0, 0, 0, 0, 0  # Padding
        ], dtype=np.float32)
        return obs
    
    def _calculate_utilization(self):
        """Calculate room utilization"""
        total_area = sum([f[3] * f[4] for f in self.furniture_list])
        return min(total_area / self.room_config['area'], 1.0)
    
    def step(self, action):
        self.current_step += 1
        
        # Execute action
        furniture_type = int(action[0] * 5)
        x = action[1] * self.room_config['width']
        y = action[2] * self.room_config['height']
        width = action[3] * 2.0 + 0.5
        height = action[4] * 2.0 + 0.5
        
        # Check if furniture fits
        if x + width <= self.room_config['width'] and y + height <= self.room_config['height']:
            self.furniture_list.append((furniture_type, x, y, width, height))
            reward = 1.0
        else:
            reward = -0.5
        
        # Reward for good utilization
        utilization = self._calculate_utilization()
        if 0.6 <= utilization <= 0.8:
            reward += 2.0
        elif utilization > 0.8:
            reward -= 1.0
        
        done = self.current_step >= self.max_steps
        
        return self._get_obs(), float(reward), done, False, {}


def train_rl_model(args):
    """Train RL model for furniture placement"""
    
    logger.info("Creating furniture placement environment...")
    env = DummyVecEnv([
        lambda: FurniturePlacementEnv(max_steps=args.max_steps)
        for _ in range(args.num_envs)
    ])
    
    logger.info("Initializing PPO model...")
    model = PPO(
        'MlpPolicy',
        env,
        learning_rate=args.learning_rate,
        n_steps=args.n_steps,
        batch_size=args.batch_size,
        n_epochs=args.n_epochs,
        verbose=1
    )
    
    logger.info(f"Starting training for {args.total_timesteps} timesteps...")
    model.learn(total_timesteps=args.total_timesteps)
    
    # Save model
    save_path = os.path.join(args.output_dir, 'ppo_furniture_placement.zip')
    model.save(save_path)
    logger.info(f"Model saved to {save_path}")
    
    env.close()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Train RL model for furniture placement')
    parser.add_argument('--total-timesteps', type=int, default=100000, help='Total training timesteps')
    parser.add_argument('--num-envs', type=int, default=4, help='Number of parallel environments')
    parser.add_argument('--learning-rate', type=float, default=1e-3, help='Learning rate')
    parser.add_argument('--batch-size', type=int, default=64, help='Batch size')
    parser.add_argument('--n-steps', type=int, default=2048, help='Number of steps to collect per update')
    parser.add_argument('--n-epochs', type=int, default=10, help='Number of epochs for optimization')
    parser.add_argument('--max-steps', type=int, default=50, help='Max steps per episode')
    parser.add_argument('--output-dir', type=str, default='ml_models', help='Output directory for models')
    
    args = parser.parse_args()
    
    # Create output directory
    os.makedirs(args.output_dir, exist_ok=True)
    
    # Train model
    train_rl_model(args)
