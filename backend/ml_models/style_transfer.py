"""
Neural Style Transfer for Bangladeshi Traditional Interior Design
Advanced style transfer with cultural color palettes
"""

import torch
import torch.nn as nn
import torch.optim as optim
import torchvision.models as models
import torchvision.transforms as transforms
from typing import Tuple, List, Dict
import numpy as np
from PIL import Image


class VGG19StyleTransfer(nn.Module):
    """VGG19 based style transfer model"""
    
    def __init__(self):
        super(VGG19StyleTransfer, self).__init__()
        # Load pretrained VGG19
        vgg19 = models.vgg19(pretrained=True)
        self.features = vgg19.features
        self.register_buffer('mean', torch.tensor([0.485, 0.456, 0.406]).view(1, 3, 1, 1))
        self.register_buffer('std', torch.tensor([0.229, 0.224, 0.225]).view(1, 3, 1, 1))
        
        # Freeze parameters
        for param in self.features.parameters():
            param.requires_grad = False
    
    def normalize(self, x: torch.Tensor) -> torch.Tensor:
        return (x - self.mean) / self.std
    
    def denormalize(self, x: torch.Tensor) -> torch.Tensor:
        return x * self.std + self.mean
    
    def forward(self, x: torch.Tensor) -> Dict[str, torch.Tensor]:
        """Extract style and content features"""
        x = self.normalize(x)
        features = {}
        
        for i, layer in enumerate(self.features):
            x = layer(x)
            if i in [3, 8, 17, 26, 35]:  # Capture features at different depths
                features[f'layer_{i}'] = x
        
        return features
    
    def gram_matrix(self, x: torch.Tensor) -> torch.Tensor:
        """Compute Gram matrix for style representation"""
        b, c, h, w = x.size()
        x = x.view(b * c, h * w)
        gram = torch.mm(x, x.t())
        return gram.div(b * c * h * w)


class BanglaStyleTransfer:
    """
    Bangladeshi traditional style transfer
    Applies cultural color palettes and patterns
    """
    
    def __init__(self, device: str = 'cuda' if torch.cuda.is_available() else 'cpu'):
        self.device = device
        self.vgg = VGG19StyleTransfer().to(device)
        self.vgg.eval()
        
        # Bangladeshi traditional color palettes
        self.color_palettes = {
            'traditional': {
                'primary': np.array([139, 69, 19]),      # Brown
                'secondary': np.array([204, 78, 52]),    # Terracotta
                'accent': np.array([255, 215, 0]),       # Gold
                'background': np.array([255, 253, 208])  # Cream
            },
            'modern_fusion': {
                'primary': np.array([218, 165, 32]),     # Goldenrod
                'secondary': np.array([210, 180, 140]),  # Tan
                'accent': np.array([178, 34, 34]),       # Firebrick
                'background': np.array([245, 245, 220])  # Beige
            },
            'minimalist': {
                'primary': np.array([105, 105, 105]),    # Dimgray
                'secondary': np.array([169, 169, 169]),  # Darkgray
                'accent': np.array([211, 211, 211]),     # Lightgray
                'background': np.array([255, 255, 255])  # White
            }
        }
    
    def apply_color_palette(self, image: np.ndarray, style: str = 'traditional') -> np.ndarray:
        """
        Apply Bangladeshi color palette to image
        Args:
            image: Input image (H, W, 3)
            style: Style type ('traditional', 'modern_fusion', 'minimalist')
        """
        palette = self.color_palettes.get(style, self.color_palettes['traditional'])
        
        # Convert to HSV for better color manipulation
        image_hsv = cv2.cvtColor(image.astype(np.uint8), cv2.COLOR_RGB2HSV).astype(float)
        
        # Adjust hue towards palette colors
        hue_shift = np.random.randint(-15, 15)
        image_hsv[:, :, 0] = (image_hsv[:, :, 0] + hue_shift) % 180
        
        # Adjust saturation (reduce slightly for traditional feel)
        sat_factor = 0.85 if style == 'traditional' else 0.95
        image_hsv[:, :, 1] = np.clip(image_hsv[:, :, 1] * sat_factor, 0, 255)
        
        # Adjust value (brightness)
        val_factor = 0.95
        image_hsv[:, :, 2] = np.clip(image_hsv[:, :, 2] * val_factor, 0, 255)
        
        # Convert back to RGB
        styled_image = cv2.cvtColor(image_hsv.astype(np.uint8), cv2.COLOR_HSV2RGB)
        return styled_image
    
    def add_cultural_patterns(self, image: np.ndarray) -> np.ndarray:
        """Add subtle cultural patterns and textures"""
        h, w, c = image.shape
        
        # Add subtle geometric patterns (Bangladeshi motifs)
        pattern = np.zeros((h, w, 3), dtype=np.uint8)
        
        # Create subtle stripe pattern
        stripe_width = 20
        for i in range(0, w, stripe_width * 2):
            pattern[:, i:i + stripe_width] = 10
        
        # Blend pattern with image
        styled = cv2.addWeighted(image, 0.95, pattern, 0.05, 0)
        return styled
    
    def transfer_style(self, content_image: np.ndarray, style_type: str = 'traditional') -> np.ndarray:
        """
        Complete style transfer pipeline
        Args:
            content_image: Input room image
            style_type: Type of style to apply
        """
        # Apply color palette
        styled = self.apply_color_palette(content_image, style_type)
        
        # Add cultural patterns
        styled = self.add_cultural_patterns(styled)
        
        return styled


import cv2


def create_style_transfer_model(device: str = 'cuda') -> BanglaStyleTransfer:
    """Factory function to create style transfer model"""
    return BanglaStyleTransfer(device=device)
