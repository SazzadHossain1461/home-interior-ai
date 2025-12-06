"""
Database models for interior design application
"""

from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import uuid

db = SQLAlchemy()


class User(db.Model):
    """User model"""
    __tablename__ = 'users'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    username = db.Column(db.String(100), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    designs = db.relationship('DesignRequest', backref='user', lazy=True, cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<User {self.username}>'


class DesignRequest(db.Model):
    """Design request model"""
    __tablename__ = 'design_requests'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.String(36), db.ForeignKey('users.id'), nullable=False)
    room_type = db.Column(db.String(50), nullable=False)
    style_preference = db.Column(db.String(100), nullable=False)
    original_image = db.Column(db.LargeBinary, nullable=False)
    generated_design = db.Column(db.LargeBinary)
    layout_data = db.Column(db.JSON)  # Store furniture layout
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    status = db.Column(db.String(20), default='pending')  # pending, processing, completed, failed
    processing_time = db.Column(db.Float)  # Processing time in seconds
    
    def __repr__(self):
        return f'<DesignRequest {self.id}>'


class AIMetrics(db.Model):
    """Model performance metrics"""
    __tablename__ = 'ai_metrics'
    
    id = db.Column(db.Integer, primary_key=True)
    model_name = db.Column(db.String(100), nullable=False)
    metric_type = db.Column(db.String(50))  # accuracy, loss, etc.
    value = db.Column(db.Float)
    epoch = db.Column(db.Integer)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<AIMetrics {self.model_name}: {self.metric_type}>'


class SystemLog(db.Model):
    """System operation logs"""
    __tablename__ = 'system_logs'
    
    id = db.Column(db.Integer, primary_key=True)
    log_level = db.Column(db.String(20))  # INFO, WARNING, ERROR
    message = db.Column(db.Text)
    module = db.Column(db.String(100))
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<SystemLog {self.log_level}: {self.message[:50]}>'


class RoomTemplate(db.Model):
    """Room design templates"""
    __tablename__ = 'room_templates'
    
    id = db.Column(db.Integer, primary_key=True)
    room_type = db.Column(db.String(50), nullable=False)
    style = db.Column(db.String(100))
    template_image = db.Column(db.LargeBinary)
    furniture_layout = db.Column(db.JSON)
    color_palette = db.Column(db.JSON)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<RoomTemplate {self.room_type}: {self.style}>'
