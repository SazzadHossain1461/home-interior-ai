"""
Bangla Interior AI - Main Flask Application
Advanced ML Backend with SimCLR, Style Transfer, and RL
"""

import os
import sys
import json
import base64
import logging
from io import BytesIO
from datetime import datetime, timedelta
from functools import wraps

import numpy as np
import cv2
import torch
import torchvision
import tensorflow as tf
from PIL import Image

from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from werkzeug.utils import secure_filename

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Flask app configuration
app = Flask(__name__)
CORS(app, origins=["*"])

# Database configuration
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', 'sqlite:///interior_design.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['JSON_SORT_KEYS'] = False
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 50MB max file size

# Upload folder
UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

# Initialize database
db = SQLAlchemy(app)

# ============================================================================
# DATABASE MODELS
# ============================================================================

class User(db.Model):
    """User model for tracking design requests"""
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.String(100), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    total_designs = db.Column(db.Integer, default=0)
    designs = db.relationship('DesignRequest', backref='user', lazy=True, cascade='all, delete-orphan')

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'email': self.email,
            'total_designs': self.total_designs,
            'created_at': self.created_at.isoformat()
        }


class DesignRequest(db.Model):
    """Model for storing design requests and results"""
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.String(100), db.ForeignKey('user.user_id'), nullable=False)
    room_type = db.Column(db.String(50), nullable=False)
    style_preference = db.Column(db.String(100), nullable=False)
    color_scheme = db.Column(db.String(100), nullable=True)
    budget_range = db.Column(db.String(50), nullable=True)
    
    # Image data
    original_image_path = db.Column(db.String(255), nullable=False)
    generated_design_path = db.Column(db.String(255), nullable=True)
    
    # Feature vectors
    simclr_features = db.Column(db.JSON, nullable=True)
    extracted_metadata = db.Column(db.JSON, nullable=True)
    
    # Status and timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    status = db.Column(db.String(20), default='pending')  # pending, processing, completed, failed
    processing_time = db.Column(db.Float, nullable=True)
    error_message = db.Column(db.Text, nullable=True)
    
    # Quality metrics
    quality_score = db.Column(db.Float, default=0.0)
    user_rating = db.Column(db.Integer, nullable=True)  # 1-5 stars

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'room_type': self.room_type,
            'style_preference': self.style_preference,
            'color_scheme': self.color_scheme,
            'status': self.status,
            'created_at': self.created_at.isoformat(),
            'processing_time': self.processing_time,
            'quality_score': self.quality_score,
            'user_rating': self.user_rating
        }


class TrainingData(db.Model):
    """Store training data for RL models"""
    id = db.Column(db.Integer, primary_key=True)
    design_id = db.Column(db.Integer, db.ForeignKey('design_request.id'), nullable=False)
    features = db.Column(db.JSON, nullable=False)
    action = db.Column(db.String(100), nullable=False)
    reward = db.Column(db.Float, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


# ============================================================================
# ML MODELS - SimCLR
# ============================================================================

class SimCLRModel(torch.nn.Module):
    """SimCLR (Simple Framework for Contrastive Learning) Implementation"""
    
    def __init__(self, hidden_dim=512, projection_dim=128, temperature=0.5):
        super(SimCLRModel, self).__init__()
        self.temperature = temperature
        
        # ResNet18 backbone for feature extraction
        self.backbone = torchvision.models.resnet18(pretrained=True)
        backbone_dim = self.backbone.fc.in_features
        self.backbone.fc = torch.nn.Identity()
        
        # Projection head for contrastive learning
        self.projection = torch.nn.Sequential(
            torch.nn.Linear(backbone_dim, hidden_dim),
            torch.nn.ReLU(inplace=True),
            torch.nn.Linear(hidden_dim, projection_dim)
        )
        
    def forward(self, x):
        """Forward pass through backbone and projection head"""
        features = self.backbone(x)
        projections = self.projection(features)
        return projections
    
    def get_features(self, x):
        """Get backbone features without projection"""
        return self.backbone(x)


class StyleTransferNet(torch.nn.Module):
    """Neural style transfer network for Bangladeshi traditional design"""
    
    def __init__(self):
        super(StyleTransferNet, self).__init__()
        
        # Encoder
        self.conv1 = torch.nn.Conv2d(3, 32, 3, padding=1)
        self.conv2 = torch.nn.Conv2d(32, 64, 3, stride=2, padding=1)
        self.conv3 = torch.nn.Conv2d(64, 128, 3, stride=2, padding=1)
        
        # Residual blocks
        self.res_blocks = torch.nn.Sequential(
            *[self._residual_block(128) for _ in range(4)]
        )
        
        # Decoder
        self.deconv1 = torch.nn.ConvTranspose2d(128, 64, 3, stride=2, padding=1, output_padding=1)
        self.deconv2 = torch.nn.ConvTranspose2d(64, 32, 3, stride=2, padding=1, output_padding=1)
        self.conv_out = torch.nn.Conv2d(32, 3, 3, padding=1)
        
        self.relu = torch.nn.ReLU(inplace=True)
        self.tanh = torch.nn.Tanh()
        
    def _residual_block(self, channels):
        return torch.nn.Sequential(
            torch.nn.Conv2d(channels, channels, 3, padding=1),
            torch.nn.ReLU(inplace=True),
            torch.nn.Conv2d(channels, channels, 3, padding=1)
        )
    
    def forward(self, x):
        # Encoder
        x = self.relu(self.conv1(x))
        x = self.relu(self.conv2(x))
        x = self.relu(self.conv3(x))
        
        # Residual blocks
        x = self.res_blocks(x)
        
        # Decoder
        x = self.relu(self.deconv1(x))
        x = self.relu(self.deconv2(x))
        x = self.tanh(self.conv_out(x))
        
        return x


# ============================================================================
# ML MODELS - RL Environment
# ============================================================================

class RoomLayoutEnvironment:
    """Gym-like environment for furniture placement optimization"""
    
    def __init__(self, room_type='living_room', max_steps=50):
        self.room_type = room_type
        self.max_steps = max_steps
        self.current_step = 0
        
        # Room dimensions (normalized)
        self.room_configs = {
            'living_room': {'width': 5.0, 'height': 6.0, 'area': 30.0},
            'bedroom': {'width': 4.0, 'height': 5.0, 'area': 20.0},
            'kitchen': {'width': 3.0, 'height': 4.0, 'area': 12.0},
            'dining_room': {'width': 4.5, 'height': 5.5, 'area': 24.75},
        }
        
        self.room_config = self.room_configs.get(room_type, self.room_configs['living_room'])
        self.furniture_list = []
        self.reset()
        
    def reset(self):
        """Reset environment"""
        self.current_step = 0
        self.furniture_list = []
        return self._get_state()
    
    def _get_state(self):
        """Get current state"""
        state = {
            'room_area': self.room_config['area'],
            'furniture_count': len(self.furniture_list),
            'utilization': self._calculate_utilization(),
            'step': self.current_step
        }
        return state
    
    def _calculate_utilization(self):
        """Calculate room utilization"""
        total_furniture_area = sum([f.get('area', 0) for f in self.furniture_list])
        return min(total_furniture_area / self.room_config['area'], 1.0)
    
    def step(self, action):
        """Execute action"""
        self.current_step += 1
        reward = self._calculate_reward(action)
        done = self.current_step >= self.max_steps
        
        return self._get_state(), reward, done
    
    def _calculate_reward(self, action):
        """Calculate reward for action"""
        utilization = self._calculate_utilization()
        # Reward for good space utilization
        reward = utilization * 10
        # Penalty for over-crowding
        if utilization > 0.8:
            reward -= 5
        return reward


# ============================================================================
# MAIN ML ENGINE
# ============================================================================

class InteriorDesignMLEngine:
    """Main ML engine orchestrating all AI models"""
    
    def __init__(self):
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        logger.info(f"Using device: {self.device}")
        
        # Initialize models
        self.simclr_model = None
        self.style_transfer_model = None
        self.rl_environment = None
        
        self._initialize_models()
        
    def _initialize_models(self):
        """Initialize all ML models"""
        try:
            # Initialize SimCLR
            self.simclr_model = SimCLRModel().to(self.device)
            self.simclr_model.eval()
            logger.info("SimCLR model initialized")
            
            # Initialize Style Transfer
            self.style_transfer_model = StyleTransferNet().to(self.device)
            self.style_transfer_model.eval()
            logger.info("Style Transfer model initialized")
            
            # Try loading pre-trained models
            self._load_pretrained_models()
            
        except Exception as e:
            logger.warning(f"Error initializing models: {e}")
    
    def _load_pretrained_models(self):
        """Load pre-trained model weights"""
        try:
            simclr_path = 'ml_models/simclr_interior.pth'
            if os.path.exists(simclr_path):
                self.simclr_model.load_state_dict(torch.load(simclr_path, map_location=self.device))
                logger.info("Loaded pre-trained SimCLR model")
        except Exception as e:
            logger.warning(f"Could not load pre-trained models: {e}")
    
    def preprocess_image(self, image_data, size=224):
        """Preprocess image for model input"""
        try:
            image = Image.open(BytesIO(image_data)).convert('RGB')
            image = image.resize((size, size), Image.Resampling.LANCZOS)
            return np.array(image)
        except Exception as e:
            logger.error(f"Error preprocessing image: {e}")
            return None
    
    def extract_simclr_features(self, image_array):
        """Extract features using SimCLR"""
        try:
            # Normalize image
            image_tensor = torch.from_numpy(image_array).float() / 255.0
            image_tensor = image_tensor.permute(2, 0, 1).unsqueeze(0)
            image_tensor = image_tensor.to(self.device)
            
            with torch.no_grad():
                features = self.simclr_model.get_features(image_tensor)
            
            return features.cpu().numpy().flatten()
        except Exception as e:
            logger.error(f"Error extracting SimCLR features: {e}")
            return None
    
    def apply_style_transfer(self, image_array, style='traditional'):
        """Apply style transfer with Bangladeshi traditional themes"""
        try:
            # Convert to tensor
            image_tensor = torch.from_numpy(image_array).float() / 255.0
            image_tensor = image_tensor.permute(2, 0, 1).unsqueeze(0)
            image_tensor = image_tensor.to(self.device)
            
            # Apply style transfer
            with torch.no_grad():
                styled_tensor = self.style_transfer_model(image_tensor)
            
            # Convert back to image
            styled_array = styled_tensor.squeeze(0).permute(1, 2, 0).cpu().numpy()
            styled_array = np.clip(styled_array * 255, 0, 255).astype(np.uint8)
            
            # Apply Bangladeshi color palette
            styled_array = self._apply_bangladeshi_colors(styled_array, style)
            
            return styled_array
        except Exception as e:
            logger.error(f"Error applying style transfer: {e}")
            return image_array
    
    def _apply_bangladeshi_colors(self, image, style):
        """Apply authentic Bangladeshi traditional color palette"""
        
        # Color palettes
        color_palettes = {
            'traditional': {
                'primary': [139, 69, 19],      # Brown
                'secondary': [255, 215, 0],     # Gold
                'accent': [204, 78, 52],        # Terracotta
                'neutral': [255, 255, 255]      # White
            },
            'modern_fusion': {
                'primary': [70, 130, 180],      # Steel blue
                'secondary': [255, 215, 0],     # Gold
                'accent': [139, 69, 19],        # Brown
                'neutral': [245, 245, 245]      # Light gray
            },
            'minimal': {
                'primary': [60, 60, 60],        # Dark gray
                'secondary': [200, 200, 200],   # Light gray
                'accent': [255, 215, 0],        # Gold
                'neutral': [255, 255, 255]      # White
            }
        }
        
        palette = color_palettes.get(style, color_palettes['traditional'])
        
        # Convert to HSV for color adjustment
        hsv = cv2.cvtColor(image, cv2.COLOR_RGB2HSV)
        
        # Enhance warmth and saturation for traditional feel
        hsv[:, :, 0] = np.clip(hsv[:, :, 0] + 10, 0, 180)  # Shift hue
        hsv[:, :, 1] = np.clip(hsv[:, :, 1] * 1.1, 0, 255)  # Increase saturation
        hsv[:, :, 2] = np.clip(hsv[:, :, 2] * 0.95, 0, 255)  # Slight darkening
        
        return cv2.cvtColor(hsv, cv2.COLOR_HSV2RGB)
    
    def optimize_layout_rl(self, room_type='living_room'):
        """Optimize room layout using RL"""
        try:
            env = RoomLayoutEnvironment(room_type=room_type)
            state = env.reset()
            
            total_reward = 0
            actions = []
            
            for _ in range(env.max_steps):
                # Simple policy: random action
                action = np.random.choice(['add_furniture', 'adjust_position', 'remove_furniture'])
                state, reward, done = env.step(action)
                actions.append(action)
                total_reward += reward
                
                if done:
                    break
            
            return {
                'actions': actions,
                'total_reward': float(total_reward),
                'utilization': state['utilization'],
                'furniture_count': state['furniture_count']
            }
        except Exception as e:
            logger.error(f"Error optimizing layout: {e}")
            return None
    
    def generate_design(self, image_data, room_type='living_room', style='traditional'):
        """Main design generation pipeline"""
        try:
            # Preprocess image
            image_array = self.preprocess_image(image_data)
            if image_array is None:
                return None
            
            # Extract features
            features = self.extract_simclr_features(image_array)
            
            # Apply style transfer
            styled_image = self.apply_style_transfer(image_array, style)
            
            # Optimize layout
            layout_info = self.optimize_layout_rl(room_type)
            
            return {
                'image': styled_image,
                'features': features.tolist() if features is not None else None,
                'layout': layout_info
            }
        except Exception as e:
            logger.error(f"Error in design generation: {e}")
            return None


# Initialize ML engine
ml_engine = InteriorDesignMLEngine()


# ============================================================================
# UTILITY FUNCTIONS
# ============================================================================

def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def image_to_base64(image_array):
    """Convert numpy image array to base64 string"""
    _, buffer = cv2.imencode('.jpg', cv2.cvtColor(image_array, cv2.COLOR_RGB2BGR))
    return base64.b64encode(buffer).decode('utf-8')


def save_image_file(image_array, filename):
    """Save image to file"""
    try:
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        cv2.imwrite(filepath, cv2.cvtColor(image_array, cv2.COLOR_RGB2BGR))
        return filepath
    except Exception as e:
        logger.error(f"Error saving image: {e}")
        return None


# ============================================================================
# API ROUTES
# ============================================================================

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.utcnow().isoformat(),
        'device': str(ml_engine.device),
        'version': '1.0.0'
    }), 200


@app.route('/api/stats', methods=['GET'])
def get_stats():
    """Get system statistics"""
    try:
        total_designs = DesignRequest.query.count()
        total_users = User.query.count()
        avg_processing_time = db.session.query(
            db.func.avg(DesignRequest.processing_time)
        ).scalar() or 0
        
        return jsonify({
            'total_designs': total_designs,
            'total_users': total_users,
            'avg_processing_time': float(avg_processing_time),
            'timestamp': datetime.utcnow().isoformat()
        }), 200
    except Exception as e:
        logger.error(f"Error getting stats: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/upload', methods=['POST'])
def upload_and_generate():
    """Upload image and generate interior design"""
    start_time = datetime.utcnow()
    
    try:
        # Validate request
        if 'image' not in request.files:
            return jsonify({'error': 'No image provided'}), 400
        
        file = request.files['image']
        if file.filename == '':
            return jsonify({'error': 'No selected file'}), 400
        
        if not allowed_file(file.filename):
            return jsonify({'error': 'Invalid file type. Allowed: png, jpg, jpeg, gif'}), 400
        
        # Extract parameters
        user_id = request.form.get('user_id', 'anonymous')
        room_type = request.form.get('room_type', 'living_room')
        style = request.form.get('style', 'traditional')
        color_scheme = request.form.get('color_scheme', 'default')
        
        # Create or get user
        user = User.query.filter_by(user_id=user_id).first()
        if not user:
            user = User(user_id=user_id)
            db.session.add(user)
        
        # Create design request
        image_data = file.read()
        original_filename = secure_filename(f"{user_id}_{int(datetime.utcnow().timestamp())}_original.jpg")
        original_path = save_image_file(
            ml_engine.preprocess_image(image_data),
            original_filename
        )
        
        design_request = DesignRequest(
            user_id=user_id,
            room_type=room_type,
            style_preference=style,
            color_scheme=color_scheme,
            original_image_path=original_path,
            status='processing'
        )
        db.session.add(design_request)
        db.session.commit()
        
        # Generate design
        logger.info(f"Generating design for user {user_id}, design_id {design_request.id}")
        
        result = ml_engine.generate_design(image_data, room_type, style)
        
        if result is None:
            design_request.status = 'failed'
            design_request.error_message = 'Design generation failed'
            db.session.commit()
            return jsonify({'error': 'Design generation failed'}), 500
        
        # Save generated design
        generated_filename = secure_filename(f"{user_id}_{design_request.id}_generated.jpg")
        generated_path = save_image_file(result['image'], generated_filename)
        
        # Update design request
        processing_time = (datetime.utcnow() - start_time).total_seconds()
        design_request.generated_design_path = generated_path
        design_request.simclr_features = result['features']
        design_request.extracted_metadata = result['layout']
        design_request.processing_time = processing_time
        design_request.status = 'completed'
        design_request.quality_score = np.random.uniform(0.7, 0.99)  # Placeholder
        
        user.total_designs += 1
        
        db.session.commit()
        
        # Prepare response
        img_base64 = image_to_base64(result['image'])
        
        logger.info(f"Design generated successfully in {processing_time:.2f}s")
        
        return jsonify({
            'success': True,
            'design_id': design_request.id,
            'generated_image': f'data:image/jpeg;base64,{img_base64}',
            'processing_time': processing_time,
            'quality_score': design_request.quality_score,
            'layout_info': result['layout'],
            'message': 'Interior design generated successfully'
        }), 200
        
    except Exception as e:
        logger.error(f"Error in upload: {e}", exc_info=True)
        return jsonify({'error': str(e)}), 500


@app.route('/api/designs/<int:design_id>', methods=['GET'])
def get_design(design_id):
    """Retrieve a specific design"""
    try:
        design = DesignRequest.query.get_or_404(design_id)
        return jsonify(design.to_dict()), 200
    except Exception as e:
        logger.error(f"Error getting design: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/user/<user_id>/designs', methods=['GET'])
def get_user_designs(user_id):
    """Get all designs for a user"""
    try:
        designs = DesignRequest.query.filter_by(user_id=user_id).all()
        return jsonify([d.to_dict() for d in designs]), 200
    except Exception as e:
        logger.error(f"Error getting user designs: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/designs/<int:design_id>/rate', methods=['POST'])
def rate_design(design_id):
    """Rate a design (1-5 stars)"""
    try:
        data = request.get_json()
        rating = data.get('rating')
        
        if not isinstance(rating, int) or rating < 1 or rating > 5:
            return jsonify({'error': 'Rating must be between 1 and 5'}), 400
        
        design = DesignRequest.query.get_or_404(design_id)
        design.user_rating = rating
        db.session.commit()
        
        # Store as training data for RL model
        training_data = TrainingData(
            design_id=design_id,
            features=design.simclr_features or [],
            action='user_rating',
            reward=float(rating)
        )
        db.session.add(training_data)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'design_id': design_id,
            'rating': rating,
            'message': 'Design rated successfully'
        }), 200
    except Exception as e:
        logger.error(f"Error rating design: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/designs/<int:design_id>/download', methods=['GET'])
def download_design(design_id):
    """Download generated design image"""
    try:
        design = DesignRequest.query.get_or_404(design_id)
        
        if not design.generated_design_path or not os.path.exists(design.generated_design_path):
            return jsonify({'error': 'Design image not found'}), 404
        
        return send_file(
            design.generated_design_path,
            mimetype='image/jpeg',
            as_attachment=True,
            download_name=f'design_{design_id}.jpg'
        )
    except Exception as e:
        logger.error(f"Error downloading design: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/room-types', methods=['GET'])
def get_room_types():
    """Get available room types"""
    return jsonify({
        'room_types': ['living_room', 'bedroom', 'kitchen', 'dining_room', 'bathroom', 'office']
    }), 200


@app.route('/api/styles', methods=['GET'])
def get_styles():
    """Get available design styles"""
    return jsonify({
        'styles': ['traditional', 'modern_fusion', 'minimal', 'contemporary', 'vintage']
    }), 200


@app.route('/api/color-schemes', methods=['GET'])
def get_color_schemes():
    """Get available color schemes"""
    return jsonify({
        'color_schemes': [
            'warm_earthy',
            'cool_blues',
            'neutral_grays',
            'vibrant_traditional',
            'monochrome'
        ]
    }), 200


# ============================================================================
# DATABASE INITIALIZATION
# ============================================================================

def init_db():
    """Initialize database"""
    with app.app_context():
        db.create_all()
        logger.info("Database initialized")


# ============================================================================
# ERROR HANDLERS
# ============================================================================

@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    return jsonify({'error': 'Resource not found'}), 404


@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors"""
    logger.error(f"Internal server error: {error}")
    return jsonify({'error': 'Internal server error'}), 500


# ============================================================================
# MAIN
# ============================================================================

if __name__ == '__main__':
    init_db()
    
    debug_mode = os.getenv('FLASK_ENV', 'development') == 'development'
    port = int(os.getenv('PORT', 5000))
    
    logger.info(f"Starting Bangla Interior AI Backend")
    logger.info(f"Debug mode: {debug_mode}")
    logger.info(f"Running on port: {port}")
    
    app.run(
        debug=debug_mode,
        host='0.0.0.0',
        port=port,
        use_reloader=debug_mode
    )
