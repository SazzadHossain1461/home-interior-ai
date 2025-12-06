"""
Bangladeshi color palette utilities
"""

import cv2
import numpy as np
import logging

logger = logging.getLogger(__name__)


class BanglaColorPalette:
    """Bangladeshi traditional color palettes"""
    
    # Traditional colors
    COLORS = {
        'white': (255, 255, 255),
        'brown': (139, 69, 19),
        'gold': (255, 215, 0),
        'terracotta': (204, 78, 52),
        'cream': (255, 253, 208),
        'maroon': (128, 0, 0),
        'olive': (128, 128, 0),
        'rust': (183, 65, 14),
        'sand': (194, 178, 128),
    }
    
    PALETTES = {
        'traditional': {
            'primary': (139, 69, 19),      # Brown
            'secondary': (255, 215, 0),     # Gold
            'accent': (204, 78, 52),        # Terracotta
            'neutral': (255, 255, 255)      # White
        },
        'modern_fusion': {
            'primary': (70, 130, 180),      # Steel blue
            'secondary': (255, 215, 0),     # Gold
            'accent': (139, 69, 19),        # Brown
            'neutral': (245, 245, 245)      # Light gray
        },
        'minimal': {
            'primary': (60, 60, 60),        # Dark gray
            'secondary': (200, 200, 200),   # Light gray
            'accent': (255, 215, 0),        # Gold
            'neutral': (255, 255, 255)      # White
        },
        'contemporary': {
            'primary': (44, 62, 80),        # Dark blue-gray
            'secondary': (183, 65, 14),     # Rust
            'accent': (52, 152, 219),       # Sky blue
            'neutral': (236, 240, 241)      # Light gray
        },
        'vintage': {
            'primary': (128, 0, 0),         # Maroon
            'secondary': (194, 178, 128),   # Sand
            'accent': (128, 128, 0),        # Olive
            'neutral': (255, 250, 240)      # Floral white
        }
    }
    
    @staticmethod
    def apply_color_palette(image, palette_name='traditional'):
        """Apply color palette to image"""
        try:
            palette = BanglaColorPalette.PALETTES.get(
                palette_name, 
                BanglaColorPalette.PALETTES['traditional']
            )
            
            # Convert to HSV
            hsv = cv2.cvtColor(image, cv2.COLOR_RGB2HSV)
            
            # Apply color transformations
            hsv[:, :, 0] = np.clip(hsv[:, :, 0] + 10, 0, 180)  # Hue shift
            hsv[:, :, 1] = np.clip(hsv[:, :, 1] * 1.15, 0, 255)  # Increase saturation
            hsv[:, :, 2] = np.clip(hsv[:, :, 2] * 0.98, 0, 255)  # Slight darkening
            
            return cv2.cvtColor(hsv, cv2.COLOR_HSV2RGB)
        except Exception as e:
            logger.error(f"Error applying color palette: {e}")
            return image
    
    @staticmethod
    def get_complementary_color(color_name):
        """Get complementary color"""
        color_map = {
            'brown': 'cream',
            'gold': 'rust',
            'terracotta': 'olive',
            'cream': 'brown',
            'rust': 'gold',
            'olive': 'terracotta'
        }
        return color_map.get(color_name, color_name)
    
    @staticmethod
    def create_color_harmony(primary_color):
        """Create harmonious color scheme from primary color"""
        harmony = {
            'primary': primary_color,
            'secondary': BanglaColorPalette.get_complementary_color(primary_color),
            'accent': 'gold',
            'neutral': 'cream'
        }
        return harmony


def apply_warm_filter(image):
    """Apply warm filter to image"""
    hsv = cv2.cvtColor(image, cv2.COLOR_RGB2HSV)
    hsv[:, :, 0] = np.clip(hsv[:, :, 0] + 8, 0, 180)
    hsv[:, :, 1] = np.clip(hsv[:, :, 1] * 1.1, 0, 255)
    return cv2.cvtColor(hsv, cv2.COLOR_HSV2RGB)


def apply_cool_filter(image):
    """Apply cool filter to image"""
    hsv = cv2.cvtColor(image, cv2.COLOR_RGB2HSV)
    hsv[:, :, 0] = np.clip(hsv[:, :, 0] - 8, 0, 180)
    hsv[:, :, 1] = np.clip(hsv[:, :, 1] * 0.9, 0, 255)
    return cv2.cvtColor(hsv, cv2.COLOR_HSV2RGB)


def increase_saturation(image, factor=1.2):
    """Increase color saturation"""
    hsv = cv2.cvtColor(image, cv2.COLOR_RGB2HSV)
    hsv[:, :, 1] = np.clip(hsv[:, :, 1] * factor, 0, 255)
    return cv2.cvtColor(hsv, cv2.COLOR_HSV2RGB)
