"""
Quiz management blueprint
"""

from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from datetime import datetime
from app.utils.auth import login_required, get_admin_id
from app.models import db, Quiz, QuizQuestion, QuestionBank, StudentAttempt, QuizAccess, StudentAnswer
from app.utils.auth import hash_password, generate_random_string

quiz_bp = Blueprint('quiz', __name__)

@quiz_bp.route('/quiz/create', methods=['GET', 'POST'])
@login_required
def create_quiz():
    """Create a new quiz"""
    admin_id = get_admin_id()
    
    if request.method == 'POST':
        try:
            title = request.form.get('title', '').strip()
            subject = request.form.get('subject', '').strip()
            description = request.form.get('description', '').strip()
            instructions = request.form.get('instructions', '').strip()
            batch_name = request.form.get('batch_name', '').strip()
            department = request.form.get('department', '').strip()
            semester = request.form.get('semester', '').strip()
            expected_students = int(request.form.get('expected_students', 0))
            
            start_datetime_str = request.form.get('start_datetime', '')
            end_datetime_str = request.form.get('end_datetime', '')
            duration_minutes = int(request.form.get('duration_minutes', 30))
            total_marks = float(request.form.get('total_marks', 100))
            pass_marks = float(request.form.get('pass_marks', 50))
            
            is_scheduled = request.form.get('is_scheduled') == 'on'
            allow_one_attempt = request.form.get('allow_one_attempt') == 'on'
            shuffle_questions = request.form.get('shuffle_questions') == 'on'
            shuffle_options = request.form.get('shuffle_options') == 'on'
            
            # Validate required fields
            if not all([title, subject, batch_name, start_datetime_str, end_datetime_str]):
                flash('Please fill in all required fields.', 'error')
                return redirect(url_for('quiz.create_quiz'))
            
            # Parse datetime
            try:
                start_datetime = datetime.strptime(start_datetime_str, '%Y-%m-%dT%H:%M')
                end_datetime = datetime.strptime(end_datetime_str, '%Y-%m-%dT%H:%M')
            except ValueError:
                flash('Invalid date/time format.', 'error')
                return redirect(url_for('quiz.create_quiz'))
            
            if end_datetime <= start_datetime:
                flash('End time must be after start time.', 'error')
                return redirect(url_for('quiz.create_quiz'))
            
            # Create quiz
            quiz = Quiz(
                admin_id=admin_id,
                title=title,
                subject=subject,
                description=description,
                instructions=instructions,
                batch_name=batch_name,
                department=department,
                semester=semester,
                expected_students=expected_students,
                start_datetime=start_datetime,
                end_datetime=end_datetime,
                duration_minutes=duration_minutes,
                total_marks=total_marks,
                pass_marks=pass_marks,
                is_scheduled=is_scheduled,
                allow_one_attempt=allow_one_attempt,
                shuffle_questions=shuffle_questions,
                shuffle_options=shuffle_options
            )
            
            db.session.add(quiz)
            db.session.commit()
            
            flash(f'Quiz "{title}" created successfully!', 'success')
            return redirect(url_for('quiz.quiz_list'))
        
        except Exception as e:
            flash(f'Error creating quiz: {str(e)}', 'error')
            return redirect(url_for('quiz.create_quiz'))
    
    return render_template('admin/quiz/create.html')

@quiz_bp.route('/quiz/list', methods=['GET'])
@login_required
def quiz_list():
    """List all quizzes"""
    admin_id = get_admin_id()
    quizzes = Quiz.query.filter_by(admin_id=admin_id).order_by(Quiz.created_at.desc()).all()
    return render_template('admin/quiz/list.html', quizzes=quizzes)

@quiz_bp.route('/quiz/<int:quiz_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_quiz(quiz_id):
    """Edit a quiz"""
    admin_id = get_admin_id()
    quiz = Quiz.query.get_or_404(quiz_id)
    
    # Verify ownership
    if quiz.admin_id != admin_id:
        flash('Unauthorized access.', 'error')
        return redirect(url_for('quiz.quiz_list'))
    
    if request.method == 'POST':
        try:
            quiz.title = request.form.get('title', '').strip()
            quiz.subject = request.form.get('subject', '').strip()
            quiz.description = request.form.get('description', '').strip()
            quiz.instructions = request.form.get('instructions', '').strip()
            quiz.batch_name = request.form.get('batch_name', '').strip()
            quiz.department = request.form.get('department', '').strip()
            quiz.semester = request.form.get('semester', '').strip()
            quiz.expected_students = int(request.form.get('expected_students', 0))
            
            start_datetime_str = request.form.get('start_datetime', '')
            end_datetime_str = request.form.get('end_datetime', '')
            
            if start_datetime_str:
                quiz.start_datetime = datetime.strptime(start_datetime_str, '%Y-%m-%dT%H:%M')
            if end_datetime_str:
                quiz.end_datetime = datetime.strptime(end_datetime_str, '%Y-%m-%dT%H:%M')
            
            quiz.duration_minutes = int(request.form.get('duration_minutes', 30))
            quiz.total_marks = float(request.form.get('total_marks', 100))
            quiz.pass_marks = float(request.form.get('pass_marks', 50))
            quiz.allow_one_attempt = request.form.get('allow_one_attempt') == 'on'
            quiz.shuffle_questions = request.form.get('shuffle_questions') == 'on'
            quiz.shuffle_options = request.form.get('shuffle_options') == 'on'
            
            db.session.commit()
            flash('Quiz updated successfully!', 'success')
            return redirect(url_for('quiz.quiz_list'))
        
        except Exception as e:
            flash(f'Error updating quiz: {str(e)}', 'error')
    
    return render_template('admin/quiz/edit.html', quiz=quiz)

@quiz_bp.route('/quiz/<int:quiz_id>/duplicate', methods=['POST'])
@login_required
def duplicate_quiz(quiz_id):
    """Duplicate a quiz"""
    admin_id = get_admin_id()
    quiz = Quiz.query.get_or_404(quiz_id)
    
    if quiz.admin_id != admin_id:
        flash('Unauthorized access.', 'error')
        return redirect(url_for('quiz.quiz_list'))
    
    try:
        # Create new quiz
        new_quiz = Quiz(
            admin_id=admin_id,
            title=f"{quiz.title} (Copy)",
            subject=quiz.subject,
            description=quiz.description,
            instructions=quiz.instructions,
            batch_name=quiz.batch_name,
            department=quiz.department,
            semester=quiz.semester,
            expected_students=quiz.expected_students,
            start_datetime=quiz.start_datetime,
            end_datetime=quiz.end_datetime,
            duration_minutes=quiz.duration_minutes,
            total_marks=quiz.total_marks,
            pass_marks=quiz.pass_marks,
            is_scheduled=quiz.is_scheduled,
            allow_one_attempt=quiz.allow_one_attempt,
            shuffle_questions=quiz.shuffle_questions,
            shuffle_options=quiz.shuffle_options
        )
        db.session.add(new_quiz)
        db.session.flush()
        
        # Copy questions
        for qq in quiz.quiz_questions:
            new_qq = QuizQuestion(
                quiz_id=new_quiz.id,
                question_bank_id=qq.question_bank_id,
                order_index=qq.order_index
            )
            db.session.add(new_qq)
        
        db.session.commit()
        flash(f'Quiz duplicated successfully!', 'success')
        return redirect(url_for('quiz.quiz_list'))
    
    except Exception as e:
        flash(f'Error duplicating quiz: {str(e)}', 'error')
        return redirect(url_for('quiz.quiz_list'))

@quiz_bp.route('/quiz/<int:quiz_id>/toggle-active', methods=['POST'])
@login_required
def toggle_active_quiz(quiz_id):
    """Toggle quiz active status"""
    admin_id = get_admin_id()
    quiz = Quiz.query.get_or_404(quiz_id)
    
    if quiz.admin_id != admin_id:
        return jsonify({'error': 'Unauthorized'}), 403
    
    try:
        quiz.is_active = not quiz.is_active
        db.session.commit()
        return jsonify({'success': True, 'is_active': quiz.is_active})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@quiz_bp.route('/quiz/<int:quiz_id>/preview', methods=['GET'])
@login_required
def preview_quiz(quiz_id):
    """Preview quiz as student would see it"""
    admin_id = get_admin_id()
    quiz = Quiz.query.get_or_404(quiz_id)
    
    if quiz.admin_id != admin_id:
        flash('Unauthorized access.', 'error')
        return redirect(url_for('quiz.quiz_list'))
    
    # Get questions
    quiz_questions = db.session.query(QuestionBank).join(
        QuizQuestion, QuestionBank.id == QuizQuestion.question_bank_id
    ).filter(QuizQuestion.quiz_id == quiz_id).order_by(QuizQuestion.order_index).all()
    
    return render_template('admin/quiz/preview.html', quiz=quiz, questions=quiz_questions)

@quiz_bp.route('/quiz/<int:quiz_id>/launch', methods=['GET'])
@login_required
def launch_quiz(quiz_id):
    """Launch quiz and generate shared credentials"""
    admin_id = get_admin_id()
    quiz = Quiz.query.get_or_404(quiz_id)
    
    if quiz.admin_id != admin_id:
        flash('Unauthorized access.', 'error')
        return redirect(url_for('quiz.quiz_list'))
    
    # Check if access credentials already exist
    existing_access = QuizAccess.query.filter_by(quiz_id=quiz_id).first()
    quiz_access = existing_access
    show_password = False
    generated_password = None
    
    if not existing_access:
        # Generate new credentials
        login_id = generate_random_string(8)
        generated_password = generate_random_string(6)
        
        quiz_access = QuizAccess(
            quiz_id=quiz_id,
            login_id=login_id,
            password_hash=hash_password(generated_password)
        )
        db.session.add(quiz_access)
        db.session.commit()
        show_password = True
    
    return render_template('admin/quiz/launch.html', quiz=quiz, login_id=quiz_access.login_id, 
                         password=generated_password, show_password=show_password)

@quiz_bp.route('/quiz/<int:quiz_id>/regenerate-credentials', methods=['GET', 'POST'])
@login_required
def regenerate_credentials(quiz_id):
    """Regenerate quiz access credentials"""
    admin_id = get_admin_id()
    quiz = Quiz.query.get_or_404(quiz_id)
    
    if quiz.admin_id != admin_id:
        flash('Unauthorized access.', 'error')
        return redirect(url_for('quiz.quiz_list'))

    if request.method == 'GET':
        flash('Use the button on the launch page to generate new credentials.', 'info')
        return redirect(url_for('quiz.launch_quiz', quiz_id=quiz_id))
    
    # Delete existing credentials
    QuizAccess.query.filter_by(quiz_id=quiz_id).delete()
    
    # Generate new credentials
    login_id = generate_random_string(8)
    generated_password = generate_random_string(6)
    
    quiz_access = QuizAccess(
        quiz_id=quiz_id,
        login_id=login_id,
        password_hash=hash_password(generated_password)
    )
    db.session.add(quiz_access)
    db.session.commit()
    
    flash('New credentials generated successfully!', 'success')
    return render_template('admin/quiz/launch.html', quiz=quiz, login_id=quiz_access.login_id, 
                         password=generated_password, show_password=True)

@quiz_bp.route('/quiz/<int:quiz_id>/live-status', methods=['GET'])
@login_required
def live_status(quiz_id):
    """Live status of quiz attempts"""
    admin_id = get_admin_id()
    quiz = Quiz.query.get_or_404(quiz_id)
    
    if quiz.admin_id != admin_id:
        flash('Unauthorized access.', 'error')
        return redirect(url_for('quiz.quiz_list'))
    
    # Get all attempts for this quiz
    attempts = StudentAttempt.query.filter_by(quiz_id=quiz_id).order_by(StudentAttempt.start_time.desc()).all()
    
    return render_template('admin/quiz/live-status.html', quiz=quiz, attempts=attempts)

@quiz_bp.route('/quiz/<int:quiz_id>/delete', methods=['POST'])
@login_required
def delete_quiz(quiz_id):
    """Delete a quiz and all associated data"""
    admin_id = get_admin_id()
    quiz = Quiz.query.get_or_404(quiz_id)
    
    # Verify ownership
    if quiz.admin_id != admin_id:
        flash('Unauthorized access.', 'error')
        return redirect(url_for('quiz.quiz_list'))
    
    try:
        quiz_title = quiz.title
        
        # Delete all related data (cascading handled by ORM)
        # Delete quiz access credentials
        QuizAccess.query.filter_by(quiz_id=quiz_id).delete()
        
        # Delete quiz questions
        QuizQuestion.query.filter_by(quiz_id=quiz_id).delete()
        
        # Delete student attempts and answers
        attempts = StudentAttempt.query.filter_by(quiz_id=quiz_id).all()
        for attempt in attempts:
            StudentAnswer.query.filter_by(attempt_id=attempt.id).delete()
            db.session.delete(attempt)
        
        # Delete the quiz
        db.session.delete(quiz)
        db.session.commit()
        
        flash(f'Quiz "{quiz_title}" deleted successfully!', 'success')
        return redirect(url_for('quiz.quiz_list'))
    
    except Exception as e:
        db.session.rollback()
        flash(f'Error deleting quiz: {str(e)}', 'error')
        return redirect(url_for('quiz.quiz_list'))
