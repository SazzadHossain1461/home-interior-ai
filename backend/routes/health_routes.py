"""
Health and utility API routes
"""
from flask import Blueprint, jsonify
from datetime import datetime
import logging
from database.models import db, SystemLog

logger = logging.getLogger(__name__)

health_bp = Blueprint('health', __name__, url_prefix='/api')


@health_bp.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    try:
        # Check database connection
        db.session.execute('SELECT 1')
        db._session.commit()
        db_status = 'healthy'
    except Exception as e:
        logger.error(f"Database health check failed: {e}")
        db_status = 'unhealthy'
    
    return jsonify({
        'status': 'healthy' if db_status == 'healthy' else 'degraded',
        'timestamp': datetime.utcnow().isoformat(),
        'database': db_status,
        'version': '1.0.0'
    }), 200


@health_bp.route('/config', methods=['GET'])
def get_config():
    """Get API configuration"""
    from config.settings import config as cfg
    
    return jsonify({
        'room_types': cfg.get('development').ROOM_TYPES,
        'design_styles': cfg.get('development').DESIGN_STYLES,
        'max_file_size': cfg.get('development').MAX_CONTENT_LENGTH,
        'image_size': cfg.get('development').IMAGE_SIZE
    }), 200


@health_bp.route('/system/logs', methods=['GET'])
def get_system_logs():
    """Get recent system logs"""
    try:
        limit = request.args.get('limit', 100, type=int)
        level = request.args.get('level', None)
        
        query = SystemLog.query.order_by(SystemLog.timestamp.desc())
        
        if level:
            query = query.filter_by(level=level)
        
        logs = query.limit(limit).all()
        
        return jsonify({
            'logs': [log.to_dict() for log in logs],
            'count': len(logs)
        }), 200
        
    except Exception as e:
        logger.error(f"Error fetching logs: {e}")
        return jsonify({'error': str(e)}), 500


from flask import request
