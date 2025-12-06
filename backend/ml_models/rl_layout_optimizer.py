"""
Reinforcement Learning for Room Layout Optimization
"""

import numpy as np
from typing import Dict, List, Tuple
import gymnasium as gym
from gymnasium import spaces


class RoomLayoutEnvironment(gym.Env):
    """
    Custom Gymnasium environment for optimizing room furniture layout
    """
    
    def __init__(self, room_width: float = 5.0, room_height: float = 4.0, 
                 room_type: str = 'living_room'):
        """
        Initialize room layout environment
        Args:
            room_width: Room width in meters
            room_height: Room height in meters
            room_type: Type of room (living_room, bedroom, kitchen, dining_room)
        """
        super(RoomLayoutEnvironment, self).__init__()
        
        self.room_width = room_width
        self.room_height = room_height
        self.room_type = room_type
        self.episode_step = 0
        self.max_steps = 100
        
        # Furniture definitions (width, height, category)
        self.furniture_db = {
            'sofa': (2.0, 0.8, 'seating'),
            'chair': (0.8, 0.8, 'seating'),
            'table': (1.0, 1.0, 'table'),
            'bed': (1.5, 2.0, 'bed'),
            'desk': (1.2, 0.6, 'workspace'),
            'shelf': (0.4, 1.5, 'storage'),
            'lamp': (0.3, 0.3, 'lighting'),
            'plant': (0.3, 0.5, 'decor')
        }
        
        # Action space: 8 furniture items, positions (x, y), and rotations
        self.action_space = spaces.Box(
            low=np.array([0, 0, 0, 0]),
            high=np.array([len(self.furniture_db), room_width, room_height, 4]),
            dtype=np.float32
        )
        
        # Observation space: current layout configuration
        self.observation_space = spaces.Box(
            low=0,
            high=1,
            shape=(room_width * room_height,),
            dtype=np.float32
        )
        
        self.furniture_positions = []
        self.layout_map = np.zeros((int(room_height * 10), int(room_width * 10)))
    
    def reset(self, seed=None):
        """Reset environment"""
        super().reset(seed=seed)
        self.furniture_positions = []
        self.layout_map = np.zeros((int(self.room_height * 10), int(self.room_width * 10)))
        self.episode_step = 0
        return self._get_observation(), {}
    
    def step(self, action):
        """Execute one step in environment"""
        self.episode_step += 1
        
        # Parse action
        furniture_idx = int(action[0]) % len(self.furniture_db)
        x = action[1]
        y = action[2]
        rotation = int(action[3]) % 4
        
        furniture_name = list(self.furniture_db.keys())[furniture_idx]
        furniture_size = self.furniture_db[furniture_name]
        
        # Check if placement is valid
        valid, _ = self._check_collision(x, y, furniture_size, rotation)
        
        reward = 0
        done = False
        truncated = False
        info = {}
        
        if valid:
            # Place furniture
            self.furniture_positions.append({
                'name': furniture_name,
                'x': x,
                'y': y,
                'rotation': rotation,
                'size': furniture_size
            })
            reward = self._calculate_reward(furniture_name, x, y)
        else:
            reward = -1.0
        
        # Check termination
        if self.episode_step >= self.max_steps:
            done = True
        
        return self._get_observation(), reward, done, truncated, info
    
    def _check_collision(self, x: float, y: float, size: Tuple, 
                         rotation: int) -> Tuple[bool, List]:
        """Check if furniture placement collides with existing items"""
        width, height = size[:2]
        
        # Adjust dimensions based on rotation
        if rotation % 2 == 1:
            width, height = height, width
        
        # Check room boundaries
        if x + width > self.room_width or y + height > self.room_height or x < 0 or y < 0:
            return False, []
        
        # Check collisions with other furniture
        for furniture in self.furniture_positions:
            f_x, f_y = furniture['x'], furniture['y']
            f_width, f_height = furniture['size'][:2]
            
            # Simple AABB collision detection
            if (x < f_x + f_width and x + width > f_x and
                y < f_y + f_height and y + height > f_y):
                return False, []
        
        return True, [x, y, width, height]
    
    def _calculate_reward(self, furniture_name: str, x: float, y: float) -> float:
        """Calculate reward for furniture placement"""
        reward = 1.0
        
        # Bonus for strategic placement
        if furniture_name == 'sofa':
            # Prefer against wall
            if x < 0.5 or x > self.room_width - 2.5:
                reward += 0.5
        
        elif furniture_name == 'table':
            # Prefer center
            if abs(x - self.room_width / 2) < 1.0:
                reward += 0.3
        
        elif furniture_name == 'bed':
            # Prefer corner
            if (x < 1.0 or x > self.room_width - 2.0) and (y < 1.0 or y > self.room_height - 2.5):
                reward += 0.5
        
        return reward
    
    def _get_observation(self):
        """Get current observation"""
        obs = self.layout_map.flatten()
        obs = obs / (obs.max() + 1e-5)  # Normalize
        return obs[:self.observation_space.shape[0]].astype(np.float32)
    
    def render(self):
        """Render current layout"""
        layout = np.zeros((int(self.room_height * 10), int(self.room_width * 10), 3), dtype=np.uint8)
        
        # Draw room
        cv2.rectangle(layout, (0, 0), 
                     (int(self.room_width * 10), int(self.room_height * 10)),
                     (255, 255, 255), 2)
        
        # Draw furniture
        for furniture in self.furniture_positions:
            x = int(furniture['x'] * 10)
            y = int(furniture['y'] * 10)
            w = int(furniture['size'][0] * 10)
            h = int(furniture['size'][1] * 10)
            
            color = (100, 150, 200)
            cv2.rectangle(layout, (x, y), (x + w, y + h), color, -1)
            cv2.putText(layout, furniture['name'][:3], (x, y + 15),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.3, (255, 255, 255))
        
        return layout


class LayoutOptimizer:
    """Optimize room layout using RL"""
    
    def __init__(self, room_type: str = 'living_room'):
        self.room_type = room_type
        self.env = RoomLayoutEnvironment(room_type=room_type)
    
    def optimize_layout(self, iterations: int = 50) -> List[Dict]:
        """
        Optimize room layout
        Args:
            iterations: Number of optimization iterations
        Returns:
            List of optimized furniture placements
        """
        best_layout = []
        best_reward = -np.inf
        
        for _ in range(iterations):
            observation, _ = self.env.reset()
            total_reward = 0
            
            for step in range(self.env.max_steps):
                # Random action (can be replaced with trained policy)
                action = self.env.action_space.sample()
                observation, reward, done, truncated, _ = self.env.step(action)
                total_reward += reward
                
                if done or truncated:
                    break
            
            if total_reward > best_reward:
                best_reward = total_reward
                best_layout = [f.copy() for f in self.env.furniture_positions]
        
        return best_layout

# Import cv2 at module level for rendering
try:
    import cv2
except ImportError:
    pass
