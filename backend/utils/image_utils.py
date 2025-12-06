"""
Image processing utilities
"""

import cv2
import numpy as np
from PIL import Image
from io import BytesIO
import logging

logger = logging.getLogger(__name__)


def resize_image(image_array, size=(224, 224)):
    """Resize image to specified size"""
    try:
        image = Image.fromarray(image_array)
        image = image.resize(size, Image.Resampling.LANCZOS)
        return np.array(image)
    except Exception as e:
        logger.error(f"Error resizing image: {e}")
        return None


def normalize_image(image_array):
    """Normalize image to [0, 1] range"""
    return image_array.astype(np.float32) / 255.0


def denormalize_image(image_array):
    """Denormalize image from [0, 1] to [0, 255]"""
    return np.clip(image_array * 255, 0, 255).astype(np.uint8)


def apply_gaussian_blur(image_array, kernel_size=5):
    """Apply Gaussian blur to image"""
    return cv2.GaussianBlur(image_array, (kernel_size, kernel_size), 0)


def enhance_contrast(image_array, factor=1.2):
    """Enhance image contrast"""
    image = Image.fromarray(image_array)
    from PIL import ImageEnhance
    enhancer = ImageEnhance.Contrast(image)
    enhanced = enhancer.enhance(factor)
    return np.array(enhanced)


def enhance_brightness(image_array, factor=1.1):
    """Enhance image brightness"""
    image = Image.fromarray(image_array)
    from PIL import ImageEnhance
    enhancer = ImageEnhance.Brightness(image)
    enhanced = enhancer.enhance(factor)
    return np.array(enhanced)


def enhance_saturation(image_array, factor=1.2):
    """Enhance image saturation"""
    image = Image.fromarray(image_array)
    from PIL import ImageEnhance
    enhancer = ImageEnhance.Color(image)
    enhanced = enhancer.enhance(factor)
    return np.array(enhanced)


def detect_edges(image_array):
    """Detect edges in image using Canny"""
    gray = cv2.cvtColor(image_array, cv2.COLOR_RGB2GRAY)
    edges = cv2.Canny(gray, 100, 200)
    return edges


def histogram_equalization(image_array):
    """Apply histogram equalization"""
    yuv = cv2.cvtColor(image_array, cv2.COLOR_RGB2YUV)
    yuv[:, :, 0] = cv2.equalizeHist(yuv[:, :, 0])
    return cv2.cvtColor(yuv, cv2.COLOR_YUV2RGB)
