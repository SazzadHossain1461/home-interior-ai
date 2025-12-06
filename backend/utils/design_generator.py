"""
Design generation utilities
"""
import numpy as np
import cv2
import logging
from typing import Dict, Tuple, List
from datetime import datetime

logger = logging.getLogger(__name__)


class DesignMetricsCalculator:
    """Calculate quality metrics for generated designs"""
    
    @staticmethod
    def calculate_color_harmony(image: np.ndarray) -> float:
        """
        Calculate color harmony score (0-1)
        Based on color distribution and complementary colors
        """
        try:
            # Get color distribution
            colors = image.reshape(-1, 3)
            unique, counts = np.unique(colors.reshape(-1), return_counts=True)
            
            # Calculate entropy (uniformity of color distribution)
            probabilities = counts / counts.sum()
            entropy = -np.sum(probabilities * np.log2(probabilities + 1e-10))
            
            # Normalize entropy to [0, 1]
            max_entropy = np.log2(len(unique))
            harmony_score = entropy / max_entropy if max_entropy > 0 else 0.5
            
            return float(np.clip(harmony_score, 0, 1))
        except Exception as e:
            logger.error(f"Error calculating color harmony: {e}")
            return 0.5
    
    @staticmethod
    def calculate_spatial_efficiency(furniture_layout: Dict) -> float:
        """
        Calculate spatial efficiency score (0-1)
        Based on furniture placement and spacing
        """
        try:
            if not furniture_layout or len(furniture_layout) == 0:
                return 0.3
            
            # Calculate average spacing between furniture
            positions = [(item['x'], item['y']) for item in furniture_layout.values()]
            
            if len(positions) < 2:
                return 0.7
            
            # Calculate pairwise distances
            distances = []
            for i in range(len(positions)):
                for j in range(i + 1, len(positions)):
                    dist = np.sqrt((positions[i][0] - positions[j][0]) ** 2 +
                                  (positions[i][1] - positions[j][1]) ** 2)
                    distances.append(dist)
            
            if not distances:
                return 0.5
            
            # Optimal spacing: not too close, not too far
            avg_distance = np.mean(distances)
            optimal_distance = 150  # pixels
            
            # Score based on proximity to optimal distance
            efficiency = 1.0 - abs(avg_distance - optimal_distance) / (optimal_distance * 2)
            
            return float(np.clip(efficiency, 0, 1))
        except Exception as e:
            logger.error(f"Error calculating spatial efficiency: {e}")
            return 0.5
    
    @staticmethod
    def calculate_cultural_authenticity(style: str, color_palette: List[Tuple]) -> float:
        """
        Calculate cultural authenticity score for Bangladeshi design
        """
        bangladeshi_colors = {
            'gold': (255, 215, 0),
            'brown': (139, 69, 19),
            'terracotta': (204, 78, 52),
            'cream': (255, 253, 208),
            'white': (255, 255, 255)
        }
        
        if style != 'traditional':
            base_score = 0.5
        else:
            base_score = 0.8
        
        # Check for presence of traditional colors
        color_matches = 0
        for color in color_palette:
            for traditional_color in bangladeshi_colors.values():
                # Calculate color distance
                distance = np.sqrt(sum((c1 - c2) ** 2 for c1, c2 in zip(color, traditional_color)))
                if distance < 50:  # Similar color
                    color_matches += 1
        
        color_score = min(color_matches / len(color_palette), 1.0) if color_palette else 0.5
        
        authenticity = (base_score + color_score) / 2
        return float(np.clip(authenticity, 0, 1))
    
    @staticmethod
    def calculate_overall_quality(color_harmony: float, spatial_efficiency: float,
                                 cultural_authenticity: float) -> float:
        """Calculate overall design quality score"""
        weights = {
            'color_harmony': 0.3,
            'spatial_efficiency': 0.35,
            'cultural_authenticity': 0.35
        }
        
        overall = (color_harmony * weights['color_harmony'] +
                  spatial_efficiency * weights['spatial_efficiency'] +
                  cultural_authenticity * weights['cultural_authenticity'])
        
        return float(np.clip(overall, 0, 1))


class DesignGenerator:
    """Main design generation pipeline"""
    
    def __init__(self, simclr_model=None, style_transfer_model=None, rl_optimizer=None):
        self.simclr_model = simclr_model
        self.style_transfer_model = style_transfer_model
        self.rl_optimizer = rl_optimizer
        self.metrics_calculator = DesignMetricsCalculator()
    
    def generate_design(self, image: np.ndarray, room_type: str, style: str,
                       apply_style_transfer: bool = True, optimize_layout: bool = True) -> Dict:
        """
        Generate complete interior design
        
        Args:
            image: room image (H, W, 3)
            room_type: type of room
            style: design style
            apply_style_transfer: whether to apply style transfer
            optimize_layout: whether to optimize furniture layout
        
        Returns:
            dict with generated design and metadata
        """
        try:
            start_time = datetime.now()
            
            result = {
                'success': True,
                'room_type': room_type,
                'style': style,
                'generated_image': image.copy(),
                'metadata': {}
            }
            
            # Step 1: Extract features using SimCLR
            if self.simclr_model:
                logger.info("Extracting features using SimCLR...")
                features = self.simclr_model.extract_features(image)
                result['metadata']['features_shape'] = features.shape
            
            # Step 2: Apply style transfer
            if apply_style_transfer and self.style_transfer_model:
                logger.info(f"Applying {style} style transfer...")
                result['generated_image'] = self.style_transfer_model.apply_style(
                    result['generated_image'], style=style
                )
            
            # Step 3: Optimize layout using RL
            if optimize_layout and self.rl_optimizer:
                logger.info("Optimizing room layout...")
                layout_result = self.rl_optimizer.optimize_layout(room_type)
                result['metadata']['furniture_layout'] = layout_result.get('layout', {})
            
            # Step 4: Calculate metrics
            logger.info("Calculating design metrics...")
            color_harmony = self.metrics_calculator.calculate_color_harmony(
                result['generated_image']
            )
            
            furniture_layout = result['metadata'].get('furniture_layout', {})
            spatial_efficiency = self.metrics_calculator.calculate_spatial_efficiency(
                furniture_layout
            )
            
            # Get dominant colors for authenticity check
            from utils.image_utils import get_dominant_colors
            dominant_colors = get_dominant_colors(result['generated_image'])
            
            cultural_authenticity = self.metrics_calculator.calculate_cultural_authenticity(
                style, dominant_colors
            )
            
            overall_quality = self.metrics_calculator.calculate_overall_quality(
                color_harmony, spatial_efficiency, cultural_authenticity
            )
            
            result['metrics'] = {
                'color_harmony': float(color_harmony),
                'spatial_efficiency': float(spatial_efficiency),
                'cultural_authenticity': float(cultural_authenticity),
                'overall_quality': float(overall_quality)
            }
            
            # Calculate processing time
            elapsed = (datetime.now() - start_time).total_seconds()
            result['processing_time'] = elapsed
            
            logger.info(f"Design generation completed in {elapsed:.2f}s")
            
            return result
            
        except Exception as e:
            logger.error(f"Error generating design: {e}")
            return {
                'success': False,
                'error': str(e),
                'generated_image': image,
                'metrics': {},
                'processing_time': 0
            }
