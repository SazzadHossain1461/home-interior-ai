"""
SimCLR Model Implementation for Interior Design Feature Extraction
Advanced contrastive learning model for room image understanding
"""

import torch
import torch.nn as nn
import torchvision.models as models
from typing import Tuple
import numpy as np


class SimCLRProjectionHead(nn.Module):
    """Projection head for SimCLR model"""
    
    def __init__(self, input_dim: int = 512, hidden_dim: int = 512, output_dim: int = 128):
        super(SimCLRProjectionHead, self).__init__()
        self.fc1 = nn.Linear(input_dim, hidden_dim)
        self.bn1 = nn.BatchNorm1d(hidden_dim)
        self.relu = nn.ReLU(inplace=True)
        self.fc2 = nn.Linear(hidden_dim, output_dim)
        
    def forward(self, x: torch.Tensor) -> torch.Tensor:
        x = self.fc1(x)
        x = self.bn1(x)
        x = self.relu(x)
        x = self.fc2(x)
        return x


class SimCLRModel(nn.Module):
    """
    SimCLR Model for contrastive learning
    ResNet18 backbone with custom projection head
    """
    
    def __init__(self, hidden_dim: int = 512, projection_dim: int = 128, temperature: float = 0.5):
        super(SimCLRModel, self).__init__()
        self.temperature = temperature
        
        # ResNet18 backbone
        self.backbone = models.resnet18(pretrained=True)
        backbone_dim = self.backbone.fc.in_features
        self.backbone.fc = nn.Identity()
        
        # Projection head
        self.projection_head = SimCLRProjectionHead(
            input_dim=backbone_dim,
            hidden_dim=hidden_dim,
            output_dim=projection_dim
        )
        
    def forward(self, x: torch.Tensor) -> Tuple[torch.Tensor, torch.Tensor]:
        """
        Forward pass
        Returns: (features, projections)
        """
        features = self.backbone(x)
        projections = self.projection_head(features)
        return features, projections
    
    def extract_features(self, x: torch.Tensor) -> torch.Tensor:
        """Extract backbone features only"""
        return self.backbone(x)


class ContrastiveLoss(nn.Module):
    """NT-Xent (Normalized Temperature-scaled Cross Entropy) Loss"""
    
    def __init__(self, temperature: float = 0.5):
        super(ContrastiveLoss, self).__init__()
        self.temperature = temperature
        
    def forward(self, z_i: torch.Tensor, z_j: torch.Tensor) -> torch.Tensor:
        """
        Compute NT-Xent loss between two views
        z_i, z_j: projections from two augmented views
        """
        batch_size = z_i.shape[0]
        
        # Normalize projections
        z_i = torch.nn.functional.normalize(z_i, dim=1)
        z_j = torch.nn.functional.normalize(z_j, dim=1)
        
        # Compute similarity matrix
        representations = torch.cat([z_i, z_j], dim=0)
        similarity_matrix = torch.matmul(representations, representations.T)
        
        # Mask for removing self-similarity
        mask = torch.eye(2 * batch_size, dtype=torch.bool)
        similarity_matrix = similarity_matrix[~mask].view(2 * batch_size, -1)
        
        # Positive pairs
        pos_mask = torch.zeros(2 * batch_size, 2 * batch_size - 1, dtype=torch.bool)
        pos_mask[:batch_size, batch_size:] = torch.eye(batch_size, dtype=torch.bool)
        pos_mask[batch_size:, :batch_size] = torch.eye(batch_size, dtype=torch.bool)
        
        # NT-Xent loss
        logits = similarity_matrix / self.temperature
        pos_sim = torch.masked_select(logits, pos_mask).view(2 * batch_size, 1)
        neg_sim = torch.masked_select(logits, ~pos_mask).view(2 * batch_size, -1)
        
        logits_max = torch.max(neg_sim, dim=1)[0].view(-1, 1)
        neg_sim = neg_sim - logits_max
        pos_sim = pos_sim - logits_max
        
        neg_exp = torch.sum(torch.exp(neg_sim), dim=1)
        loss = -pos_sim + torch.log(neg_exp + torch.exp(pos_sim))
        
        return loss.mean()


def create_simclr_model(pretrained: bool = True) -> SimCLRModel:
    """Factory function to create SimCLR model"""
    return SimCLRModel(hidden_dim=512, projection_dim=128, temperature=0.5)
