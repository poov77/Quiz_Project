"""
Seed database with initial data
Run this after init_db.py
"""

import sys
import os
from pathlib import Path
import json
from datetime import datetime, timedelta
import secrets
import string

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app import create_app
from app.models import db, Admin, QuestionBank, Quiz, QuizQuestion, QuizAccess
from app.utils.auth import hash_password, generate_random_string

def seed_admin():
    """Create default admin user"""
    try:
        # Check if admin already exists
        existing_admin = Admin.query.filter_by(username='admin').first()
        if existing_admin:
            print("✓ Admin user already exists")
            return existing_admin
        
        admin = Admin(
            username='admin',
            password_hash=hash_password('admin123'),
            email='admin@college.edu'
        )
        db.session.add(admin)
        db.session.commit()
        print("✓ Admin user created: username=admin, password=admin123")
        return admin
    except Exception as e:
        print(f"✗ Error creating admin: {e}")
        return None

def seed_question_bank():
    """Create sample questions"""
    try:
        # Check if questions already exist
        count = QuestionBank.query.count()
        if count > 0:
            print(f"✓ Question bank already has {count} questions")
            return
        
        questions = [
            {
                'subject': 'Mathematics',
                'question_text': 'What is 2 + 2?',
                'question_type': 'MCQ',
                'options_json': {'A': '3', 'B': '4', 'C': '5', 'D': '6'},
                'correct_answer': 'B',
                'marks': 1,
                'negative_marks': 0,
                'explanation': 'The sum of 2 and 2 is 4.'
            },
            {
                'subject': 'Mathematics',
                'question_text': 'What is the square root of 16?',
                'question_type': 'MCQ',
                'options_json': {'A': '2', 'B': '3', 'C': '4', 'D': '5'},
                'correct_answer': 'C',
                'marks': 1,
                'negative_marks': 0,
                'explanation': 'The square root of 16 is 4.'
            },
            {
                'subject': 'Science',
                'question_text': 'Is the Earth flat?',
                'question_type': 'TRUE_FALSE',
                'options_json': {'TRUE': 'True', 'FALSE': 'False'},
                'correct_answer': 'FALSE',
                'marks': 1,
                'negative_marks': 0.25,
                'explanation': 'The Earth is an oblate spheroid, not flat.'
            },
            {
                'subject': 'Science',
                'question_text': 'What is the chemical formula for water?',
                'question_type': 'MCQ',
                'options_json': {'A': 'H2O', 'B': 'CO2', 'C': 'O2', 'D': 'H2O2'},
                'correct_answer': 'A',
                'marks': 1,
                'negative_marks': 0,
                'explanation': 'Water is composed of 2 hydrogen atoms and 1 oxygen atom (H2O).'
            },
            {
                'subject': 'English',
                'question_text': 'Who wrote "Romeo and Juliet"?',
                'question_type': 'MCQ',
                'options_json': {'A': 'Jane Austen', 'B': 'William Shakespeare', 'C': 'Mark Twain', 'D': 'Charles Dickens'},
                'correct_answer': 'B',
                'marks': 1,
                'negative_marks': 0,
                'explanation': 'William Shakespeare wrote "Romeo and Juliet".'
            },
            {
                'subject': 'History',
                'question_text': 'In which year did World War II end?',
                'question_type': 'MCQ',
                'options_json': {'A': '1943', 'B': '1944', 'C': '1945', 'D': '1946'},
                'correct_answer': 'C',
                'marks': 1,
                'negative_marks': 0,
                'explanation': 'World War II ended in 1945.'
            },
            {
                'subject': 'Mathematics',
                'question_text': 'What is 15% of 200?',
                'question_type': 'MCQ',
                'options_json': {'A': '20', 'B': '25', 'C': '30', 'D': '35'},
                'correct_answer': 'C',
                'marks': 2,
                'negative_marks': 0.5,
                'explanation': '15% of 200 = 0.15 × 200 = 30.'
            },
            {
                'subject': 'Science',
                'question_text': 'What is the speed of light?',
                'question_type': 'MCQ',
                'options_json': {'A': '300,000 km/s', 'B': '3,000 km/s', 'C': '30,000 km/s', 'D': '3,00,000 km/s'},
                'correct_answer': 'A',
                'marks': 1,
                'negative_marks': 0,
                'explanation': 'The speed of light is approximately 300,000 kilometers per second.'
            },
            {
                'subject': 'English',
                'question_text': 'What is a noun?',
                'question_type': 'MCQ',
                'options_json': {'A': 'A word that describes action', 'B': 'A word that names a person, place, or thing', 'C': 'A word that modifies a noun', 'D': 'A word that connects ideas'},
                'correct_answer': 'B',
                'marks': 1,
                'negative_marks': 0,
                'explanation': 'A noun is a word that names a person, place, or thing.'
            },
            {
                'subject': 'History',
                'question_text': 'Who was the first President of India?',
                'question_type': 'MCQ',
                'options_json': {'A': 'Dr. Rajendra Prasad', 'B': 'Dr. Sarvepalli Radhakrishnan', 'C': 'Lal Bahadur Shastri', 'D': 'Jawaharlal Nehru'},
                'correct_answer': 'A',
                'marks': 1,
                'negative_marks': 0,
                'explanation': 'Dr. Rajendra Prasad was the first President of India.'
            }
        ]
        
        for q in questions:
            question = QuestionBank(**q)
            db.session.add(question)
        
        db.session.commit()
        print(f"✓ Question bank seeded with {len(questions)} questions")
        
    except Exception as e:
        print(f"✗ Error seeding questions: {e}")

def seed_sample_quiz(admin_id):
    """Create a sample quiz"""
    try:
        # Check if sample quiz already exists
        existing_quiz = Quiz.query.filter_by(title='Sample Mathematics Quiz').first()
        if existing_quiz:
            print("✓ Sample quiz already exists")
            return existing_quiz
        
        now = datetime.utcnow()
        start_time = now + timedelta(hours=1)
        end_time = start_time + timedelta(hours=1)
        
        quiz = Quiz(
            admin_id=admin_id,
            title='Sample Mathematics Quiz',
            subject='Mathematics',
            description='A sample quiz to test the system',
            instructions='Answer all questions. MCQ questions have 4 options. Select the correct answer.',
            batch_name='CSE-A',
            department='Computer Science',
            semester='3rd',
            expected_students=5,
            start_datetime=start_time,
            end_datetime=end_time,
            duration_minutes=30,
            total_marks=5,
            pass_marks=3,
            is_active=True,
            is_scheduled=False,
            allow_one_attempt=True,
            shuffle_questions=False,
            shuffle_options=False
        )
        db.session.add(quiz)
        db.session.flush()  # Get the quiz ID
        
        # Add math questions to quiz (IDs 1, 2, 7)
        math_questions = QuestionBank.query.filter_by(subject='Mathematics').all()
        for idx, question in enumerate(math_questions[:3], 1):
            qq = QuizQuestion(
                quiz_id=quiz.id,
                question_bank_id=question.id,
                order_index=idx
            )
            db.session.add(qq)
        
        # Create shared access credentials
        login_id = generate_random_string(8)
        password = generate_random_string(6)
        
        quiz_access = QuizAccess(
            quiz_id=quiz.id,
            login_id=login_id,
            password_hash=hash_password(password)
        )
        db.session.add(quiz_access)
        
        db.session.commit()
        print(f"✓ Sample quiz created: '{quiz.title}'")
        print(f"  Login ID: {login_id}")
        print(f"  Password: {password}")
        return quiz
        
    except Exception as e:
        print(f"✗ Error creating sample quiz: {e}")
        return None

if __name__ == '__main__':
    print("Seeding database...")
    print()
    
    app = create_app()
    
    with app.app_context():
        # Seed admin
        admin = seed_admin()
        if not admin:
            sys.exit(1)
        
        # Seed questions
        seed_question_bank()
        
        # Seed sample quiz
        seed_sample_quiz(admin.id)
    
    print("\n✓ Database seeding complete!")
    print("You can now run: python run.py")
