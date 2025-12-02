"""
Style transfer service using Stable Diffusion via Hugging Face Diffusers.
Supports both pretrained models and fine-tuned checkpoints.
"""
from typing import Optional
from PIL import Image
import os
import torch
from diffusers import StableDiffusionImg2ImgPipeline

# Global model instance (loaded once)
_pipeline = None

def get_pipeline():
    """Lazy load the SD pipeline (only once)."""
    global _pipeline
    if _pipeline is None:
        model_id = os.getenv("SD_MODEL_ID", "runwayml/stable-diffusion-v1-5")
        print(f"Loading Stable Diffusion model: {model_id}")
        _pipeline = StableDiffusionImg2ImgPipeline.from_pretrained(
            model_id,
            torch_dtype=torch.float16 if torch.cuda.is_available() else torch.float32,
            safety_checker=None,
            requires_safety_checker=False
        )
        if torch.cuda.is_available():
            _pipeline = _pipeline.to("cuda")
            print("Model loaded on CUDA")
        else:
            print("Model loaded on CPU")
    return _pipeline

def stylize_with_sd(input_path: str, output_path: str, style: Optional[str] = None, prompt: Optional[str] = None) -> bool:
    """
    Stylize an image using Stable Diffusion img2img.
    
    Args:
        input_path: Path to input image
        output_path: Path to save stylized image
        style: Style keyword (e.g., "traditional", "minimal", "cyberpunk", "scandi")
        prompt: Custom prompt (optional, will be auto-generated if not provided)
    
    Returns:
        True if successful, False otherwise
    """
    try:
        # Load input image
        init_image = Image.open(input_path).convert("RGB")
        # Resize to model's expected dimensions
        init_image = init_image.resize((512, 512), Image.Resampling.LANCZOS)
        
        # Build prompt
        if not prompt:
            base_prompt = "beautiful interior design, high quality, professional photography"
            if style:
                style_map = {
                    "traditional": "traditional Bangladeshi Nokshikata style, ornate patterns, warm colors",
                    "minimal": "minimalist modern interior, clean lines, neutral colors, Scandinavian",
                    "cyberpunk": "futuristic cyberpunk interior, neon lights, dark aesthetic, tech",
                    "scandi": "Scandinavian interior design, light wood, white walls, cozy, hygge"
                }
                style_prompt = style_map.get(style.lower(), f"{style} style interior design")
                prompt = f"{base_prompt}, {style_prompt}"
            else:
                prompt = base_prompt
        
        # Get pipeline and generate
        pipe = get_pipeline()
        result = pipe(
            prompt=prompt,
            image=init_image,
            strength=0.75,
            guidance_scale=7.5,
            num_inference_steps=50
        ).images[0]
        
        # Save result
        result.save(output_path)
        print(f"Stylized image saved to {output_path}")
        return True
        
    except Exception as e:
        print(f"Stylization failed: {e}")
        import traceback
        traceback.print_exc()
        return False
