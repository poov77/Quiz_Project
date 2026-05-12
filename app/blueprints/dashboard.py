"""
Dashboard blueprint - Admin dashboard with statistics
"""

from flask import Blueprint, render_template
from app.utils.auth import login_required, get_admin_id
from app.models import db, Quiz, StudentAttempt, QuestionBank

dashboard_bp = Blueprint('dashboard', __name__)

@dashboard_bp.route('/dashboard', methods=['GET'])
@login_required
def admin_dashboard():
    """Admin dashboard with statistics"""
    admin_id = get_admin_id()
    
    # Get statistics
    total_quizzes = Quiz.query.filter_by(admin_id=admin_id).count()
    active_quizzes = Quiz.query.filter_by(admin_id=admin_id, is_active=True).count()
    
    # Get attempts for this admin's quizzes
    admin_quiz_ids = db.session.query(Quiz.id).filter_by(admin_id=admin_id).all()
    admin_quiz_ids = [q[0] for q in admin_quiz_ids]
    
    total_attempts = StudentAttempt.query.filter(StudentAttempt.quiz_id.in_(admin_quiz_ids)).count()
    total_attempts_completed = StudentAttempt.query.filter(
        StudentAttempt.quiz_id.in_(admin_quiz_ids),
        StudentAttempt.status == 'SUBMITTED'
    ).count()
    
    # Count unique students
    total_students = db.session.query(StudentAttempt.register_number).filter(
        StudentAttempt.quiz_id.in_(admin_quiz_ids)
    ).distinct().count()
    
    # Get recent quizzes
    recent_quizzes = Quiz.query.filter_by(admin_id=admin_id).order_by(Quiz.created_at.desc()).limit(5).all()
    
    stats = {
        'total_quizzes': total_quizzes,
        'active_quizzes': active_quizzes,
        'total_attempts': total_attempts,
        'total_attempts_completed': total_attempts_completed,
        'total_students': total_students
    }
    
    return render_template('admin/dashboard.html', stats=stats, recent_quizzes=recent_quizzes)
