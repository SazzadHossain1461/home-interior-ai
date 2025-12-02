# Fine-tuning Stable Diffusion on Pinterest Home Decor Dataset

This directory contains scripts for fine-tuning Stable Diffusion models on the `tellif/pinterest_home_decor_dataset`.

## Setup

1. Install dependencies:
```bash
pip install diffusers torch torchvision transformers accelerate datasets pillow
```

2. Ensure you have sufficient GPU memory (at least 16GB VRAM recommended for full fine-tuning).

## Usage

### Basic Fine-tuning

```bash
python models/stylize/finetune.py \
  --model_id runwayml/stable-diffusion-v1-5 \
  --output_dir ./checkpoints/pinterest_finetuned \
  --batch_size 1 \
  --epochs 1 \
  --lr 1e-5
```

### Using Fine-tuned Model

After fine-tuning, set the `SD_MODEL_ID` environment variable to your checkpoint path:

```bash
export SD_MODEL_ID="./checkpoints/pinterest_finetuned"
```

Or update `backend/app/services/stylizer.py` to use your fine-tuned model path.

## Notes

- The script is a template - you may need to implement full noise scheduler logic for proper training
- Consider using LoRA (Low-Rank Adaptation) for faster/cheaper fine-tuning
- Monitor GPU memory usage and adjust batch_size accordingly

## Next Steps

- Add proper noise injection and loss computation
- Implement LoRA fine-tuning for efficiency
- Add validation metrics and checkpointing

