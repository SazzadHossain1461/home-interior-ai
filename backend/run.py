#!/usr/bin/env python
"""
Startup script for Bangla Interior AI Backend
"""

import os
import sys
import logging
from pathlib import Path

# Add backend directory to Python path
backend_dir = Path(__file__).parent
sys.path.insert(0, str(backend_dir))

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def create_directories():
    """Create necessary directories"""
    directories = [
        'uploads',
        'ml_models',
        'logs',
        'static',
        'templates'
    ]
    
    for directory in directories:
        path = os.path.join(backend_dir, directory)
        os.makedirs(path, exist_ok=True)
        logger.info(f"Created/verified directory: {path}")


def check_dependencies():
    """Check if all required dependencies are installed"""
    try:
        import torch
        import tensorflow as tf
        import flask
        import numpy as np
        import cv2
        
        logger.info(f"✓ PyTorch version: {torch.__version__}")
        logger.info(f"✓ TensorFlow version: {tf.__version__}")
        logger.info(f"✓ Flask version: {flask.__version__}")
        logger.info(f"✓ NumPy version: {np.__version__}")
        logger.info(f"✓ OpenCV version: {cv2.__version__}")
        
        # Check GPU availability
        if torch.cuda.is_available():
            logger.info(f"✓ GPU available: {torch.cuda.get_device_name(0)}")
            logger.info(f"  CUDA version: {torch.version.cuda}")
        else:
            logger.warning("! GPU not available, will use CPU")
        
        return True
    except ImportError as e:
        logger.error(f"✗ Missing dependency: {e}")
        logger.error("Please install all requirements: pip install -r requirements.txt")
        return False


def setup_environment():
    """Setup environment variables and configuration"""
    if not os.path.exists('.env'):
        logger.warning("! .env file not found. Using default configuration.")
    
    # Load environment variables
    if os.path.exists('.env'):
        from dotenv import load_dotenv
        load_dotenv('.env')
        logger.info("✓ Loaded environment configuration from .env")


def initialize_models():
    """Initialize ML models"""
    try:
        from app import ml_engine
        logger.info("✓ ML engine initialized successfully")
        return True
    except Exception as e:
        logger.error(f"✗ Error initializing ML engine: {e}")
        return False


def initialize_database():
    """Initialize database"""
    try:
        from app import app, init_db
        init_db()
        logger.info("✓ Database initialized successfully")
        return True
    except Exception as e:
        logger.error(f"✗ Error initializing database: {e}")
        return False


def run_server():
    """Run the Flask development server"""
    try:
        from app import app
        
        port = int(os.getenv('PORT', 5000))
        debug = os.getenv('FLASK_ENV', 'development') == 'development'
        
        logger.info("=" * 60)
        logger.info("🎨 Bangla Interior AI Backend Started")
        logger.info("=" * 60)
        logger.info(f"Environment: {os.getenv('FLASK_ENV', 'development')}")
        logger.info(f"Debug Mode: {debug}")
        logger.info(f"Server running on: http://0.0.0.0:{port}")
        logger.info(f"API Health: http://localhost:{port}/api/health")
        logger.info("=" * 60)
        
        app.run(
            host='0.0.0.0',
            port=port,
            debug=debug,
            use_reloader=debug
        )
    except Exception as e:
        logger.error(f"✗ Error running server: {e}")
        return False
    
    return True


def main():
    """Main startup function"""
    logger.info("=" * 60)
    logger.info("Initializing Bangla Interior AI Backend...")
    logger.info("=" * 60)
    
    # 1. Create directories
    logger.info("\n[1/5] Creating directories...")
    create_directories()
    
    # 2. Setup environment
    logger.info("\n[2/5] Setting up environment...")
    setup_environment()
    
    # 3. Check dependencies
    logger.info("\n[3/5] Checking dependencies...")
    if not check_dependencies():
        sys.exit(1)
    
    # 4. Initialize database
    logger.info("\n[4/5] Initializing database...")
    if not initialize_database():
        logger.warning("! Database initialization failed, but continuing...")
    
    # 5. Initialize models
    logger.info("\n[5/5] Initializing ML models...")
    if not initialize_models():
        logger.warning("! ML model initialization failed, but continuing...")
    
    logger.info("\n✓ All initialization steps completed!")
    
    # Run server
    run_server()


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        logger.info("\n\nShutting down...")
        sys.exit(0)
    except Exception as e:
        logger.error(f"\n\n✗ Unexpected error: {e}")
        sys.exit(1)
