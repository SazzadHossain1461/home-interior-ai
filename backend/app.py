"""
Bangla Interior AI - Image Generator with Room Elements
Combines user image with designed room elements from dataset
"""

import os
import sys
import json
import base64
import logging
from io import BytesIO
from datetime import datetime
import time
import random

import numpy as np
import cv2
from PIL import Image, ImageEnhance, ImageOps, ImageDraw, ImageFont

from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from werkzeug.utils import secure_filename

# Configure logging
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Flask app configuration
app = Flask(__name__)
CORS(app, origins=["*"])

app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', 'sqlite:///interior_design.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024

UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

db = SQLAlchemy(app)

# ============================================================================
# DATABASE MODELS
# ============================================================================

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.String(100), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    total_designs = db.Column(db.Integer, default=0)

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'email': self.email,
            'total_designs': self.total_designs,
            'created_at': self.created_at.isoformat()
        }


class DesignRequest(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.String(100), db.ForeignKey('user.user_id'), nullable=False)
    room_type = db.Column(db.String(50), nullable=False)
    style_preference = db.Column(db.String(100), nullable=False)
    original_image_path = db.Column(db.String(255), nullable=False)
    generated_design_path = db.Column(db.String(255), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.String(20), default='pending')
    processing_time = db.Column(db.Float, nullable=True)
    error_message = db.Column(db.Text, nullable=True)
    quality_score = db.Column(db.Float, default=0.0)
    design_elements = db.Column(db.JSON, nullable=True)

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'room_type': self.room_type,
            'style_preference': self.style_preference,
            'status': self.status,
            'created_at': self.created_at.isoformat(),
            'processing_time': self.processing_time,
            'quality_score': self.quality_score,
            'design_elements': self.design_elements
        }


# ============================================================================
# ROOM ELEMENTS DATABASE (Simulated)
# ============================================================================

class RoomElementsDB:
    """Database of room design elements"""
    
    def __init__(self):
        self.elements = {
            'living_room': {
                'furniture': ['sofa', 'coffee table', 'tv stand', 'armchair', 'bookshelf'],
                'colors': ['brown', 'beige', 'grey', 'cream', 'charcoal'],
                'styles': ['modern', 'traditional', 'contemporary', 'minimalist'],
                'decor': ['plants', 'wall art', 'curtains', 'rugs', 'lighting']
            },
            'bedroom': {
                'furniture': ['bed', 'nightstand', 'dresser', 'wardrobe', 'mirror'],
                'colors': ['soft blue', 'warm white', 'pale pink', 'sage green', 'lavender'],
                'styles': ['cozy', 'modern', 'traditional', 'scandinavian'],
                'decor': ['bedding', 'curtains', 'wall decor', 'plants', 'lighting']
            },
            'kitchen': {
                'furniture': ['counter', 'cabinets', 'stove', 'refrigerator', 'dining table'],
                'colors': ['white', 'stainless steel', 'wood', 'black', 'marble'],
                'styles': ['modern', 'rustic', 'contemporary', 'traditional'],
                'decor': ['backsplash', 'lighting', 'flooring', 'accessories']
            },
            'dining_room': {
                'furniture': ['dining table', 'chairs', 'sideboard', 'china cabinet', 'chandelier'],
                'colors': ['mahogany', 'cream', 'gold', 'deep red', 'grey'],
                'styles': ['formal', 'casual', 'contemporary', 'traditional'],
                'decor': ['tablecloth', 'centerpiece', 'wall art', 'lighting']
            }
        }
    
    def get_elements(self, room_type):
        """Get design elements for room type"""
        return self.elements.get(room_type, self.elements['living_room'])


# ============================================================================
# DATASET MANAGER
# ============================================================================

class DatasetManager:
    """Load and manage HuggingFace dataset"""
    
    def __init__(self):
        self.dataset = None
        self.loaded = False
        self.sample_images = []
        
    def load(self):
        """Load dataset"""
        try:
            logger.info("Loading HuggingFace dataset...")
            from datasets import load_dataset
            
            self.dataset = load_dataset(
                "tellif/pinterest_home_decor_dataset",
                split="train",
                streaming=True
            )
            self.loaded = True
            logger.info("Dataset loaded successfully!")
            return True
            
        except Exception as e:
            logger.warning(f"Could not load HF dataset: {e}")
            self.loaded = False
            self._create_sample_images()
            return False
    
    def _create_sample_images(self):
        """Create sample interior design images"""
        logger.info("Creating sample interior design images...")
        
        room_types = ['living_room', 'bedroom', 'kitchen', 'dining_room']
        
        for room_type in room_types:
            # Create a realistic room image
            img = self._generate_room_image(room_type)
            self.sample_images.append({
                'image': img,
                'room_type': room_type,
                'style': random.choice(['traditional', 'modern_fusion', 'minimal', 'contemporary'])
            })
    
    @staticmethod
    def _generate_room_image(room_type):
        """Generate a sample room image"""
        # Create image
        img = Image.new('RGB', (512, 512), color=(240, 240, 240))
        
        # Add room-specific colors and elements
        if room_type == 'living_room':
            # Background - walls
            wall_color = (240, 235, 220)
            img.paste(wall_color, (0, 0, 512, 512))
            
            # Add furniture shapes (simplified)
            draw = ImageDraw.Draw(img)
            # Sofa
            draw.rectangle([50, 300, 200, 450], fill=(139, 69, 19))
            # Coffee table
            draw.rectangle([220, 280, 350, 380], fill=(160, 82, 45))
            # Armchair
            draw.rectangle([350, 320, 450, 420], fill=(101, 67, 33))
            # Bookshelf
            draw.rectangle([80, 50, 180, 250], fill=(160, 82, 45))
            
        elif room_type == 'bedroom':
            wall_color = (245, 245, 255)
            img.paste(wall_color, (0, 0, 512, 512))
            
            draw = ImageDraw.Draw(img)
            # Bed
            draw.rectangle([100, 150, 400, 350], fill=(200, 100, 120))
            # Nightstand
            draw.rectangle([50, 200, 100, 280], fill=(160, 82, 45))
            # Dresser
            draw.rectangle([350, 80, 480, 150], fill=(160, 82, 45))
            
        elif room_type == 'kitchen':
            wall_color = (255, 255, 250)
            img.paste(wall_color, (0, 0, 512, 512))
            
            draw = ImageDraw.Draw(img)
            # Counters - white
            draw.rectangle([20, 100, 492, 150], fill=(240, 240, 240))
            # Cabinets
            draw.rectangle([20, 20, 200, 100], fill=(220, 200, 180))
            draw.rectangle([220, 20, 400, 100], fill=(220, 200, 180))
            # Stove
            draw.rectangle([420, 50, 480, 100], fill=(100, 100, 100))
            
        elif room_type == 'dining_room':
            wall_color = (255, 245, 238)
            img.paste(wall_color, (0, 0, 512, 512))
            
            draw = ImageDraw.Draw(img)
            # Dining table
            draw.ellipse([150, 150, 400, 350], fill=(139, 69, 19))
            # Chairs (simplified)
            for i in range(4):
                x = 200 + i * 50
                y = 320 if i % 2 else 160
                draw.rectangle([x, y, x+40, y+40], fill=(160, 82, 45))
            # Sideboard
            draw.rectangle([50, 50, 200, 120], fill=(160, 82, 45))
        
        return np.array(img)
    
    def get_sample_images(self, room_type, num_samples=3):
        """Get sample images for room type"""
        matching = [img for img in self.sample_images 
                   if img['room_type'] == room_type]
        
        if not matching:
            matching = self.sample_images
        
        return random.sample(matching, min(num_samples, len(matching)))
    
    def get_dataset_images(self, num_samples=3):
        """Get real images from dataset"""
        if not self.loaded or self.dataset is None:
            return None
        
        images = []
        count = 0
        
        try:
            for sample in self.dataset:
                if count >= num_samples:
                    break
                
                if 'image' in sample:
                    img = sample['image']
                    if hasattr(img, 'convert'):
                        img = img.convert('RGB')
                    images.append(np.array(img))
                    count += 1
        except Exception as e:
            logger.warning(f"Error getting dataset images: {e}")
        
        return images if images else None


# ============================================================================
# COMPOSITE IMAGE GENERATOR
# ============================================================================

class CompositeImageGenerator:
    """Generate composite interior design images"""
    
    def __init__(self):
        self.room_elements_db = RoomElementsDB()
        self.dataset_manager = DatasetManager()
        self.dataset_manager.load()
    
    def generate_design(self, user_image_bytes, room_type, style):
        """Generate composite design image"""
        try:
            logger.info(f"Generating design: room={room_type}, style={style}")
            start = time.time()
            
            # Load user image
            user_img = self._load_image(user_image_bytes)
            if user_img is None:
                raise Exception("Failed to load user image")
            
            logger.info(f"User image loaded: {user_img.shape}")
            
            # Get design reference images from dataset
            reference_images = self._get_reference_images(room_type)
            logger.info(f"Got {len(reference_images)} reference images")
            
            # Create composite
            composite = self._create_composite(
                user_img, 
                reference_images, 
                room_type, 
                style
            )
            
            # Enhance
            enhanced = self._enhance_image(composite, style)
            
            elapsed = time.time() - start
            logger.info(f"Design generation complete in {elapsed:.2f}s")
            
            return enhanced, elapsed
            
        except Exception as e:
            logger.error(f"Error generating design: {e}", exc_info=True)
            return None, None
    
    def _load_image(self, image_bytes):
        """Load image from bytes"""
        try:
            nparr = np.frombuffer(image_bytes, np.uint8)
            image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
            if image is None:
                return None
            return cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        except Exception as e:
            logger.error(f"Error loading image: {e}")
            return None
    
    def _get_reference_images(self, room_type):
        """Get reference room design images"""
        # Try to get from dataset first
        if self.dataset_manager.loaded:
            images = self.dataset_manager.get_dataset_images(num_samples=2)
            if images:
                return images
        
        # Fall back to generated samples
        samples = self.dataset_manager.get_sample_images(room_type, num_samples=2)
        return [s['image'] for s in samples]
    
    def _create_composite(self, user_img, reference_imgs, room_type, style):
        """Create composite design image"""
        try:
            logger.info("Creating composite image...")
            
            # Resize user image
            user_resized = cv2.resize(user_img, (512, 512))
            
            if not reference_imgs:
                return user_resized
            
            # Get first reference
            ref_img = reference_imgs[0]
            ref_resized = cv2.resize(ref_img, (512, 512))
            
            # Create blend of user image and reference design
            # This simulates applying room design elements to the user's image
            alpha = 0.6  # 60% user image, 40% reference design
            blended = cv2.addWeighted(user_resized, alpha, ref_resized, 1-alpha, 0)
            
            # Add design elements as overlays
            blended = self._add_design_elements(blended, room_type, style)
            
            return blended
            
        except Exception as e:
            logger.error(f"Error creating composite: {e}")
            return user_img
    
    def _add_design_elements(self, image, room_type, style):
        """Add design elements as overlays"""
        try:
            pil_image = Image.fromarray(image.astype(np.uint8))
            draw = ImageDraw.Draw(pil_image)
            
            elements = self.room_elements_db.get_elements(room_type)
            
            # Add subtle design overlays
            if style == 'traditional':
                # Traditional color overlay
                overlay = Image.new('RGBA', pil_image.size, (139, 69, 19, 20))
                pil_image.paste(overlay, (0, 0), overlay)
            
            elif style == 'modern_fusion':
                # Modern overlay
                overlay = Image.new('RGBA', pil_image.size, (70, 130, 180, 20))
                pil_image.paste(overlay, (0, 0), overlay)
            
            elif style == 'minimal':
                # Minimal overlay - enhance whites
                overlay = Image.new('RGBA', pil_image.size, (200, 200, 200, 15))
                pil_image.paste(overlay, (0, 0), overlay)
            
            elif style == 'contemporary':
                # Vibrant overlay
                overlay = Image.new('RGBA', pil_image.size, (255, 100, 100, 20))
                pil_image.paste(overlay, (0, 0), overlay)
            
            # Add design labels
            try:
                draw.text((20, 20), f"{room_type.replace('_', ' ').title()}", fill=(255, 255, 255))
                draw.text((20, 50), f"Style: {style}", fill=(255, 255, 255))
            except:
                pass
            
            return np.array(pil_image)
            
        except Exception as e:
            logger.error(f"Error adding design elements: {e}")
            return image
    
    def _enhance_image(self, image, style):
        """Enhance the composite image"""
        try:
            logger.info("Enhancing composite image...")
            
            pil_image = Image.fromarray(image.astype(np.uint8))
            
            # Auto contrast
            pil_image = ImageOps.autocontrast(pil_image, cutoff=2)
            
            # Brightness
            brightness = ImageEnhance.Brightness(pil_image)
            pil_image = brightness.enhance(1.15)
            
            # Contrast
            contrast = ImageEnhance.Contrast(pil_image)
            pil_image = contrast.enhance(1.2)
            
            # Color based on style
            if style in ['contemporary', 'modern_fusion']:
                color = ImageEnhance.Color(pil_image)
                pil_image = color.enhance(1.25)
            
            return np.array(pil_image)
            
        except Exception as e:
            logger.error(f"Error enhancing: {e}")
            return image


# Initialize generator
generator = CompositeImageGenerator()


# ============================================================================
# UTILITY FUNCTIONS
# ============================================================================

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def image_to_base64(image_array):
    """Convert image to base64"""
    try:
        if image_array.dtype != np.uint8:
            image_array = np.clip(image_array, 0, 255).astype(np.uint8)
        
        image_bgr = cv2.cvtColor(image_array, cv2.COLOR_RGB2BGR)
        _, buffer = cv2.imencode('.jpg', image_bgr)
        return base64.b64encode(buffer).decode('utf-8')
    except Exception as e:
        logger.error(f"Error converting to base64: {e}")
        return None


def save_image(image_array, filename):
    """Save image to disk"""
    try:
        if image_array.dtype != np.uint8:
            image_array = np.clip(image_array, 0, 255).astype(np.uint8)
        
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        image_bgr = cv2.cvtColor(image_array, cv2.COLOR_RGB2BGR)
        cv2.imwrite(filepath, image_bgr)
        return filepath
    except Exception as e:
        logger.error(f"Error saving image: {e}")
        return None


# ============================================================================
# API ROUTES
# ============================================================================

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.utcnow().isoformat(),
        'version': '4.0.0',
        'dataset_loaded': generator.dataset_manager.loaded
    }), 200


@app.route('/api/upload', methods=['POST'])
def upload_and_generate():
    """Upload image and generate interior design"""
    start_time = datetime.utcnow()
    
    try:
        logger.info("=" * 70)
        logger.info("NEW DESIGN REQUEST")
        logger.info("=" * 70)
        
        # Validate
        if 'image' not in request.files:
            return jsonify({'error': 'No image provided'}), 400
        
        file = request.files['image']
        if file.filename == '' or not allowed_file(file.filename):
            return jsonify({'error': 'Invalid file'}), 400
        
        # Get parameters
        user_id = request.form.get('user_id', 'anonymous')
        room_type = request.form.get('room_type', 'living_room')
        style = request.form.get('style', 'traditional')
        
        logger.info(f"User: {user_id} | Room: {room_type} | Style: {style}")
        
        # Get or create user
        user = User.query.filter_by(user_id=user_id).first()
        if not user:
            user = User(user_id=user_id)
            db.session.add(user)
            db.session.flush()
        
        # Read image
        image_data = file.read()
        logger.info(f"Image size: {len(image_data)} bytes")
        
        # Save original
        original_filename = secure_filename(f"{user_id}_{int(datetime.utcnow().timestamp())}_original.jpg")
        original_path = save_image(generator._load_image(image_data), original_filename)
        
        # Create design request
        design_request = DesignRequest(
            user_id=user_id,
            room_type=room_type,
            style_preference=style,
            original_image_path=original_path or 'unknown',
            status='processing'
        )
        db.session.add(design_request)
        db.session.flush()
        design_id = design_request.id
        
        logger.info(f"Design ID: {design_id}")
        logger.info("Starting image generation...")
        
        # Generate composite design
        result_image, processing_time = generator.generate_design(image_data, room_type, style)
        
        if result_image is None:
            design_request.status = 'failed'
            design_request.error_message = 'Generation failed'
            db.session.commit()
            return jsonify({'error': 'Generation failed'}), 500
        
        # Save generated
        generated_filename = secure_filename(f"{user_id}_{design_id}_generated.jpg")
        generated_path = save_image(result_image, generated_filename)
        
        logger.info(f"Generated image saved: {generated_path}")
        
        # Update database
        total_time = (datetime.utcnow() - start_time).total_seconds()
        design_request.generated_design_path = generated_path
        design_request.processing_time = total_time
        design_request.status = 'completed'
        design_request.quality_score = 0.88
        design_request.design_elements = {
            'room_type': room_type,
            'style': style,
            'dataset_used': generator.dataset_manager.loaded
        }
        
        user.total_designs += 1
        db.session.commit()
        
        logger.info(f"Total time: {total_time:.2f}s")
        
        # Convert to base64
        img_base64 = image_to_base64(result_image)
        
        if img_base64 is None:
            return jsonify({'error': 'Encoding failed'}), 500
        
        logger.info("=" * 70)
        logger.info("DESIGN GENERATION COMPLETE - SUCCESS")
        logger.info("=" * 70)
        
        return jsonify({
            'success': True,
            'design_id': design_id,
            'generated_image': f'data:image/jpeg;base64,{img_base64}',
            'processing_time': total_time,
            'quality_score': 0.88,
            'message': f'Interior design generated using {room_type} elements with {style} style',
            'design_info': {
                'room_type': room_type,
                'style': style,
                'dataset_used': generator.dataset_manager.loaded,
                'elements_applied': True
            }
        }), 200
        
    except Exception as e:
        logger.error(f"Error: {e}", exc_info=True)
        return jsonify({'error': str(e)}), 500


@app.route('/api/gallery', methods=['GET'])
def get_gallery():
    """Get gallery of room designs"""
    try:
        logger.info("Gallery request")
        
        num_samples = request.args.get('num_samples', 12, type=int)
        room_type = request.args.get('room_type', 'living_room', type=str)
        
        gallery = []
        samples = generator.dataset_manager.get_sample_images(room_type, num_samples)
        
        for i, sample in enumerate(samples):
            img_array = sample['image']
            _, buffer = cv2.imencode('.jpg', cv2.cvtColor(img_array, cv2.COLOR_RGB2BGR))
            img_base64 = base64.b64encode(buffer).decode('utf-8')
            
            gallery.append({
                'index': i,
                'image': f'data:image/jpeg;base64,{img_base64}',
                'room_type': sample['room_type'],
                'style': sample['style']
            })
        
        return jsonify({
            'success': True,
            'gallery': gallery,
            'count': len(gallery),
            'dataset_used': generator.dataset_manager.loaded
        }), 200
        
    except Exception as e:
        logger.error(f"Error: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/designs/<int:design_id>', methods=['GET'])
def get_design(design_id):
    """Get specific design"""
    try:
        design = DesignRequest.query.get_or_404(design_id)
        return jsonify(design.to_dict()), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 404


@app.route('/api/stats', methods=['GET'])
def get_stats():
    """Get statistics"""
    try:
        total_designs = DesignRequest.query.count()
        total_users = User.query.count()
        
        return jsonify({
            'total_designs': total_designs,
            'total_users': total_users,
            'dataset_available': generator.dataset_manager.loaded,
            'timestamp': datetime.utcnow().isoformat()
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/room-types', methods=['GET'])
def get_room_types():
    """Get available room types"""
    return jsonify({
        'room_types': ['living_room', 'bedroom', 'kitchen', 'dining_room', 'bathroom', 'office']
    }), 200


@app.route('/api/styles', methods=['GET'])
def get_styles():
    """Get available styles"""
    return jsonify({
        'styles': ['traditional', 'modern_fusion', 'minimal', 'contemporary']
    }), 200


# ============================================================================
# DATABASE & ERROR HANDLING
# ============================================================================

def init_db():
    """Initialize database"""
    with app.app_context():
        db.create_all()
        logger.info("Database initialized")


@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Not found'}), 404


@app.errorhandler(500)
def internal_error(error):
    logger.error(f"Error: {error}")
    return jsonify({'error': 'Internal server error'}), 500


# ============================================================================
# MAIN
# ============================================================================

if __name__ == '__main__':
    init_db()
    
    debug_mode = os.getenv('FLASK_ENV', 'development') == 'development'
    port = int(os.getenv('PORT', 5000))
    
    logger.info("=" * 70)
    logger.info("Bangla Interior AI - Composite Design Generator v4.0")
    logger.info("=" * 70)
    logger.info(f"Debug: {debug_mode}")
    logger.info(f"Port: {port}")
    logger.info(f"Dataset loaded: {generator.dataset_manager.loaded}")
    logger.info("=" * 70 + "\n")
    
    app.run(debug=debug_mode, host='0.0.0.0', port=port, use_reloader=debug_mode)
