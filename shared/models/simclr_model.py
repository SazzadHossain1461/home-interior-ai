import torch
import torch.nn as nn
import torch.nn.functional as F
import torchvision.models as models

class SimCLR(nn.Module):
    """
    SimCLR (Simple Framework for Contrastive Learning of Visual Representations)
    Implementation for interior design feature extraction
    """
    
    def __init__(self, hidden_dim=512, projection_dim=128, temperature=0.5):
        super(SimCLR, self).__init__()
        self.temperature = temperature
        
        # Use ResNet18 as backbone
        self.backbone = models.resnet18(pretrained=True)
        self.backbone.fc = nn.Identity()  # Remove final classification layer
        
        # Projection head
        self.projection = nn.Sequential(
            nn.Linear(512, hidden_dim),
            nn.ReLU(inplace=True),
            nn.Linear(hidden_dim, projection_dim)
        )
        
    def forward(self, x):
        # Extract features
        features = self.backbone(x)
        # Project to lower dimensional space
        projections = self.projection(features)
        return projections, features
    
    def contrastive_loss(self, projections1, projections2):
        """
        NT-Xent (Normalized Temperature-scaled Cross Entropy) Loss
        """
        batch_size = projections1.shape[0]
        
        # Normalize projections
        z1 = F.normalize(projections1, dim=1)
        z2 = F.normalize(projections2, dim=1)
        
        # Concatenate projections
        projections = torch.cat([z1, z2], dim=0)
        
        # Compute similarity matrix
        similarity_matrix = torch.matmul(projections, projections.T)
        
        # Create labels for positive pairs
        labels = torch.cat([torch.arange(batch_size) for _ in range(2)], dim=0)
        labels = (labels.unsqueeze(0) == labels.unsqueeze(1)).float()
        
        # Mask to remove self-similarity
        mask = torch.eye(labels.shape[0], dtype=torch.bool).to(labels.device)
        labels = labels[~mask].view(labels.shape[0], -1)
        similarity_matrix = similarity_matrix[~mask].view(similarity_matrix.shape[0], -1)
        
        # Compute loss
        positives = similarity_matrix[labels.bool()].view(labels.shape[0], -1)
        negatives = similarity_matrix[~labels.bool()].view(similarity_matrix.shape[0], -1)
        
        logits = torch.cat([positives, negatives], dim=1)
        labels = torch.zeros(logits.shape[0], dtype=torch.long).to(logits.device)
        
        logits = logits / self.temperature
        return F.cross_entropy(logits, labels)

class InteriorDesignFeatureExtractor:
    """
    Feature extractor for interior design images using SimCLR
    """
    
    def __init__(self, model_path=None, device='cpu'):
        self.device = torch.device(device if torch.cuda.is_available() else 'cpu')
        self.model = SimCLR()
        
        if model_path and os.path.exists(model_path):
            self.model.load_state_dict(torch.load(model_path, map_location=self.device))
        
        self.model.to(self.device)
        self.model.eval()
        
        # Image preprocessing
        self.transform = transforms.Compose([
            transforms.Resize((224, 224)),
            transforms.ToTensor(),
            transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
        ])
    
    def extract_features(self, image):
        """
        Extract features from an interior design image
        """
        if isinstance(image, str):
            image = Image.open(image).convert('RGB')
        elif isinstance(image, np.ndarray):
            image = Image.fromarray(image)
        
        image_tensor = self.transform(image).unsqueeze(0).to(self.device)
        
        with torch.no_grad():
            projections, features = self.model(image_tensor)
            return features.cpu().numpy().flatten()
    
    def compute_similarity(self, features1, features2):
        """
        Compute cosine similarity between two feature vectors
        """
        return np.dot(features1, features2) / (np.linalg.norm(features1) * np.linalg.norm(features2))