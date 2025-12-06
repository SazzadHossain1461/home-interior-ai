"""
ML model utilities
"""

import torch
import numpy as np
import logging

logger = logging.getLogger(__name__)


class ModelUtils:
    """Utility functions for ML models"""
    
    @staticmethod
    def get_device():
        """Get available device (cuda or cpu)"""
        if torch.cuda.is_available():
            logger.info("Using CUDA GPU")
            return torch.device('cuda')
        else:
            logger.info("Using CPU")
            return torch.device('cpu')
    
    @staticmethod
    def move_to_device(model, device):
        """Move model to specified device"""
        return model.to(device)
    
    @staticmethod
    def set_model_eval(model):
        """Set model to evaluation mode"""
        model.eval()
        return model
    
    @staticmethod
    def set_model_train(model):
        """Set model to training mode"""
        model.train()
        return model
    
    @staticmethod
    def freeze_model(model):
        """Freeze model parameters"""
        for param in model.parameters():
            param.requires_grad = False
        return model
    
    @staticmethod
    def unfreeze_model(model):
        """Unfreeze model parameters"""
        for param in model.parameters():
            param.requires_grad = True
        return model
    
    @staticmethod
    def count_parameters(model):
        """Count total trainable parameters"""
        return sum(p.numel() for p in model.parameters() if p.requires_grad)
    
    @staticmethod
    def get_model_memory(model):
        """Get model memory usage in MB"""
        param_size = 0
        buffer_size = 0
        
        for param in model.parameters():
            param_size += param.nelement() * param.element_size()
        
        for buffer in model.buffers():
            buffer_size += buffer.nelement() * buffer.element_size()
        
        size_mb = (param_size + buffer_size) / 1024 / 1024
        return size_mb
    
    @staticmethod
    def save_checkpoint(model, optimizer, epoch, path):
        """Save model checkpoint"""
        try:
            checkpoint = {
                'epoch': epoch,
                'model_state_dict': model.state_dict(),
                'optimizer_state_dict': optimizer.state_dict(),
            }
            torch.save(checkpoint, path)
            logger.info(f"Checkpoint saved to {path}")
            return True
        except Exception as e:
            logger.error(f"Error saving checkpoint: {e}")
            return False
    
    @staticmethod
    def load_checkpoint(model, optimizer, path):
        """Load model checkpoint"""
        try:
            checkpoint = torch.load(path)
            model.load_state_dict(checkpoint['model_state_dict'])
            optimizer.load_state_dict(checkpoint['optimizer_state_dict'])
            epoch = checkpoint['epoch']
            logger.info(f"Checkpoint loaded from {path}, epoch {epoch}")
            return epoch
        except Exception as e:
            logger.error(f"Error loading checkpoint: {e}")
            return None


class FeatureExtractor:
    """Feature extraction utilities"""
    
    @staticmethod
    def normalize_features(features):
        """Normalize feature vector"""
        mean = np.mean(features)
        std = np.std(features)
        if std == 0:
            return features
        return (features - mean) / std
    
    @staticmethod
    def cosine_similarity(vec1, vec2):
        """Calculate cosine similarity between two vectors"""
        dot_product = np.dot(vec1, vec2)
        norm_vec1 = np.linalg.norm(vec1)
        norm_vec2 = np.linalg.norm(vec2)
        if norm_vec1 == 0 or norm_vec2 == 0:
            return 0
        return dot_product / (norm_vec1 * norm_vec2)
    
    @staticmethod
    def euclidean_distance(vec1, vec2):
        """Calculate Euclidean distance between two vectors"""
        return np.linalg.norm(vec1 - vec2)
    
    @staticmethod
    def pca_reduce(features, n_components=128):
        """Reduce dimensionality using PCA"""
        try:
            from sklearn.decomposition import PCA
            pca = PCA(n_components=n_components)
            reduced = pca.fit_transform(features)
            return reduced, pca
        except Exception as e:
            logger.error(f"Error in PCA reduction: {e}")
            return features, None
