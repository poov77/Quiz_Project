"""
Database initialization script
Run this after setting up the venv to create the MySQL database and tables
"""

import sys
import os
import pymysql
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from config import Config
from app.models import db, Admin, QuestionBank, Quiz, QuizQuestion, QuizAccess, StudentAttempt, StudentAnswer

def create_database():
    """Create the MySQL database if it doesn't exist"""
    try:
        # Connect to MySQL server without database
        connection = pymysql.connect(
            host=Config.DB_HOST,
            user=Config.DB_USER,
            password=Config.DB_PASSWORD,
            port=int(Config.DB_PORT)
        )
        
        cursor = connection.cursor()
        
        # Create database
        database_name = Config.DB_NAME
        cursor.execute(f"DROP DATABASE IF EXISTS {database_name}")
        cursor.execute(f"CREATE DATABASE {database_name} CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
        
        cursor.close()
        connection.close()
        
        print(f"✓ Database '{database_name}' created successfully")
        
    except Exception as e:
        print(f"✗ Error creating database: {e}")
        return False
    
    return True

def create_tables(app):
    """Create all tables using SQLAlchemy"""
    try:
        with app.app_context():
            db.create_all()
            print("✓ All tables created successfully")
            return True
    except Exception as e:
        print(f"✗ Error creating tables: {e}")
        return False

if __name__ == '__main__':
    print("Initializing database...")
    print(f"Database: {Config.DB_NAME}")
    print(f"Host: {Config.DB_HOST}:{Config.DB_PORT}")
    print()
    
    # Step 1: Create database
    if not create_database():
        sys.exit(1)
    
    # Step 2: Create Flask app and tables
    from app import create_app
    app = create_app()
    
    if not create_tables(app):
        sys.exit(1)
    
    print("\n✓ Database initialization complete!")
    print("Next, run: python seeds/seed_data.py")
