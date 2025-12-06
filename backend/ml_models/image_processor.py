"""
Advanced Image Processing Module for Interior Design
Fixes dark image generation and improves visual quality
"""

import cv2
import numpy as np
from PIL import Image, ImageEnhance, ImageOps
import logging
from typing import Tuple, Optional

logger = logging.getLogger(__name__)


class ImageProcessor:
    """High-quality image processing for interior design"""
    
    @staticmethod
    def preprocess_image(image_data, target_size: Tuple[int, int] = (512, 512)) -> Optional[np.ndarray]:
        """
        Properly preprocess input image
        Fixes: Dark image issue, maintains color, proper resizing
        """
        try:
            # Read image from bytes
            if isinstance(image_data, bytes):
                nparr = np.frombuffer(image_data, np.uint8)
                image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
            else:
                image = image_data.copy()
            
            if image is None:
                logger.error("Failed to decode image")
                return None
            
            # Convert BGR to RGB if needed
            if len(image.shape) == 3 and image.shape[2] == 3:
                image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            
            # Resize with aspect ratio preservation
            image = ImageProcessor.resize_with_aspect_ratio(image, target_size)
            
            # Enhance image quality
            image = ImageProcessor.enhance_image_quality(image)
            
            return image
            
        except Exception as e:
            logger.error(f"Error preprocessing image: {e}")
            return None
    
    @staticmethod
    def resize_with_aspect_ratio(image: np.ndarray, target_size: Tuple[int, int]) -> np.ndarray:
        """Resize image maintaining aspect ratio with proper color handling"""
        try:
            h, w = image.shape[:2]
            target_h, target_w = target_size
            
            # Calculate scaling factor
            scale = min(target_w / w, target_h / h)
            new_w = int(w * scale)
            new_h = int(h * scale)
            
            # Resize with high quality
            resized = cv2.resize(image, (new_w, new_h), interpolation=cv2.INTER_LANCZOS4)
            
            # Calculate padding
            pad_h = target_h - new_h
            pad_w = target_w - new_w
            
            top_pad = pad_h // 2
            bottom_pad = pad_h - top_pad
            left_pad = pad_w // 2
            right_pad = pad_w - left_pad
            
            # Get mean color for padding (FIXED: ensure it's tuple of ints)
            if len(resized.shape) == 3:
                # For color images
                mean_color = cv2.mean(resized)[:3]  # Get first 3 channels (BGR/RGB)
                # Convert to tuple of ints
                color_value = tuple(int(c) for c in mean_color)
            else:
                # For grayscale
                color_value = int(cv2.mean(resized)[0])
            
            logger.debug(f"Padding with color: {color_value}")
            
            # Apply padding with proper color format
            padded = cv2.copyMakeBorder(
                resized, 
                top_pad, bottom_pad, left_pad, right_pad,
                cv2.BORDER_CONSTANT, 
                value=color_value
            )
            
            return padded
            
        except Exception as e:
            logger.error(f"Error in resize_with_aspect_ratio: {e}")
            # Return original if padding fails
            return image
    
    @staticmethod
    def enhance_image_quality(image: np.ndarray) -> np.ndarray:
        """
        Enhance image quality
        Fixes: Dark images, low contrast, poor colors
        """
        try:
            # Ensure uint8
            if image.dtype != np.uint8:
                image = np.clip(image, 0, 1) if image.max() <= 1 else image
                image = (np.clip(image, 0, 1) * 255).astype(np.uint8)
            
            pil_image = Image.fromarray(image)
            
            # 1. Auto contrast to fix dark images
            pil_image = ImageOps.autocontrast(pil_image, cutoff=2)
            
            # 2. Enhance brightness (CRITICAL FOR DARK IMAGES)
            brightness_enhancer = ImageEnhance.Brightness(pil_image)
            pil_image = brightness_enhancer.enhance(1.25)  # 25% brighter
            
            # 3. Enhance contrast
            contrast_enhancer = ImageEnhance.Contrast(pil_image)
            pil_image = contrast_enhancer.enhance(1.2)  # 20% more contrast
            
            # 4. Enhance color saturation
            color_enhancer = ImageEnhance.Color(pil_image)
            pil_image = color_enhancer.enhance(1.15)  # 15% more saturation
            
            # 5. Sharpness enhancement
            sharpness_enhancer = ImageEnhance.Sharpness(pil_image)
            pil_image = sharpness_enhancer.enhance(1.1)  # Subtle sharpening
            
            return np.array(pil_image)
            
        except Exception as e:
            logger.error(f"Error enhancing image: {e}")
            return image
    
    @staticmethod
    def apply_bangladeshi_style(image: np.ndarray, style: str = 'traditional') -> np.ndarray:
        """
        Apply Bangladeshi color palette and style
        Improves visual aesthetics
        """
        try:
            # Ensure uint8
            if image.dtype != np.uint8:
                image = np.clip(image, 0, 1) if image.max() <= 1 else image
                image = (np.clip(image, 0, 1) * 255).astype(np.uint8)
            
            # Color palette adjustments
            if style == 'traditional':
                image = ImageProcessor._apply_warm_tone(image)
            elif style == 'modern_fusion':
                image = ImageProcessor._apply_balanced_tone(image)
            elif style == 'minimal':
                image = ImageProcessor._apply_cool_tone(image)
            elif style == 'contemporary':
                image = ImageProcessor._apply_vibrant_tone(image)
            else:
                image = ImageProcessor._apply_warm_tone(image)
            
            return image
            
        except Exception as e:
            logger.error(f"Error applying style: {e}")
            return image
    
    @staticmethod
    def _apply_warm_tone(image: np.ndarray) -> np.ndarray:
        """Apply warm tone (traditional Bangladeshi)"""
        try:
            # Increase red and yellow channels
            image = image.copy().astype(np.float32)
            image[:, :, 0] = np.clip(image[:, :, 0] * 1.15, 0, 255)  # R
            image[:, :, 1] = np.clip(image[:, :, 1] * 1.08, 0, 255)  # G
            return image.astype(np.uint8)
        except Exception as e:
            logger.warning(f"Error applying warm tone: {e}")
            return image.astype(np.uint8) if image.dtype != np.uint8 else image
    
    @staticmethod
    def _apply_balanced_tone(image: np.ndarray) -> np.ndarray:
        """Apply balanced tone (modern fusion)"""
        try:
            image = image.copy().astype(np.float32)
            image = image * 1.1  # Overall brightness
            return np.clip(image, 0, 255).astype(np.uint8)
        except Exception as e:
            logger.warning(f"Error applying balanced tone: {e}")
            return image.astype(np.uint8) if image.dtype != np.uint8 else image
    
    @staticmethod
    def _apply_cool_tone(image: np.ndarray) -> np.ndarray:
        """Apply cool tone (minimal)"""
        try:
            image = image.copy().astype(np.float32)
            image[:, :, 2] = np.clip(image[:, :, 2] * 1.12, 0, 255)  # B
            return image.astype(np.uint8)
        except Exception as e:
            logger.warning(f"Error applying cool tone: {e}")
            return image.astype(np.uint8) if image.dtype != np.uint8 else image
    
    @staticmethod
    def _apply_vibrant_tone(image: np.ndarray) -> np.ndarray:
        """Apply vibrant tone (contemporary)"""
        try:
            # Convert to HSV for better color manipulation
            hsv = cv2.cvtColor(image, cv2.COLOR_RGB2HSV).astype(np.float32)
            hsv[:, :, 1] = np.clip(hsv[:, :, 1] * 1.3, 0, 255)  # Increase saturation
            hsv[:, :, 2] = np.clip(hsv[:, :, 2] * 1.1, 0, 255)  # Increase brightness
            return cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2RGB)
        except Exception as e:
            logger.warning(f"Error applying vibrant tone: {e}")
            return image.astype(np.uint8) if image.dtype != np.uint8 else image
    
    @staticmethod
    def adaptive_histogram_equalization(image: np.ndarray) -> np.ndarray:
        """
        Apply CLAHE (Contrast Limited Adaptive Histogram Equalization)
        Better than regular histogram equalization
        """
        try:
            if image.dtype != np.uint8:
                image = np.clip(image, 0, 1) if image.max() <= 1 else image
                image = (np.clip(image, 0, 1) * 255).astype(np.uint8)
            
            # Convert to LAB color space
            lab = cv2.cvtColor(image, cv2.COLOR_RGB2LAB)
            
            # Apply CLAHE to L channel
            clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8, 8))
            lab[:, :, 0] = clahe.apply(lab[:, :, 0])
            
            # Convert back to RGB
            result = cv2.cvtColor(lab, cv2.COLOR_LAB2RGB)
            return result
            
        except Exception as e:
            logger.warning(f"Error in adaptive histogram equalization: {e}")
            return image
    
    @staticmethod
    def denoise_image(image: np.ndarray) -> np.ndarray:
        """Denoise image while preserving details"""
        try:
            if image.dtype != np.uint8:
                image = np.clip(image, 0, 1) if image.max() <= 1 else image
                image = (np.clip(image, 0, 1) * 255).astype(np.uint8)
            
            # Use Non-Local Means Denoising
            denoised = cv2.fastNlMeansDenoisingColored(
                image, None, h=10, hForForColor=10, templateWindowSize=7,
                searchWindowSize=21
            )
            
            return denoised
            
        except Exception as e:
            logger.warning(f"Error denoising image: {e}")
            return image
    
    @staticmethod
    def get_dominant_colors(image: np.ndarray, n_colors: int = 5) -> list:
        """Extract dominant colors from image"""
        try:
            if image.dtype != np.uint8:
                image = np.clip(image, 0, 1) if image.max() <= 1 else image
                image = (np.clip(image, 0, 1) * 255).astype(np.uint8)
            
            # Reshape image to list of pixels
            pixels = image.reshape((-1, 3))
            pixels = np.float32(pixels)
            
            # K-means clustering
            criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 10, 1.0)
            _, _, centers = cv2.kmeans(pixels, n_colors, None, criteria, 10, cv2.KMEANS_RANDOM_CENTERS)
            
            # Convert to uint8
            colors = np.uint8(centers)
            return [tuple(int(c) for c in color) for color in colors]
            
        except Exception as e:
            logger.warning(f"Error extracting dominant colors: {e}")
            return [(128, 128, 128)] * n_colors
