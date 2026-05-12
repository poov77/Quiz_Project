"""
Flask app factory and initialization
"""

from flask import Flask
from app.models import db

def create_app(config_name='development'):
    """Create and configure the Flask application"""
    from config import Config, DevelopmentConfig, TestingConfig, ProductionConfig
    
    app = Flask(__name__)
    
    # Load configuration
    if config_name == 'testing':
        app.config.from_object(TestingConfig)
    elif config_name == 'production':
        app.config.from_object(ProductionConfig)
    else:
        app.config.from_object(DevelopmentConfig)
    
    # Initialize database
    db.init_app(app)
    
    # Register blueprints
    from app.blueprints.auth import auth_bp
    from app.blueprints.dashboard import dashboard_bp
    from app.blueprints.quiz import quiz_bp
    from app.blueprints.question import question_bp
    from app.blueprints.student import student_bp
    from app.blueprints.results import results_bp
    
    app.register_blueprint(auth_bp, url_prefix='/admin')
    app.register_blueprint(dashboard_bp, url_prefix='/admin')
    app.register_blueprint(quiz_bp, url_prefix='/admin')
    app.register_blueprint(question_bp, url_prefix='/admin')
    app.register_blueprint(student_bp, url_prefix='/quiz')
    app.register_blueprint(results_bp, url_prefix='/admin')
    
    # Create tables
    with app.app_context():
        db.create_all()
    
    return app
