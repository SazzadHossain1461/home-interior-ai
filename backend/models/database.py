"""
Database Models for Bangla Interior AI
"""
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import json
from typing import Optional

db = SQLAlchemy()


class DesignRequest(db.Model):
    """Model for storing design generation requests"""
    __tablename__ = 'design_requests'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.String(100), nullable=False, index=True)
    room_type = db.Column(db.String(50), nullable=False)  # living_room, bedroom, kitchen, etc.
    style_preference = db.Column(db.String(100), nullable=False)  # traditional, modern, fusion, minimalist
    original_image_path = db.Column(db.String(255))
    generated_design_path = db.Column(db.String(255))
    design_data = db.Column(db.JSON)  # Stores design metadata
    status = db.Column(db.String(20), default='pending', index=True)  # pending, processing, completed, failed
    error_message = db.Column(db.Text)
    processing_time = db.Column(db.Float)  # Time taken in seconds
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<DesignRequest {self.id} - {self.user_id}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'room_type': self.room_type,
            'style_preference': self.style_preference,
            'status': self.status,
            'processing_time': self.processing_time,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }


class DesignFeedback(db.Model):
    """Model for storing user feedback on designs"""
    __tablename__ = 'design_feedback'
    
    id = db.Column(db.Integer, primary_key=True)
    design_id = db.Column(db.Integer, db.ForeignKey('design_requests.id'), nullable=False)
    user_id = db.Column(db.String(100), nullable=False)
    rating = db.Column(db.Integer, default=5)  # 1-5 stars
    comment = db.Column(db.Text)
    liked = db.Column(db.Boolean, default=False)
    improvements = db.Column(db.JSON)  # List of improvement suggestions
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    design = db.relationship('DesignRequest', backref='feedbacks')
    
    def to_dict(self):
        return {
            'id': self.id,
            'design_id': self.design_id,
            'rating': self.rating,
            'liked': self.liked,
            'created_at': self.created_at.isoformat()
        }


class RoomLayout(db.Model):
    """Model for storing optimized room layouts"""
    __tablename__ = 'room_layouts'
    
    id = db.Column(db.Integer, primary_key=True)
    design_id = db.Column(db.Integer, db.ForeignKey('design_requests.id'), nullable=False)
    room_width = db.Column(db.Float, nullable=False)
    room_depth = db.Column(db.Float, nullable=False)
    layout_data = db.Column(db.JSON)  # Furniture positions and rotations
    efficiency_score = db.Column(db.Float)  # 0-1 score for layout efficiency
    collision_count = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    design = db.relationship('DesignRequest', backref='layouts')
    
    def to_dict(self):
        return {
            'id': self.id,
            'room_width': self.room_width,
            'room_depth': self.room_depth,
            'efficiency_score': self.efficiency_score,
            'collision_count': self.collision_count
        }


class UserPreference(db.Model):
    """Model for storing user design preferences"""
    __tablename__ = 'user_preferences'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.String(100), unique=True, nullable=False)
    favorite_styles = db.Column(db.JSON)  # List of favorite styles
    favorite_colors = db.Column(db.JSON)  # List of preferred colors
    room_types = db.Column(db.JSON)  # Frequently used room types
    preferences_data = db.Column(db.JSON)  # Custom preferences
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, onupdate=datetime.utcnow)
    
    def to_dict(self):
        return {
            'user_id': self.user_id,
            'favorite_styles': self.favorite_styles,
            'favorite_colors': self.favorite_colors,
            'room_types': self.room_types
        }


class DesignTemplate(db.Model):
    """Model for storing pre-designed templates"""
    __tablename__ = 'design_templates'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    room_type = db.Column(db.String(50), nullable=False)
    style = db.Column(db.String(100), nullable=False)
    thumbnail_path = db.Column(db.String(255))
    design_data = db.Column(db.JSON)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'room_type': self.room_type,
            'style': self.style,
            'description': self.description
        }


class FeatureCache(db.Model):
    """Model for caching extracted features"""
    __tablename__ = 'feature_cache'
    
    id = db.Column(db.Integer, primary_key=True)
    image_hash = db.Column(db.String(64), unique=True, index=True)
    features = db.Column(db.JSON)  # Cached features
    model_version = db.Column(db.String(50))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'image_hash': self.image_hash,
            'model_version': self.model_version,
            'created_at': self.created_at.isoformat()
        }


class TrainingLog(db.Model):
    """Model for logging model training progress"""
    __tablename__ = 'training_logs'
    
    id = db.Column(db.Integer, primary_key=True)
    model_name = db.Column(db.String(100), nullable=False)
    epoch = db.Column(db.Integer)
    loss = db.Column(db.Float)
    accuracy = db.Column(db.Float)
    learning_rate = db.Column(db.Float)
    batch_size = db.Column(db.Integer)
    metadata = db.Column(db.JSON)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'model_name': self.model_name,
            'epoch': self.epoch,
            'loss': self.loss,
            'accuracy': self.accuracy
        }


class UserSession(db.Model):
    """Model for tracking user sessions"""
    __tablename__ = 'user_sessions'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.String(100), nullable=False, index=True)
    session_token = db.Column(db.String(255), unique=True, index=True)
    ip_address = db.Column(db.String(45))
    user_agent = db.Column(db.String(255))
    last_activity = db.Column(db.DateTime, default=datetime.utcnow)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'user_id': self.user_id,
            'last_activity': self.last_activity.isoformat(),
            'created_at': self.created_at.isoformat()
        }


class SystemLog(db.Model):
    """Model for system-wide logging"""
    __tablename__ = 'system_logs'
    
    id = db.Column(db.Integer, primary_key=True)
    log_level = db.Column(db.String(20))  # DEBUG, INFO, WARNING, ERROR
    message = db.Column(db.Text, nullable=False)
    component = db.Column(db.String(100))  # Component that logged
    metadata = db.Column(db.JSON)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    
    def to_dict(self):
        return {
            'log_level': self.log_level,
            'message': self.message,
            'component': self.component,
            'created_at': self.created_at.isoformat()
        }
