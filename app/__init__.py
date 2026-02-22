"""
Flask application factory.
"""
from flask import Flask
from app.config import Config
from app.utils.logger import setup_logger

logger = setup_logger(__name__)


def create_app():
    """Create and configure the Flask application."""
    app = Flask(__name__)
    
    # Load configuration
    app.config.from_object(Config)
    
    logger.info("Flask application created")
    logger.info(f"Environment: {Config.FLASK_ENV}")
    logger.info(f"Max content length: {Config.MAX_CONTENT_LENGTH} bytes")
    
    # Register routes
    from app.routes import register_routes
    register_routes(app)
    
    return app
