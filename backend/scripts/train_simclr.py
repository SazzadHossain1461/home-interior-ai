"""
Script to train SimCLR model on interior design images
"""

import os
import sys
import argparse
import logging
import numpy as np
import torch
import torch.nn as nn
import torch.optim as optim
import torchvision
from torch.utils.data import DataLoader, TensorDataset
from tqdm import tqdm

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class SimCLRModel(nn.Module):
    """SimCLR model for contrastive learning"""
    
    def __init__(self, hidden_dim=512, projection_dim=128):
        super(SimCLRModel, self).__init__()
        
        # ResNet18 backbone
        self.backbone = torchvision.models.resnet18(pretrained=True)
        backbone_dim = self.backbone.fc.in_features
        self.backbone.fc = nn.Identity()
        
        # Projection head
        self.projection = nn.Sequential(
            nn.Linear(backbone_dim, hidden_dim),
            nn.ReLU(inplace=True),
            nn.Linear(hidden_dim, projection_dim)
        )
    
    def forward(self, x):
        features = self.backbone(x)
        projections = self.projection(features)
        return projections


def nt_xent_loss(z_i, z_j, temperature=0.5):
    """Normalized Temperature-scaled Cross Entropy Loss"""
    batch_size = z_i.shape[0]
    
    # Concatenate positive pairs
    z = torch.cat([z_i, z_j], dim=0)
    
    # Normalize
    z = torch.nn.functional.normalize(z, dim=1)
    
    # Similarity matrix
    sim_matrix = torch.mm(z, z.t())
    sim_matrix = sim_matrix / temperature
    
    # Labels
    pos_mask = torch.eye(batch_size, dtype=torch.bool, device=z_i.device)
    pos_mask = torch.cat([torch.cat([torch.zeros_like(pos_mask), pos_mask], dim=1),
                          torch.cat([pos_mask, torch.zeros_like(pos_mask)], dim=1)], dim=0)
    
    neg_mask = ~pos_mask
    
    # Loss computation
    pos_sim = sim_matrix[pos_mask]
    neg_sim = sim_matrix[neg_mask]
    
    loss = -torch.log(torch.exp(pos_sim) / (torch.exp(pos_sim) + torch.sum(torch.exp(neg_sim), dim=0)))
    
    return loss.mean()


def train_simclr(args):
    """Train SimCLR model"""
    
    # Set device
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    logger.info(f"Using device: {device}")
    
    # Create model
    model = SimCLRModel(
        hidden_dim=args.hidden_dim,
        projection_dim=args.projection_dim
    )
    model = model.to(device)
    
    # Optimizer
    optimizer = optim.Adam(model.parameters(), lr=args.learning_rate)
    
    # Create dummy dataset for demonstration
    logger.info("Creating dummy dataset for training...")
    X_1 = torch.randn(args.batch_size * 10, 3, 224, 224)
    X_2 = torch.randn(args.batch_size * 10, 3, 224, 224)
    
    dataset = TensorDataset(X_1, X_2)
    dataloader = DataLoader(dataset, batch_size=args.batch_size, shuffle=True)
    
    # Training loop
    logger.info(f"Starting training for {args.epochs} epochs...")
    
    model.train()
    for epoch in range(args.epochs):
        total_loss = 0
        progress_bar = tqdm(dataloader, desc=f"Epoch {epoch+1}/{args.epochs}")
        
        for batch_idx, (x_i, x_j) in enumerate(progress_bar):
            x_i = x_i.to(device)
            x_j = x_j.to(device)
            
            # Forward pass
            z_i = model(x_i)
            z_j = model(x_j)
            
            # Compute loss
            loss = nt_xent_loss(z_i, z_j, temperature=args.temperature)
            
            # Backward pass
            optimizer.zero_grad()
            loss.backward()
            optimizer.step()
            
            total_loss += loss.item()
            progress_bar.set_postfix({'loss': loss.item()})
        
        avg_loss = total_loss / len(dataloader)
        logger.info(f"Epoch {epoch+1} - Average Loss: {avg_loss:.4f}")
        
        # Save checkpoint
        if (epoch + 1) % args.save_interval == 0:
            save_path = os.path.join(args.output_dir, f'simclr_interior_epoch_{epoch+1}.pth')
            torch.save(model.state_dict(), save_path)
            logger.info(f"Model saved to {save_path}")
    
    # Save final model
    final_path = os.path.join(args.output_dir, 'simclr_interior.pth')
    torch.save(model.state_dict(), final_path)
    logger.info(f"Final model saved to {final_path}")


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Train SimCLR model')
    parser.add_argument('--epochs', type=int, default=100, help='Number of training epochs')
    parser.add_argument('--batch-size', type=int, default=32, help='Batch size')
    parser.add_argument('--learning-rate', type=float, default=1e-3, help='Learning rate')
    parser.add_argument('--hidden-dim', type=int, default=512, help='Hidden dimension')
    parser.add_argument('--projection-dim', type=int, default=128, help='Projection dimension')
    parser.add_argument('--temperature', type=float, default=0.5, help='Temperature for contrastive loss')
    parser.add_argument('--output-dir', type=str, default='ml_models', help='Output directory for models')
    parser.add_argument('--save-interval', type=int, default=10, help='Save checkpoint every N epochs')
    
    args = parser.parse_args()
    
    # Create output directory
    os.makedirs(args.output_dir, exist_ok=True)
    
    # Train model
    train_simclr(args)
