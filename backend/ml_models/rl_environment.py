"""
Reinforcement Learning Environment for Room Layout Optimization
PPO-based furniture placement optimization
"""

import numpy as np
from typing import Tuple, Dict, List, Any
from dataclasses import dataclass
import gymnasium as gym
from gymnasium import spaces


@dataclass
class RoomConfig:
    """Configuration for room environment"""
    room_width: float = 5.0
    room_height: float = 5.0
    num_furniture_items: int = 5
    furniture_types: List[str] = None
    
    def __post_init__(self):
        if self.furniture_types is None:
            self.furniture_types = ['sofa', 'table', 'chair', 'shelf', 'lamp']


class RoomLayoutEnvironment(gym.Env):
    """
    Gymnasium environment for room layout optimization
    State: Room configuration with furniture positions
    Action: Move furniture or adjust placement
    Reward: Optimality score based on design principles
    """
    
    metadata = {'render_modes': ['human', 'rgb_array']}
    
    def __init__(self, room_config: RoomConfig = None):
        super().__init__()
        self.config = room_config or RoomConfig()
        
        # Action space: (furniture_id, x, y, rotation)
        self.action_space = spaces.Box(
            low=np.array([0, 0, 0, 0]),
            high=np.array([
                self.config.num_furniture_items - 1,
                self.config.room_width,
                self.config.room_height,
                360
            ]),
            shape=(4,),
            dtype=np.float32
        )
        
        # Observation space: flattened room state
        # (furniture positions, rotations, room dims, etc.)
        obs_size = self.config.num_furniture_items * 3 + 4
        self.observation_space = spaces.Box(
            low=0,
            high=255,
            shape=(obs_size,),
            dtype=np.float32
        )
        
        self.furniture_positions = np.zeros((self.config.num_furniture_items, 3))
        self.reset()
    
    def reset(self, seed=None):
        """Reset environment"""
        super().reset(seed=seed)
        
        # Initialize random furniture positions
        for i in range(self.config.num_furniture_items):
            self.furniture_positions[i, 0] = np.random.uniform(0, self.config.room_width)
            self.furniture_positions[i, 1] = np.random.uniform(0, self.config.room_height)
            self.furniture_positions[i, 2] = np.random.uniform(0, 360)
        
        return self._get_observation(), {}
    
    def step(self, action: np.ndarray) -> Tuple[np.ndarray, float, bool, bool, Dict]:
        """
        Execute one step
        action: [furniture_id, x, y, rotation]
        """
        furniture_id = int(action[0] % self.config.num_furniture_items)
        
        # Update furniture position
        self.furniture_positions[furniture_id, 0] = np.clip(action[1], 0, self.config.room_width)
        self.furniture_positions[furniture_id, 1] = np.clip(action[2], 0, self.config.room_height)
        self.furniture_positions[furniture_id, 2] = action[3] % 360
        
        # Calculate reward based on layout quality
        reward = self._calculate_reward()
        
        # Check if done (fixed number of steps)
        done = False
        
        return self._get_observation(), reward, done, False, {}
    
    def _calculate_reward(self) -> float:
        """
        Calculate reward based on design principles
        - Furniture spacing
        - Symmetry
        - Accessibility
        - Traffic flow
        """
        reward = 0.0
        
        # Reward for proper spacing
        for i in range(self.config.num_furniture_items):
            for j in range(i + 1, self.config.num_furniture_items):
                dist = np.sqrt(
                    (self.furniture_positions[i, 0] - self.furniture_positions[j, 0])**2 +
                    (self.furniture_positions[i, 1] - self.furniture_positions[j, 1])**2
                )
                # Optimal distance: 1-2 meters
                if 1.0 <= dist <= 2.0:
                    reward += 0.5
        
        # Reward for utilizing space
        center_x = self.config.room_width / 2
        center_y = self.config.room_height / 2
        for pos in self.furniture_positions:
            dist_to_center = np.sqrt((pos[0] - center_x)**2 + (pos[1] - center_y)**2)
            if dist_to_center < 1.5:
                reward += 0.2
        
        # Penalty for overlapping
        for i in range(self.config.num_furniture_items):
            for j in range(i + 1, self.config.num_furniture_items):
                dist = np.sqrt(
                    (self.furniture_positions[i, 0] - self.furniture_positions[j, 0])**2 +
                    (self.furniture_positions[i, 1] - self.furniture_positions[j, 1])**2
                )
                if dist < 0.5:
                    reward -= 1.0
        
        # Reward for balanced distribution
        std_x = np.std(self.furniture_positions[:, 0])
        std_y = np.std(self.furniture_positions[:, 1])
        if 1.0 <= std_x <= 2.0 and 1.0 <= std_y <= 2.0:
            reward += 0.3
        
        return reward
    
    def _get_observation(self) -> np.ndarray:
        """Get current observation"""
        obs = np.concatenate([
            self.furniture_positions.flatten(),
            np.array([self.config.room_width, self.config.room_height, 0, 0])
        ])
        return obs.astype(np.float32)
    
    def render(self):
        """Render environment"""
        pass


class RLModelManager:
    """Manages RL model training and inference"""
    
    def __init__(self, room_config: RoomConfig = None):
        self.env = RoomLayoutEnvironment(room_config)
        self.room_config = room_config or RoomConfig()
        self.policy = None
    
    def train(self, total_timesteps: int = 10000):
        """Train PPO agent"""
        from stable_baselines3 import PPO
        
        self.policy = PPO(
            'MlpPolicy',
            self.env,
            verbose=1,
            learning_rate=3e-4,
            n_steps=2048,
            batch_size=64,
            n_epochs=10
        )
        
        self.policy.learn(total_timesteps=total_timesteps)
        return self.policy
    
    def optimize_layout(self, initial_positions: np.ndarray) -> np.ndarray:
        """
        Optimize furniture layout
        Returns optimized positions
        """
        if self.policy is None:
            return initial_positions
        
        obs, _ = self.env.reset()
        self.env.furniture_positions = initial_positions.copy()
        
        optimized_positions = initial_positions.copy()
        total_reward = 0
        
        for _ in range(100):  # Run for 100 steps
            action, _ = self.policy.predict(obs, deterministic=True)
            obs, reward, done, _, _ = self.env.step(action)
            total_reward += reward
            if done:
                break
        
        return self.env.furniture_positions, total_reward
    
    def save_model(self, path: str):
        """Save trained model"""
        if self.policy:
            self.policy.save(path)
    
    def load_model(self, path: str):
        """Load trained model"""
        from stable_baselines3 import PPO
        self.policy = PPO.load(path)


def create_rl_manager(room_config: RoomConfig = None) -> RLModelManager:
    """Factory function to create RL manager"""
    return RLModelManager(room_config)
