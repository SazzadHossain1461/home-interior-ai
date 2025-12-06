"""
API routes for design upload and generation
"""
from flask import Blueprint, request, jsonify
from werkzeug.utils import secure_filename
import os
import logging
from datetime import datetime
from utils.image_utils import load_image, save_image
from utils.design_generator import DesignGenerator
from database.models import db, DesignRequest, DesignMetrics, UserFeedback
from config.settings import get_config

logger = logging.getLogger(__name__)

design_bp = Blueprint('design', __name__, url_prefix='/api/design')

# Initialize global design generator (will be set during app initialization)
design_generator = None
config = get_config()


def set_design_generator(generator):
    """Set the global design generator"""
    global design_generator
    design_generator = generator


@design_bp.route('/upload', methods=['POST'])
def upload_and_generate():
    """
    Upload room image and generate interior design
    
    Request:
        - image: image file
        - room_type: type of room (living_room, bedroom, etc.)
        - style: design style (traditional, modern, etc.)
        - user_id: user identifier
        
    Response:
        {
            "success": bool,
            "design_id": int,
            "generated_image": base64_string,
            "metrics": {...},
            "processing_time": float
        }
    """
    try:
        # Validate request
        if 'image' not in request.files:
            return jsonify({'error': 'No image provided'}), 400
        
        file = request.files['image']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        # Validate file extension
        if not allowed_file(file.filename):
            return jsonify({'error': 'Invalid file type'}), 400
        
        # Get parameters
        room_type = request.form.get('room_type', 'living_room')
        style = request.form.get('style', 'traditional')
        user_id = request.form.get('user_id', 'anonymous')
        
        # Validate parameters
        if room_type not in config.ROOM_TYPES:
            return jsonify({'error': f'Invalid room type. Must be one of {config.ROOM_TYPES}'}), 400
        
        if style not in config.DESIGN_STYLES:
            return jsonify({'error': f'Invalid style. Must be one of {config.DESIGN_STYLES}'}), 400
        
        # Read image data
        image_data = file.read()
        
        # Load and preprocess image
        image = load_image(image_data, size=(config.IMAGE_SIZE, config.IMAGE_SIZE))
        if image is None:
            return jsonify({'error': 'Failed to load image'}), 400
        
        # Create design request in database
        design_request = DesignRequest(
            user_id=user_id,
            room_type=room_type,
            style_preference=style,
            original_image_path='temp',
            status='processing'
        )
        db.session.add(design_request)
        db.session.flush()
        
        design_id = design_request.id
        
        # Generate design
        if design_generator is None:
            logger.warning("Design generator not initialized")
            result = {
                'success': False,
                'error': 'Service not available',
                'generated_image': image,
                'metrics': {},
                'processing_time': 0
            }
        else:
            result = design_generator.generate_design(
                image, room_type, style,
                apply_style_transfer=True,
                optimize_layout=True
            )
        
        # Save result to database
        design_request.status = 'completed' if result['success'] else 'failed'
        design_request.processing_time = result.get('processing_time', 0)
        
        if result['success']:
            # Save generated image
            generated_image = result.get('generated_image', image)
            design_request.generated_design_data = save_image(generated_image)
            design_request.design_metadata = result.get('metadata', {})
            
            # Save metrics
            metrics = result.get('metrics', {})
            design_metrics = DesignMetrics(
                design_request_id=design_id,
                color_harmony_score=metrics.get('color_harmony', 0),
                spatial_efficiency=metrics.get('spatial_efficiency', 0),
                cultural_authenticity=metrics.get('cultural_authenticity', 0),
                overall_quality=metrics.get('overall_quality', 0)
            )
            db.session.add(design_metrics)
        else:
            design_request.error_message = result.get('error', 'Unknown error')
        
        db.session.commit()
        
        # Prepare response
        response = {
            'success': result['success'],
            'design_id': design_id,
            'room_type': room_type,
            'style': style,
            'processing_time': result.get('processing_time', 0),
            'metrics': result.get('metrics', {})
        }
        
        # Add generated image if successful
        if result['success']:
            generated_image = result.get('generated_image', image)
            image_bytes = save_image(generated_image)
            import base64
            img_base64 = base64.b64encode(image_bytes).decode('utf-8')
            response['generated_image'] = f'data:image/jpeg;base64,{img_base64}'
        else:
            response['error'] = result.get('error', 'Design generation failed')
        
        return jsonify(response), 200
        
    except Exception as e:
        logger.error(f"Error in upload endpoint: {e}")
        return jsonify({'error': str(e)}), 500


@design_bp.route('/<int:design_id>', methods=['GET'])
def get_design(design_id):
    """Get specific design by ID"""
    try:
        design = DesignRequest.query.get_or_404(design_id)
        
        response = design.to_dict()
        
        # Add metrics if available
        metrics = DesignMetrics.query.filter_by(design_request_id=design_id).first()
        if metrics:
            response['metrics'] = metrics.to_dict()
        
        return jsonify(response), 200
        
    except Exception as e:
        logger.error(f"Error fetching design: {e}")
        return jsonify({'error': str(e)}), 500


@design_bp.route('/user/<user_id>', methods=['GET'])
def get_user_designs(user_id):
    """Get all designs for a user"""
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 10, type=int)
        
        # Query designs
        paginated = DesignRequest.query.filter_by(user_id=user_id).paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        designs = [design.to_dict() for design in paginated.items]
        
        return jsonify({
            'designs': designs,
            'total': paginated.total,
            'pages': paginated.pages,
            'current_page': page
        }), 200
        
    except Exception as e:
        logger.error(f"Error fetching user designs: {e}")
        return jsonify({'error': str(e)}), 500


@design_bp.route('/<int:design_id>/feedback', methods=['POST'])
def submit_feedback(design_id):
    """Submit user feedback for a design"""
    try:
        data = request.get_json()
        
        # Validate design exists
        design = DesignRequest.query.get_or_404(design_id)
        
        # Create feedback record
        feedback = UserFeedback(
            design_request_id=design_id,
            rating=data.get('rating'),
            comment=data.get('comment', ''),
            liked_elements=data.get('liked_elements', []),
            disliked_elements=data.get('disliked_elements', []),
            would_purchase=data.get('would_purchase', False)
        )
        
        db.session.add(feedback)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'feedback_id': feedback.id,
            'message': 'Feedback submitted successfully'
        }), 201
        
    except Exception as e:
        logger.error(f"Error submitting feedback: {e}")
        return jsonify({'error': str(e)}), 500


@design_bp.route('/stats', methods=['GET'])
def get_statistics():
    """Get design generation statistics"""
    try:
        total_designs = DesignRequest.query.count()
        completed_designs = DesignRequest.query.filter_by(status='completed').count()
        
        # Get average metrics
        avg_metrics = db.session.query(
            db.func.avg(DesignMetrics.color_harmony_score).label('avg_color_harmony'),
            db.func.avg(DesignMetrics.spatial_efficiency).label('avg_spatial_efficiency'),
            db.func.avg(DesignMetrics.cultural_authenticity).label('avg_cultural_authenticity'),
            db.func.avg(DesignMetrics.overall_quality).label('avg_overall_quality')
        ).first()
        
        # Get popular styles
        popular_styles = db.session.query(
            DesignRequest.style_preference,
            db.func.count(DesignRequest.id).label('count')
        ).group_by(DesignRequest.style_preference).order_by(
            db.func.count(DesignRequest.id).desc()
        ).limit(5).all()
        
        return jsonify({
            'total_designs': total_designs,
            'completed_designs': completed_designs,
            'average_metrics': {
                'color_harmony': float(avg_metrics.avg_color_harmony or 0),
                'spatial_efficiency': float(avg_metrics.avg_spatial_efficiency or 0),
                'cultural_authenticity': float(avg_metrics.avg_cultural_authenticity or 0),
                'overall_quality': float(avg_metrics.avg_overall_quality or 0)
            },
            'popular_styles': [{'style': style, 'count': count} for style, count in popular_styles]
        }), 200
        
    except Exception as e:
        logger.error(f"Error fetching statistics: {e}")
        return jsonify({'error': str(e)}), 500


def allowed_file(filename):
    """Check if file is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in config.ALLOWED_EXTENSIONS
