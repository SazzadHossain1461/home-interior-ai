"""
Configuration settings for Bangla Interior AI Backend
"""
import os
from datetime import timedelta

class Config:
    """Base configuration"""
    # Flask settings
    SECRET_KEY = os.getenv('SECRET_KEY', 'bangla-interior-ai-secret-key-2024')
    DEBUG = False
    TESTING = False
    
    # Database
    SQLALCHEMY_DATABASE_URI = os.getenv(
        'DATABASE_URL',
        'sqlite:///bangla_interior_ai.db'
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # API Settings
    JSON_SORT_KEYS = False
    MAX_CONTENT_LENGTH = 50 * 1024 * 1024  # 50MB max upload
    
    # CORS settings
    CORS_ORIGINS = ["http://localhost:3000", "http://localhost:5000"]
    
    # ML Model settings
    MODEL_CACHE_DIR = os.path.join(os.path.dirname(__file__), '../ml_models/cache')
    DEVICE = 'cuda' if os.getenv('USE_CUDA', 'false').lower() == 'true' else 'cpu'
    
    # Image processing
    IMAGE_SIZE = 512
    THUMBNAIL_SIZE = 224
    ALLOWED_EXTENSIONS = {'jpg', 'jpeg', 'png', 'webp'}
    
    # Redis cache (optional)
    REDIS_URL = os.getenv('REDIS_URL', 'redis://localhost:6379/0')
    CACHE_TYPE = 'simple'  # Use 'redis' for production
    CACHE_DEFAULT_TIMEOUT = 300
    
    # Session settings
    PERMANENT_SESSION_LIFETIME = timedelta(days=7)
    SESSION_COOKIE_SECURE = True
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
    
    # Logging
    LOG_LEVEL = 'INFO'
    LOG_FILE = 'logs/app.log'


class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True
    SESSION_COOKIE_SECURE = False
    CORS_ORIGINS = ["*"]


class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    TESTING = False
    SESSION_COOKIE_SECURE = True


class TestingConfig(Config):
    """Testing configuration"""
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    WTF_CSRF_ENABLED = False


# Configuration dictionary
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}
