import numpy as np
import gymnasium as gym
from gymnasium import spaces
from stable_baselines3 import PPO
from stable_baselines3.common.vec_env import DummyVecEnv

class RoomLayoutEnvironment(gym.Env):
    """
    Reinforcement Learning environment for room layout optimization
    """
    
    def __init__(self, room_dimensions=(10, 10), max_furniture=5):
        super(RoomLayoutEnvironment, self).__init__()
        
        self.room_dimensions = room_dimensions
        self.max_furniture = max_furniture
        self.grid_size = 50  # 50x50 grid representation
        
        # Action space: [furniture_type, x_position, y_position, rotation]
        self.action_space = spaces.MultiDiscrete([
            max_furniture,  # furniture type
            self.grid_size,  # x position
            self.grid_size,  # y position
            4  # rotation (0, 90, 180, 270 degrees)
        ])
        
        # Observation space: current room layout
        self.observation_space = spaces.Box(
            low=0, high=max_furniture,
            shape=(self.grid_size, self.grid_size),
            dtype=np.int32
        )
        
        self.reset()
    
    def reset(self, seed=None):
        super().reset(seed=seed)
        self.room_layout = np.zeros((self.grid_size, self.grid_size), dtype=np.int32)
        self.furniture_placed = 0
        self.placed_furniture = []
        
        return self.room_layout, {}
    
    def step(self, action):
        furniture_type, x, y, rotation = action
        
        # Convert grid coordinates to room coordinates
        room_x = (x / self.grid_size) * self.room_dimensions[0]
        room_y = (y / self.grid_size) * self.room_dimensions[1]
        
        # Check if position is valid (not occupied, within bounds)
        if self._is_valid_position(furniture_type, x, y, rotation):
            # Place furniture
            self._place_furniture(furniture_type, x, y, rotation)
            reward = self._calculate_reward()
            self.furniture_placed += 1
        else:
            reward = -10  # Penalty for invalid placement
        
        # Check if episode is done
        done = self.furniture_placed >= self.max_furniture
        
        # Calculate additional reward based on design principles
        if done:
            reward += self._evaluate_final_layout()
        
        return self.room_layout, reward, done, False, {}
    
    def _is_valid_position(self, furniture_type, x, y, rotation):
        """Check if furniture can be placed at the given position"""
        # Simple collision detection
        furniture_size = self._get_furniture_size(furniture_type)
        
        for dx in range(furniture_size[0]):
            for dy in range(furniture_size[1]):
                new_x = x + dx
                new_y = y + dy
                
                if (new_x >= self.grid_size or new_y >= self.grid_size or
                    new_x < 0 or new_y < 0 or
                    self.room_layout[new_x, new_y] != 0):
                    return False
        
        return True
    
    def _get_furniture_size(self, furniture_type):
        """Get size of furniture type in grid units"""
        sizes = {
            0: (3, 2),  # Sofa
            1: (2, 2),  # Chair
            2: (4, 2),  # Table
            3: (1, 1),  # Lamp
            4: (2, 1)   # TV Stand
        }
        return sizes.get(furniture_type, (2, 2))
    
    def _place_furniture(self, furniture_type, x, y, rotation):
        """Place furniture on the grid"""
        furniture_size = self._get_furniture_size(furniture_type)
        
        for dx in range(furniture_size[0]):
            for dy in range(furniture_size[1]):
                new_x = x + dx
                new_y = y + dy
                if 0 <= new_x < self.grid_size and 0 <= new_y < self.grid_size:
                    self.room_layout[new_x, new_y] = furniture_type + 1
        
        self.placed_furniture.append({
            'type': furniture_type,
            'position': (x, y),
            'rotation': rotation,
            'size': furniture_size
        })
    
    def _calculate_reward(self):
        """Calculate immediate reward for placing furniture"""
        # Basic reward for successful placement
        reward = 5
        
        # Bonus for placing near walls (efficient space usage)
        if self._is_near_wall():
            reward += 2
        
        return reward
    
    def _is_near_wall(self):
        """Check if recently placed furniture is near a wall"""
        if not self.placed_furniture:
            return False
        
        last_furniture = self.placed_furniture[-1]
        x, y = last_furniture['position']
        
        # Check proximity to walls (grid boundaries)
        near_wall = (x < 5 or x > self.grid_size - 5 or 
                    y < 5 or y > self.grid_size - 5)
        
        return near_wall
    
    def _evaluate_final_layout(self):
        """Evaluate the final room layout based on design principles"""
        reward = 0
        
        # Check for clear pathways (empty rows/columns)
        empty_rows = np.sum(self.room_layout == 0, axis=1)
        empty_cols = np.sum(self.room_layout == 0, axis=0)
        
        # Reward for clear pathways
        reward += np.sum(empty_rows > self.grid_size * 0.3) * 5
        reward += np.sum(empty_cols > self.grid_size * 0.3) * 5
        
        # Check for balanced distribution
        furniture_density = np.sum(self.room_layout > 0) / (self.grid_size ** 2)
        if 0.3 <= furniture_density <= 0.7:
            reward += 10  # Good balance
        
        # Check for variety in furniture types
        unique_types = len(set(f['type'] for f in self.placed_furniture))
        reward += unique_types * 3
        
        return reward

class RoomLayoutOptimizer:
    """
    Room layout optimizer using reinforcement learning
    """
    
    def __init__(self, model_path=None):
        self.env = DummyVecEnv([lambda: RoomLayoutEnvironment()])
        self.model = PPO('MlpPolicy', self.env, verbose=1)
        
        if model_path and os.path.exists(model_path):
            self.model = PPO.load(model_path, env=self.env)
    
    def train(self, timesteps=10000):
        """Train the RL model"""
        print(f"Training model for {timesteps} timesteps...")
        self.model.learn(total_timesteps=timesteps)
        print("Training completed!")
    
    def optimize_layout(self, room_dimensions, furniture_types):
        """
        Optimize room layout for given dimensions and furniture
        """
        # Reset environment with specific parameters
        obs = self.env.reset()
        
        # Place furniture sequentially
        layout_suggestions = []
        
        for furniture_type in furniture_types:
            action, _ = self.model.predict(obs)
            obs, reward, done, info = self.env.step(action)
            
            # Extract placement information
            placement = {
                'furniture_type': furniture_type,
                'position': self.env.envs[0].placed_furniture[-1]['position'],
                'rotation': self.env.envs[0].placed_furniture[-1]['rotation'],
                'reward': reward
            }
            layout_suggestions.append(placement)
        
        return layout_suggestions
    
    def save_model(self, path):
        """Save the trained model"""
        self.model.save(path)
        print(f"Model saved to {path}")
    
    def evaluate_layout(self, layout):
        """Evaluate a given room layout"""
        # Custom evaluation logic based on design principles
        score = 0
        
        # Check for traffic flow
        score += self._evaluate_traffic_flow(layout)
        
        # Check for functional zones
        score += self._evaluate_functional_zones(layout)
        
        # Check for aesthetic balance
        score += self._evaluate_aesthetic_balance(layout)
        
        return score
    
    def _evaluate_traffic_flow(self, layout):
        """Evaluate traffic flow in the room"""
        score = 0
        # Implement traffic flow evaluation logic
        return score
    
    def _evaluate_functional_zones(self, layout):
        """Evaluate functional zoning"""
        score = 0
        # Implement functional zone evaluation logic
        return score
    
    def _evaluate_aesthetic_balance(self, layout):
        """Evaluate aesthetic balance"""
        score = 0
        # Implement aesthetic balance evaluation logic
        return score