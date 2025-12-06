"""
Reinforcement Learning Models for Room Layout Optimization
Uses PPO (Proximal Policy Optimization) with Gymnasium environment
"""
import numpy as np
import torch
import torch.nn as nn
from typing import Dict, Tuple, Optional
from gymnasium import Env, spaces
import logging

logger = logging.getLogger(__name__)


class FurnitureObject:
    """Represents a furniture item in the room"""
    
    def __init__(self, obj_id: int, name: str, width: float, depth: float, x: float = 0, y: float = 0):
        self.id = obj_id
        self.name = name
        self.width = width
        self.depth = depth
        self.x = x
        self.y = y
        self.rotation = 0  # 0, 90, 180, 270 degrees
    
    def get_bounds(self) -> Tuple[float, float, float, float]:
        """Get bounding box (x1, y1, x2, y2)"""
        if self.rotation in [90, 270]:
            w, d = self.depth, self.width
        else:
            w, d = self.width, self.depth
        return (self.x - w/2, self.y - d/2, self.x + w/2, self.y + d/2)
    
    def collides_with(self, other: 'FurnitureObject') -> bool:
        """Check collision with another furniture"""
        x1_min, y1_min, x1_max, y1_max = self.get_bounds()
        x2_min, y2_min, x2_max, y2_max = other.get_bounds()
        
        return not (x1_max < x2_min or x2_max < x1_min or 
                   y1_max < y2_min or y2_max < y1_min)


class RoomLayoutEnvironment(Env):
    """Gymnasium environment for room layout optimization"""
    
    def __init__(
        self,
        room_width: float = 6.0,
        room_depth: float = 5.0,
        num_furniture: int = 5,
        furniture_types: Optional[Dict] = None
    ):
        super(RoomLayoutEnvironment, self).__init__()
        
        self.room_width = room_width
        self.room_depth = room_depth
        self.num_furniture = num_furniture
        
        # Default furniture types
        if furniture_types is None:
            self.furniture_types = {
                0: ('sofa', 2.5, 0.8),
                1: ('table', 1.0, 1.0),
                2: ('chair', 0.6, 0.6),
                3: ('bed', 2.0, 1.5),
                4: ('cabinet', 0.8, 0.4)
            }
        else:
            self.furniture_types = furniture_types
        
        # Action space: [furniture_id, x, y, rotation]
        self.action_space = spaces.Box(
            low=np.array([0, 0, 0, 0]),
            high=np.array([num_furniture - 1, room_width, room_depth, 3]),
            dtype=np.float32
        )
        
        # Observation space: positions, sizes, and orientations of all furniture
        obs_size = num_furniture * 5  # x, y, width, depth, rotation for each
        self.observation_space = spaces.Box(
            low=-np.inf,
            high=np.inf,
            shape=(obs_size,),
            dtype=np.float32
        )
        
        self.furniture = []
        self.reset()
    
    def reset(self):
        """Reset environment"""
        self.furniture = []
        self.step_count = 0
        self.max_steps = 100
        
        # Initialize furniture at random positions
        for i in range(self.num_furniture):
            if i in self.furniture_types:
                name, width, depth = self.furniture_types[i]
                x = np.random.uniform(width/2, self.room_width - width/2)
                y = np.random.uniform(depth/2, self.room_depth - depth/2)
                self.furniture.append(FurnitureObject(i, name, width, depth, x, y))
        
        return self._get_observation()
    
    def step(self, action: np.ndarray) -> Tuple[np.ndarray, float, bool, dict]:
        """Execute action and return (observation, reward, done, info)"""
        self.step_count += 1
        
        # Parse action
        furniture_id = int(action[0]) % self.num_furniture
        x = np.clip(action[1], 0, self.room_width)
        y = np.clip(action[2], 0, self.room_depth)
        rotation = int(action[3]) * 90
        
        # Update furniture position
        if furniture_id < len(self.furniture):
            self.furniture[furniture_id].x = x
            self.furniture[furniture_id].y = y
            self.furniture[furniture_id].rotation = rotation
        
        # Calculate reward
        reward = self._calculate_reward()
        
        done = self.step_count >= self.max_steps
        info = {
            'step': self.step_count,
            'collision_count': self._count_collisions()
        }
        
        return self._get_observation(), reward, done, info
    
    def _get_observation(self) -> np.ndarray:
        """Get current observation as numpy array"""
        obs = []
        for furniture in self.furniture:
            obs.extend([
                furniture.x / self.room_width,
                furniture.y / self.room_depth,
                furniture.width / self.room_width,
                furniture.depth / self.room_depth,
                furniture.rotation / 360
            ])
        return np.array(obs, dtype=np.float32)
    
    def _calculate_reward(self) -> float:
        """Calculate reward based on layout quality"""
        reward = 0.0
        
        # Penalize collisions
        collision_count = self._count_collisions()
        reward -= collision_count * 5.0
        
        # Reward for utilizing space efficiently
        space_utilization = self._calculate_space_utilization()
        reward += space_utilization * 2.0
        
        # Reward for maintaining distance from walls
        wall_distance_penalty = self._calculate_wall_distance_penalty()
        reward -= wall_distance_penalty
        
        return reward
    
    def _count_collisions(self) -> int:
        """Count collision pairs"""
        count = 0
        for i in range(len(self.furniture)):
            for j in range(i + 1, len(self.furniture)):
                if self.furniture[i].collides_with(self.furniture[j]):
                    count += 1
        return count
    
    def _calculate_space_utilization(self) -> float:
        """Calculate how well space is utilized"""
        total_area = self.room_width * self.room_depth
        furniture_area = sum(f.width * f.depth for f in self.furniture)
        return min(furniture_area / total_area, 1.0)
    
    def _calculate_wall_distance_penalty(self) -> float:
        """Penalize furniture too close to walls"""
        penalty = 0.0
        min_distance = 0.3
        
        for furniture in self.furniture:
            if furniture.x < min_distance or furniture.x > self.room_width - min_distance:
                penalty += 1.0
            if furniture.y < min_distance or furniture.y > self.room_depth - min_distance:
                penalty += 1.0
        
        return penalty


class PPOActor(nn.Module):
    """Policy network for PPO"""
    
    def __init__(self, state_dim: int, action_dim: int, hidden_dim: int = 256):
        super(PPOActor, self).__init__()
        self.net = nn.Sequential(
            nn.Linear(state_dim, hidden_dim),
            nn.ReLU(),
            nn.Linear(hidden_dim, hidden_dim),
            nn.ReLU(),
            nn.Linear(hidden_dim, action_dim),
            nn.Tanh()
        )
    
    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.net(x)


class PPOCritic(nn.Module):
    """Value network for PPO"""
    
    def __init__(self, state_dim: int, hidden_dim: int = 256):
        super(PPOCritic, self).__init__()
        self.net = nn.Sequential(
            nn.Linear(state_dim, hidden_dim),
            nn.ReLU(),
            nn.Linear(hidden_dim, hidden_dim),
            nn.ReLU(),
            nn.Linear(hidden_dim, 1)
        )
    
    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.net(x)


class LayoutOptimizer:
    """Wrapper for layout optimization using RL"""
    
    def __init__(
        self,
        room_width: float = 6.0,
        room_depth: float = 5.0,
        num_furniture: int = 5,
        device: str = 'cpu'
    ):
        self.device = torch.device(device)
        self.env = RoomLayoutEnvironment(room_width, room_depth, num_furniture)
        
        # Initialize networks
        state_dim = num_furniture * 5
        action_dim = 4
        
        self.actor = PPOActor(state_dim, action_dim).to(self.device)
        self.critic = PPOCritic(state_dim).to(self.device)
    
    def optimize_layout(self, initial_positions: Optional[np.ndarray] = None) -> Dict:
        """Optimize room layout"""
        obs = self.env.reset()
        
        total_reward = 0
        episode_length = 0
        collision_count = 0
        
        for step in range(100):
            # Get action from policy
            state = torch.FloatTensor(obs).to(self.device)
            with torch.no_grad():
                action = self.actor(state).cpu().numpy()
            
            # Step environment
            obs, reward, done, info = self.env.step(action)
            total_reward += reward
            episode_length += 1
            collision_count = info['collision_count']
            
            if done:
                break
        
        # Return optimized layout
        layout = []
        for furniture in self.env.furniture:
            layout.append({
                'id': furniture.id,
                'name': furniture.name,
                'x': furniture.x,
                'y': furniture.y,
                'rotation': furniture.rotation,
                'width': furniture.width,
                'depth': furniture.depth
            })
        
        return {
            'layout': layout,
            'total_reward': total_reward,
            'episode_length': episode_length,
            'collision_count': collision_count,
            'efficiency': self.env._calculate_space_utilization()
        }
