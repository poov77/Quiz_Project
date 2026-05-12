from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import json

db = SQLAlchemy()

class Admin(db.Model):
    """Admin user account"""
    __tablename__ = 'admins'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    quizzes = db.relationship('Quiz', backref='admin', lazy=True, cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<Admin {self.username}>'

class QuestionBank(db.Model):
    """Question bank - master list of questions"""
    __tablename__ = 'question_bank'
    
    id = db.Column(db.Integer, primary_key=True)
    subject = db.Column(db.String(100), nullable=False, index=True)
    question_text = db.Column(db.Text, nullable=False)
    question_type = db.Column(db.String(50), nullable=False)  # MCQ, TRUE_FALSE, SHORT_ANSWER
    options_json = db.Column(db.JSON)  # For MCQ: {A: "option a", B: "option b", ...}
    correct_answer = db.Column(db.String(500))  # Store answer
    marks = db.Column(db.Float, default=1.0)
    negative_marks = db.Column(db.Float, default=0.0)
    explanation = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    
    # Relationships
    quiz_questions = db.relationship('QuizQuestion', backref='question', lazy=True, cascade='all, delete-orphan')
    student_answers = db.relationship('StudentAnswer', backref='question', lazy=True, cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<Question {self.id}: {self.question_text[:50]}...>'

class Quiz(db.Model):
    """Quiz/Assessment"""
    __tablename__ = 'quizzes'
    
    id = db.Column(db.Integer, primary_key=True)
    admin_id = db.Column(db.Integer, db.ForeignKey('admins.id'), nullable=False, index=True)
    title = db.Column(db.String(200), nullable=False)
    subject = db.Column(db.String(100), nullable=False, index=True)
    description = db.Column(db.Text)
    instructions = db.Column(db.Text)
    batch_name = db.Column(db.String(100), nullable=False)
    department = db.Column(db.String(100))
    semester = db.Column(db.String(50))
    expected_students = db.Column(db.Integer, default=0)
    start_datetime = db.Column(db.DateTime, nullable=False)
    end_datetime = db.Column(db.DateTime, nullable=False)
    duration_minutes = db.Column(db.Integer, nullable=False)  # Quiz duration in minutes
    total_marks = db.Column(db.Float, nullable=False)
    pass_marks = db.Column(db.Float, nullable=False)
    is_active = db.Column(db.Boolean, default=False, index=True)
    is_scheduled = db.Column(db.Boolean, default=True)
    allow_one_attempt = db.Column(db.Boolean, default=True)
    shuffle_questions = db.Column(db.Boolean, default=False)
    shuffle_options = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    
    # Relationships
    quiz_questions = db.relationship('QuizQuestion', backref='quiz', lazy=True, cascade='all, delete-orphan')
    quiz_access = db.relationship('QuizAccess', backref='quiz', lazy=True, cascade='all, delete-orphan')
    student_attempts = db.relationship('StudentAttempt', backref='quiz', lazy=True, cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<Quiz {self.id}: {self.title}>'

class QuizQuestion(db.Model):
    """Junction table: Quiz questions"""
    __tablename__ = 'quiz_questions'
    
    id = db.Column(db.Integer, primary_key=True)
    quiz_id = db.Column(db.Integer, db.ForeignKey('quizzes.id'), nullable=False, index=True)
    question_bank_id = db.Column(db.Integer, db.ForeignKey('question_bank.id'), nullable=False, index=True)
    order_index = db.Column(db.Integer, nullable=False)
    
    db.UniqueConstraint('quiz_id', 'question_bank_id', name='uq_quiz_question')
    
    def __repr__(self):
        return f'<QuizQuestion Quiz:{self.quiz_id} Q:{self.question_bank_id}>'

class QuizAccess(db.Model):
    """Shared login credentials for students to access quiz"""
    __tablename__ = 'quiz_access'
    
    id = db.Column(db.Integer, primary_key=True)
    quiz_id = db.Column(db.Integer, db.ForeignKey('quizzes.id'), nullable=False, index=True)
    login_id = db.Column(db.String(50), unique=True, nullable=False, index=True)  # Shared login ID
    password_hash = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<QuizAccess {self.login_id}>'

class StudentAttempt(db.Model):
    """Student attempt at a quiz"""
    __tablename__ = 'student_attempts'
    
    id = db.Column(db.Integer, primary_key=True)
    quiz_id = db.Column(db.Integer, db.ForeignKey('quizzes.id'), nullable=False, index=True)
    student_name = db.Column(db.String(100), nullable=False)
    register_number = db.Column(db.String(50), nullable=False, index=True)
    email = db.Column(db.String(120))
    phone = db.Column(db.String(20))
    start_time = db.Column(db.DateTime, nullable=False)
    end_time = db.Column(db.DateTime)
    time_taken_seconds = db.Column(db.Integer)
    score = db.Column(db.Float)
    percentage = db.Column(db.Float)
    pass_fail = db.Column(db.String(20))  # PASS, FAIL, PENDING
    status = db.Column(db.String(50), default='IN_PROGRESS')  # IN_PROGRESS, SUBMITTED, AUTO_SUBMITTED
    
    # Relationships
    student_answers = db.relationship('StudentAnswer', backref='attempt', lazy=True, cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<StudentAttempt {self.register_number} on Quiz {self.quiz_id}>'

class StudentAnswer(db.Model):
    """Individual answer from student"""
    __tablename__ = 'student_answers'
    
    id = db.Column(db.Integer, primary_key=True)
    attempt_id = db.Column(db.Integer, db.ForeignKey('student_attempts.id'), nullable=False, index=True)
    question_bank_id = db.Column(db.Integer, db.ForeignKey('question_bank.id'), nullable=False, index=True)
    selected_answer = db.Column(db.Text)  # The answer chosen/typed by student
    is_correct = db.Column(db.Boolean)
    marks_awarded = db.Column(db.Float)
    
    def __repr__(self):
        return f'<StudentAnswer Attempt:{self.attempt_id} Q:{self.question_bank_id}>'
