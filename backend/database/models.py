"""
Database models for Bangla Interior AI
"""
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import json

db = SQLAlchemy()


class DesignRequest(db.Model):
    """Model for storing design requests"""
    __tablename__ = 'design_requests'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.String(100), nullable=False, index=True)
    room_type = db.Column(db.String(50), nullable=False)
    style_preference = db.Column(db.String(100), nullable=False)
    original_image_path = db.Column(db.String(500), nullable=False)
    generated_design_path = db.Column(db.String(500))
    generated_design_data = db.Column(db.LargeBinary)
    design_metadata = db.Column(db.JSON, default={})
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    status = db.Column(db.String(20), default='pending', index=True)
    error_message = db.Column(db.Text)
    processing_time = db.Column(db.Float)
    
    # Relationships
    design_metrics = db.relationship('DesignMetrics', backref='design_request', lazy=True, cascade='all, delete-orphan')
    user_feedback = db.relationship('UserFeedback', backref='design_request', lazy=True, cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<DesignRequest {self.id}: {self.room_type}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'room_type': self.room_type,
            'style_preference': self.style_preference,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat(),
            'status': self.status,
            'processing_time': self.processing_time,
            'metadata': self.design_metadata
        }


class DesignMetrics(db.Model):
    """Model for storing design quality metrics"""
    __tablename__ = 'design_metrics'
    
    id = db.Column(db.Integer, primary_key=True)
    design_request_id = db.Column(db.Integer, db.ForeignKey('design_requests.id'), nullable=False)
    color_harmony_score = db.Column(db.Float)
    spatial_efficiency = db.Column(db.Float)
    cultural_authenticity = db.Column(db.Float)
    overall_quality = db.Column(db.Float)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'color_harmony': self.color_harmony_score,
            'spatial_efficiency': self.spatial_efficiency,
            'cultural_authenticity': self.cultural_authenticity,
            'overall_quality': self.overall_quality
        }


class UserFeedback(db.Model):
    """Model for storing user feedback"""
    __tablename__ = 'user_feedback'
    
    id = db.Column(db.Integer, primary_key=True)
    design_request_id = db.Column(db.Integer, db.ForeignKey('design_requests.id'), nullable=False)
    rating = db.Column(db.Integer)  # 1-5 scale
    comment = db.Column(db.Text)
    liked_elements = db.Column(db.JSON, default=[])
    disliked_elements = db.Column(db.JSON, default=[])
    would_purchase = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'rating': self.rating,
            'comment': self.comment,
            'liked_elements': self.liked_elements,
            'disliked_elements': self.disliked_elements,
            'would_purchase': self.would_purchase
        }


class AdminUser(db.Model):
    """Model for admin users"""
    __tablename__ = 'admin_users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    is_active = db.Column(db.Boolean, default=True)
    role = db.Column(db.String(50), default='editor')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime)
    
    def __repr__(self):
        return f'<AdminUser {self.username}>'


class TrainingData(db.Model):
    """Model for storing training data for RL models"""
    __tablename__ = 'training_data'
    
    id = db.Column(db.Integer, primary_key=True)
    room_type = db.Column(db.String(50), nullable=False)
    design_style = db.Column(db.String(100), nullable=False)
    room_dimensions = db.Column(db.JSON)  # {width, height, depth}
    furniture_placement = db.Column(db.JSON)
    reward_score = db.Column(db.Float)
    episode = db.Column(db.Integer)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'room_type': self.room_type,
            'design_style': self.design_style,
            'room_dimensions': self.room_dimensions,
            'furniture_placement': self.furniture_placement,
            'reward_score': self.reward_score,
            'episode': self.episode
        }


class SystemLog(db.Model):
    """Model for storing system logs"""
    __tablename__ = 'system_logs'
    
    id = db.Column(db.Integer, primary_key=True)
    level = db.Column(db.String(20))
    message = db.Column(db.Text)
    component = db.Column(db.String(100))
    timestamp = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    metadata = db.Column(db.JSON, default={})
    
    def to_dict(self):
        return {
            'level': self.level,
            'message': self.message,
            'component': self.component,
            'timestamp': self.timestamp.isoformat(),
            'metadata': self.metadata
        }
