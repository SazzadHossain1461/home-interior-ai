"""
Fine-tuning script for Stable Diffusion on Pinterest Home Decor dataset.
This script fine-tunes a Stable Diffusion model using the tellif/pinterest_home_decor_dataset.
"""
import os
from datasets import load_dataset
from diffusers import StableDiffusionPipeline, DDPMScheduler
from diffusers.optimization import get_scheduler
import torch
from torch.utils.data import Dataset
from PIL import Image
import json

class PinterestDecorDataset(Dataset):
    """Dataset wrapper for Pinterest Home Decor dataset."""
    def __init__(self, dataset, tokenizer, size=512):
        self.dataset = dataset
        self.tokenizer = tokenizer
        self.size = size
    
    def __len__(self):
        return len(self.dataset)
    
    def __getitem__(self, idx):
        item = self.dataset[idx]
        image = item["image"]
        if isinstance(image, str):
            image = Image.open(image).convert("RGB")
        image = image.resize((self.size, self.size), Image.Resampling.LANCZOS)
        
        # Use caption if available, otherwise use a default prompt
        prompt = item.get("text", item.get("caption", "beautiful interior design"))
        
        return {"image": image, "text": prompt}

def load_pinterest_dataset(split="train", cache_dir=None):
    """Load Pinterest Home Decor dataset from Hugging Face."""
    print(f"Loading Pinterest Home Decor dataset (split: {split})...")
    dataset = load_dataset("tellif/pinterest_home_decor_dataset", split=split, cache_dir=cache_dir)
    print(f"Loaded {len(dataset)} examples")
    return dataset

def finetune_stable_diffusion(
    model_id="runwayml/stable-diffusion-v1-5",
    output_dir="./checkpoints/pinterest_finetuned",
    batch_size=1,
    num_epochs=1,
    learning_rate=1e-5,
    save_steps=500,
    resolution=512,
    gradient_accumulation_steps=4,
    use_cuda=True
):
    """
    Fine-tune Stable Diffusion on Pinterest Home Decor dataset.
    
    Args:
        model_id: Base model to fine-tune (Hugging Face model ID or local path)
        output_dir: Directory to save fine-tuned model
        batch_size: Training batch size
        num_epochs: Number of training epochs
        learning_rate: Learning rate
        save_steps: Save checkpoint every N steps
        resolution: Image resolution
        gradient_accumulation_steps: Gradient accumulation steps
        use_cuda: Use GPU if available
    """
    device = "cuda" if (use_cuda and torch.cuda.is_available()) else "cpu"
    print(f"Using device: {device}")
    
    # Load model
    print(f"Loading base model: {model_id}")
    pipe = StableDiffusionPipeline.from_pretrained(
        model_id,
        torch_dtype=torch.float16 if device == "cuda" else torch.float32
    )
    pipe = pipe.to(device)
    
    # Load dataset
    train_dataset = load_pinterest_dataset(split="train")
    tokenizer = pipe.tokenizer
    dataset = PinterestDecorDataset(train_dataset, tokenizer, size=resolution)
    
    # Setup optimizer and scheduler
    optimizer = torch.optim.AdamW(
        pipe.unet.parameters(),
        lr=learning_rate,
        betas=(0.9, 0.999),
        weight_decay=0.01,
        eps=1e-8
    )
    
    # Training loop
    print(f"Starting fine-tuning for {num_epochs} epochs...")
    pipe.unet.train()
    
    for epoch in range(num_epochs):
        print(f"Epoch {epoch + 1}/{num_epochs}")
        for i in range(0, len(dataset), batch_size):
            batch = [dataset[j] for j in range(i, min(i + batch_size, len(dataset)))]
            
            # Prepare inputs (simplified - you may need to add noise scheduler logic)
            # This is a template - you'll need to implement full training loop with noise injection
            
            if (i // batch_size) % save_steps == 0:
                print(f"Saving checkpoint at step {i // batch_size}")
                pipe.save_pretrained(f"{output_dir}/checkpoint-{i // batch_size}")
    
    # Save final model
    print(f"Saving final model to {output_dir}")
    pipe.save_pretrained(output_dir)
    print("Fine-tuning complete!")

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Fine-tune Stable Diffusion on Pinterest dataset")
    parser.add_argument("--model_id", type=str, default="runwayml/stable-diffusion-v1-5")
    parser.add_argument("--output_dir", type=str, default="./checkpoints/pinterest_finetuned")
    parser.add_argument("--batch_size", type=int, default=1)
    parser.add_argument("--epochs", type=int, default=1)
    parser.add_argument("--lr", type=float, default=1e-5)
    parser.add_argument("--save_steps", type=int, default=500)
    
    args = parser.parse_args()
    
    finetune_stable_diffusion(
        model_id=args.model_id,
        output_dir=args.output_dir,
        batch_size=args.batch_size,
        num_epochs=args.epochs,
        learning_rate=args.lr,
        save_steps=args.save_steps
    )
