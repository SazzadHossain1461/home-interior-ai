# ML Integration Guide

This guide covers the three ML features integrated into Home Interior AI:

1. **Real Stable Diffusion Plug-in** - Production-ready ML stylization
2. **Fine-tuning Pipeline** - Train custom models on Pinterest dataset
3. **Dataset Recommendations** - Search and filter using Pinterest dataset

---

## 1. Real Stable Diffusion Plug-in ✅

### Location
- `backend/app/services/stylizer.py` - Core ML service
- `backend/app/api/v1/designs.py` - API endpoint using the service

### Features
- Uses Hugging Face Diffusers library
- Supports both CPU and CUDA (GPU)
- Auto-generates style-specific prompts
- Lazy model loading (only loads once)

### Setup

1. **Install dependencies:**
```bash
cd backend
pip install -r requirements.txt
```

2. **Set model path (optional):**
```bash
export SD_MODEL_ID="runwayml/stable-diffusion-v1-5"  # Default
# Or use your fine-tuned model:
export SD_MODEL_ID="./checkpoints/pinterest_finetuned"
```

3. **Usage:**
- When users click "Stylize" in the frontend, the backend automatically:
  - Loads the Stable Diffusion model (if not already loaded)
  - Applies style transfer based on the design's style field
  - Saves the AI-generated result
  - Updates the gallery

### Supported Styles
- `traditional` - Bangladeshi Nokshikata style
- `minimal` - Minimalist modern interior
- `cyberpunk` - Futuristic cyberpunk aesthetic
- `scandi` - Scandinavian design

---

## 2. Fine-tuning Pipeline ✅

### Location
- `models/stylize/finetune.py` - Training script
- `models/stylize/README.md` - Detailed instructions

### Purpose
Fine-tune Stable Diffusion models on the Pinterest Home Decor dataset to create custom interior design models.

### Quick Start

```bash
# Install training dependencies
pip install diffusers torch torchvision transformers accelerate datasets

# Run fine-tuning
python models/stylize/finetune.py \
  --model_id runwayml/stable-diffusion-v1-5 \
  --output_dir ./checkpoints/pinterest_finetuned \
  --batch_size 1 \
  --epochs 1 \
  --lr 1e-5
```

### Notes
- Requires GPU with at least 16GB VRAM for full fine-tuning
- Consider using LoRA (Low-Rank Adaptation) for faster training
- Training script is a template - you may need to add noise scheduler logic

### After Fine-tuning
Set `SD_MODEL_ID` environment variable to your checkpoint path to use the fine-tuned model.

---

## 3. Dataset Recommendations ✅

### Location
- `backend/app/services/recommendations.py` - Core recommendation service
- `backend/app/api/v1/recommendations.py` - REST API endpoints

### Features
- Search Pinterest dataset by style keywords
- Get style-based recommendations
- View trending styles from dataset
- Get random inspiration images

### API Endpoints

#### Search by Style
```http
GET /api/v1/recommendations/search?style=minimal&limit=10
```

#### Get Recommendations
```http
GET /api/v1/recommendations/recommendations?style=traditional&limit=5
```

#### Trending Styles
```http
GET /api/v1/recommendations/trending?limit=10
```

#### Random Inspirations
```http
GET /api/v1/recommendations/inspirations?limit=5
```

### Usage in Frontend

You can call these endpoints from your React components to:
- Show style suggestions when users upload images
- Display trending styles in a sidebar
- Provide inspiration galleries
- Filter designs by style from the dataset

---

## Environment Variables

Add to `.env`:

```bash
# ML Model Configuration
SD_MODEL_ID=runwayml/stable-diffusion-v1-5  # Or path to fine-tuned model

# Dataset Cache (optional)
HF_DATASETS_CACHE=/path/to/cache  # Hugging Face datasets cache directory
```

---

## Performance Tips

1. **GPU Usage**: Ensure CUDA is available for faster inference
2. **Model Caching**: First load may take time - subsequent requests are faster
3. **Batch Processing**: Consider batch stylization for multiple images
4. **Dataset Caching**: Pinterest dataset is cached after first load

---

## Next Steps

- [ ] Implement async stylization with Celery for better UX
- [ ] Add progress tracking for long-running ML jobs
- [ ] Optimize model loading (use smaller models or quantization)
- [ ] Add image similarity search using embeddings
- [ ] Implement proper fine-tuning with noise scheduler

---

## Troubleshooting

### Model won't load
- Check CUDA installation: `python -c "import torch; print(torch.cuda.is_available())"`
- Ensure sufficient disk space for model weights (~4-8GB)
- Try CPU mode if GPU unavailable

### Stylization fails
- Check server logs for error details
- Verify input image format (should be RGB)
- Ensure output directory is writable

### Dataset loading slow
- First load downloads dataset from Hugging Face
- Subsequent loads are cached locally
- Check internet connection for first download

