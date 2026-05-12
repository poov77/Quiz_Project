"""
Results and analytics blueprint
"""

from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify, make_response
from datetime import datetime
from app.utils.auth import login_required, get_admin_id
from app.models import db, Quiz, StudentAttempt, StudentAnswer, QuestionBank
from app.utils.quiz_logic import get_quiz_statistics
from app.utils.csv_handler import export_quiz_results_csv

results_bp = Blueprint('results', __name__)

@results_bp.route('/results', methods=['GET'])
@login_required
def results_index():
    """Results dashboard with filters"""
    admin_id = get_admin_id()
    
    # Get filter parameters
    batch_filter = request.args.get('batch', '')
    subject_filter = request.args.get('subject', '')
    date_filter = request.args.get('date', '')
    register_filter = request.args.get('register', '')
    
    # Get admin's quizzes
    admin_quizzes = Quiz.query.filter_by(admin_id=admin_id).all()
    admin_quiz_ids = [q.id for q in admin_quizzes]
    
    # Build query
    query = StudentAttempt.query.filter(StudentAttempt.quiz_id.in_(admin_quiz_ids))
    
    # Apply filters
    if batch_filter:
        quizzes_with_batch = [q.id for q in admin_quizzes if q.batch_name == batch_filter]
        query = query.filter(StudentAttempt.quiz_id.in_(quizzes_with_batch))
    
    if subject_filter:
        quizzes_with_subject = [q.id for q in admin_quizzes if q.subject == subject_filter]
        query = query.filter(StudentAttempt.quiz_id.in_(quizzes_with_subject))
    
    if register_filter:
        query = query.filter(StudentAttempt.register_number.like(f'%{register_filter}%'))
    
    if date_filter:
        try:
            filter_date = datetime.strptime(date_filter, '%Y-%m-%d')
            query = query.filter(
                db.func.date(StudentAttempt.start_time) == filter_date.date()
            )
        except ValueError:
            pass
    
    attempts = query.order_by(StudentAttempt.start_time.desc()).all()
    
    # Get unique batches and subjects for filter dropdowns
    batches = set([q.batch_name for q in admin_quizzes])
    subjects = set([q.subject for q in admin_quizzes])
    
    return render_template('admin/results/index.html',
                          attempts=attempts,
                          batches=sorted(batches),
                          subjects=sorted(subjects),
                          filters={
                              'batch': batch_filter,
                              'subject': subject_filter,
                              'date': date_filter,
                              'register': register_filter
                          })

@results_bp.route('/results/<int:quiz_id>', methods=['GET'])
@login_required
def results_quiz(quiz_id):
    """Quiz-wise results with analytics"""
    admin_id = get_admin_id()
    quiz = Quiz.query.get_or_404(quiz_id)
    
    # Verify ownership
    if quiz.admin_id != admin_id:
        flash('Unauthorized access.', 'error')
        return redirect(url_for('results.results_index'))
    
    # Get attempts
    attempts = StudentAttempt.query.filter_by(quiz_id=quiz_id, status='SUBMITTED').order_by(
        StudentAttempt.score.desc()
    ).all()
    
    # Get statistics
    stats = get_quiz_statistics(quiz_id)
    
    return render_template('admin/results/quiz.html', quiz=quiz, attempts=attempts, stats=stats)

@results_bp.route('/results/attempt/<int:attempt_id>', methods=['GET'])
@login_required
def results_detail(attempt_id):
    """Individual student attempt detail"""
    admin_id = get_admin_id()
    attempt = StudentAttempt.query.get_or_404(attempt_id)
    quiz = Quiz.query.get_or_404(attempt.quiz_id)
    
    # Verify ownership
    if quiz.admin_id != admin_id:
        flash('Unauthorized access.', 'error')
        return redirect(url_for('results.results_index'))
    
    # Get questions and answers
    from app.models import QuizQuestion
    questions = []
    for qq in QuizQuestion.query.filter_by(quiz_id=quiz.id).order_by(QuizQuestion.order_index).all():
        question = QuestionBank.query.get(qq.question_bank_id)
        student_answer = StudentAnswer.query.filter_by(
            attempt_id=attempt_id,
            question_bank_id=question.id
        ).first()
        questions.append({
            'question': question,
            'student_answer': student_answer
        })
    
    return render_template('admin/results/detail.html', attempt=attempt, quiz=quiz, questions=questions)

@results_bp.route('/results/<int:quiz_id>/export-csv', methods=['GET'])
@login_required
def export_csv(quiz_id):
    """Export quiz results to CSV"""
    admin_id = get_admin_id()
    quiz = Quiz.query.get_or_404(quiz_id)
    
    # Verify ownership
    if quiz.admin_id != admin_id:
        return "Unauthorized", 403
    
    attempts = StudentAttempt.query.filter_by(quiz_id=quiz_id, status='SUBMITTED').all()
    csv_content = export_quiz_results_csv(attempts)
    
    response = make_response(csv_content)
    response.headers['Content-Disposition'] = f'attachment; filename={quiz.title}_results.csv'
    response.headers['Content-Type'] = 'text/csv'
    
    return response

@results_bp.route('/results/<int:quiz_id>/print', methods=['GET'])
@login_required
def print_results(quiz_id):
    """Print quiz results"""
    admin_id = get_admin_id()
    quiz = Quiz.query.get_or_404(quiz_id)
    
    # Verify ownership
    if quiz.admin_id != admin_id:
        flash('Unauthorized access.', 'error')
        return redirect(url_for('results.results_index'))
    
    attempts = StudentAttempt.query.filter_by(quiz_id=quiz_id, status='SUBMITTED').order_by(
        StudentAttempt.score.desc()
    ).all()
    
    stats = get_quiz_statistics(quiz_id)
    
    return render_template(
        'admin/results/print.html',
        quiz=quiz,
        attempts=attempts,
        stats=stats,
        now=datetime.utcnow()
    )

@results_bp.route('/results/attempt/<int:attempt_id>/reset', methods=['POST'])
@login_required
def reset_attempt(attempt_id):
    """Reset a student's attempt"""
    admin_id = get_admin_id()
    attempt = StudentAttempt.query.get_or_404(attempt_id)
    quiz = Quiz.query.get_or_404(attempt.quiz_id)
    
    # Verify ownership
    if quiz.admin_id != admin_id:
        return jsonify({'error': 'Unauthorized'}), 403
    
    try:
        # Delete all student answers for this attempt
        StudentAnswer.query.filter_by(attempt_id=attempt_id).delete()
        
        # Reset attempt
        attempt.end_time = None
        attempt.time_taken_seconds = None
        attempt.score = None
        attempt.percentage = None
        attempt.pass_fail = 'PENDING'
        attempt.status = 'IN_PROGRESS'
        
        db.session.commit()
        
        return jsonify({'success': True, 'message': 'Attempt reset successfully'})
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500
