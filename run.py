"""
Main entry point for the Flask application
Run with: python run.py
"""

import os
from app import create_app
from config import DevelopmentConfig

if __name__ == '__main__':
    app = create_app('development')
    
    # Run the development server
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=DevelopmentConfig.DEBUG,
        use_reloader=True
    )
