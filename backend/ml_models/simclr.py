"""
SimCLR Model Implementation for Interior Design Feature Extraction
Simple Framework for Contrastive Learning of Visual Representations
"""
import torch
import torch.nn as nn
import torch.nn.functional as F
import torchvision.models as models
import numpy as np
from typing import Tuple
import logging

logger = logging.getLogger(__name__)


class SimCLRProjectionHead(nn.Module):
    """Projection head for SimCLR"""
    def __init__(self, input_dim: int = 512, hidden_dim: int = 512, output_dim: int = 128):
        super(SimCLRProjectionHead, self).__init__()
        self.fc1 = nn.Linear(input_dim, hidden_dim)
        self.bn1 = nn.BatchNorm1d(hidden_dim)
        self.relu = nn.ReLU()
        self.fc2 = nn.Linear(hidden_dim, output_dim)
        
    def forward(self, x: torch.Tensor) -> torch.Tensor:
        x = self.fc1(x)
        x = self.bn1(x)
        x = self.relu(x)
        x = self.fc2(x)
        return x


class SimCLRBackbone(nn.Module):
    """SimCLR backbone with ResNet"""
    def __init__(self, backbone_name: str = "resnet18", pretrained: bool = True):
        super(SimCLRBackbone, self).__init__()
        
        if backbone_name == "resnet18":
            self.backbone = models.resnet18(pretrained=pretrained)
            backbone_dim = 512
        elif backbone_name == "resnet50":
            self.backbone = models.resnet50(pretrained=pretrained)
            backbone_dim = 2048
        else:
            raise ValueError(f"Unknown backbone: {backbone_name}")
        
        # Remove classification head
        self.backbone.fc = nn.Identity()
        self.backbone_dim = backbone_dim
    
    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.backbone(x)


class SimCLR(nn.Module):
    """Complete SimCLR Model for Interior Design"""
    def __init__(
        self,
        backbone_name: str = "resnet18",
        projection_dim: int = 128,
        hidden_dim: int = 512,
        temperature: float = 0.07,
        pretrained: bool = True
    ):
        super(SimCLR, self).__init__()
        
        self.temperature = temperature
        self.backbone = SimCLRBackbone(backbone_name, pretrained)
        self.projection_head = SimCLRProjectionHead(
            input_dim=self.backbone.backbone_dim,
            hidden_dim=hidden_dim,
            output_dim=projection_dim
        )
    
    def forward(self, x: torch.Tensor) -> Tuple[torch.Tensor, torch.Tensor]:
        """
        Forward pass
        Args:
            x: Input tensor [batch_size, 3, 224, 224]
        Returns:
            features: Backbone features [batch_size, backbone_dim]
            projections: Projection head output [batch_size, projection_dim]
        """
        features = self.backbone(x)
        projections = self.projection_head(features)
        return features, projections
    
    def get_features(self, x: torch.Tensor) -> torch.Tensor:
        """Extract features only (for downstream tasks)"""
        with torch.no_grad():
            features = self.backbone(x)
        return features
    
    def get_projections(self, x: torch.Tensor) -> torch.Tensor:
        """Get projection head output"""
        with torch.no_grad():
            features = self.backbone(x)
            projections = self.projection_head(features)
        return projections


class NTXentLoss(nn.Module):
    """Normalized Temperature-scaled Cross Entropy Loss"""
    def __init__(self, temperature: float = 0.07):
        super(NTXentLoss, self).__init__()
        self.temperature = temperature
    
    def forward(self, z_i: torch.Tensor, z_j: torch.Tensor) -> torch.Tensor:
        """
        Compute NT-Xent loss
        Args:
            z_i: Projection of augmented view i [batch_size, projection_dim]
            z_j: Projection of augmented view j [batch_size, projection_dim]
        Returns:
            Loss tensor
        """
        # Normalize projections
        z_i = F.normalize(z_i, dim=1)
        z_j = F.normalize(z_j, dim=1)
        
        batch_size = z_i.shape[0]
        
        # Compute similarity matrix
        representations = torch.cat([z_i, z_j], dim=0)
        similarity_matrix = F.cosine_similarity(
            representations.unsqueeze(1),
            representations.unsqueeze(0),
            dim=2
        )
        
        # Create mask for positive pairs
        mask = torch.eye(batch_size, device=z_i.device, dtype=torch.bool)
        mask = torch.cat([
            torch.cat([torch.zeros_like(mask), mask], dim=1),
            torch.cat([mask, torch.zeros_like(mask)], dim=1)
        ], dim=0)
        
        # Extract positive and negative pairs
        pos = torch.exp(similarity_matrix / self.temperature)[mask].reshape(batch_size, 1)
        neg = torch.exp(similarity_matrix / self.temperature)[~mask].reshape(batch_size, -1)
        
        # Compute loss
        loss = -torch.log(pos / (pos + neg.sum(dim=1, keepdim=True)))
        return loss.mean()


class SimCLRTrainer:
    """Trainer for SimCLR model"""
    def __init__(
        self,
        model: SimCLR,
        optimizer,
        device: str = "cuda" if torch.cuda.is_available() else "cpu",
        temperature: float = 0.07
    ):
        self.model = model.to(device)
        self.optimizer = optimizer
        self.device = device
        self.criterion = NTXentLoss(temperature=temperature)
        self.model.train()
    
    def train_step(self, x_i: torch.Tensor, x_j: torch.Tensor) -> float:
        """Single training step"""
        x_i = x_i.to(self.device)
        x_j = x_j.to(self.device)
        
        self.optimizer.zero_grad()
        
        _, z_i = self.model(x_i)
        _, z_j = self.model(x_j)
        
        loss = self.criterion(z_i, z_j)
        loss.backward()
        self.optimizer.step()
        
        return loss.item()
    
    def eval_step(self, x_i: torch.Tensor, x_j: torch.Tensor) -> float:
        """Single evaluation step"""
        self.model.eval()
        with torch.no_grad():
            x_i = x_i.to(self.device)
            x_j = x_j.to(self.device)
            
            _, z_i = self.model(x_i)
            _, z_j = self.model(x_j)
            loss = self.criterion(z_i, z_j)
        
        self.model.train()
        return loss.item()
