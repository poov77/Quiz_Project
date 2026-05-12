"""
Authentication utilities
"""

import hashlib
import secrets
import string
from functools import wraps
from flask import session, redirect, url_for, flash

def hash_password(password):
    """Hash a password using SHA-256"""
    return hashlib.sha256(password.encode()).hexdigest()

def verify_password(password, password_hash):
    """Verify a password against its hash"""
    return hash_password(password) == password_hash

def generate_random_string(length=8):
    """Generate a random string of letters and digits"""
    characters = string.ascii_letters + string.digits
    return ''.join(secrets.choice(characters) for _ in range(length))

def login_required(f):
    """Decorator to require admin login"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'admin_id' not in session:
            flash('Please log in first.', 'error')
            return redirect(url_for('auth.admin_login'))
        return f(*args, **kwargs)
    return decorated_function

def studio_login_required(f):
    """Decorator to require student quiz access login"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'student_quiz_session' not in session:
            flash('Please log in to the quiz.', 'error')
            return redirect(url_for('student.quiz_login', login_id=kwargs.get('login_id')))
        return f(*args, **kwargs)
    return decorated_function

def get_admin_id():
    """Get the logged-in admin ID from session"""
    return session.get('admin_id')

def set_admin_session(admin_id, admin_username):
    """Set admin session"""
    session['admin_id'] = admin_id
    session['admin_username'] = admin_username
    session.permanent = True

def clear_admin_session():
    """Clear admin session"""
    session.pop('admin_id', None)
    session.pop('admin_username', None)

def set_student_session(quiz_id, login_id):
    """Set student quiz session"""
    session['student_quiz_session'] = {
        'quiz_id': quiz_id,
        'login_id': login_id
    }
    session.permanent = True

def clear_student_session():
    """Clear student session"""
    session.pop('student_quiz_session', None)

def get_student_quiz_session():
    """Get student quiz session"""
    return session.get('student_quiz_session')
