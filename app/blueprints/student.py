"""
Student quiz attempt blueprint
"""

from flask import Blueprint, render_template, request, redirect, url_for, flash, session, jsonify
from datetime import datetime, timedelta
import json
from app.models import db, Quiz, QuizAccess, StudentAttempt, StudentAnswer, QuestionBank, QuizQuestion
from app.utils.auth import hash_password, verify_password, set_student_session, get_student_quiz_session
from app.utils.quiz_logic import calculate_score, mark_attempt_complete

student_bp = Blueprint('student', __name__)

@student_bp.route('/<login_id>', methods=['GET'])
def quiz_login_page(login_id):
    """Student quiz login page"""
    quiz_access = QuizAccess.query.filter_by(login_id=login_id).first_or_404()
    quiz = Quiz.query.get_or_404(quiz_access.quiz_id)
    
    # Check if quiz is active and within time window
    now = datetime.utcnow()
    if not quiz.is_active:
        flash('This quiz is not active.', 'error')
        return render_template('student/login.html', login_id=login_id, error='Quiz is not active')
    
    if now < quiz.start_datetime or now > quiz.end_datetime:
        flash('This quiz is not available at this time.', 'error')
        return render_template('student/login.html', login_id=login_id, error='Quiz is not available')
    
    return render_template('student/login.html', login_id=login_id, quiz=quiz)

@student_bp.route('/<login_id>/login', methods=['POST'])
def quiz_login(login_id):
    """Validate student quiz login"""
    quiz_access = QuizAccess.query.filter_by(login_id=login_id).first_or_404()
    quiz = Quiz.query.get_or_404(quiz_access.quiz_id)
    
    password = request.form.get('password', '')
    
    # Verify password
    if not verify_password(password, quiz_access.password_hash):
        flash('Invalid password.', 'error')
        return redirect(url_for('student.quiz_login_page', login_id=login_id))
    
    # Set student session
    set_student_session(quiz.id, login_id)
    
    return redirect(url_for('student.student_identify', login_id=login_id))

@student_bp.route('/<login_id>/identify', methods=['GET', 'POST'])
def student_identify(login_id):
    """Student identification - enter name and register number"""
    student_session = get_student_quiz_session()
    if not student_session or student_session['login_id'] != login_id:
        flash('Please log in to the quiz first.', 'error')
        return redirect(url_for('student.quiz_login_page', login_id=login_id))
    
    quiz_id = student_session['quiz_id']
    quiz = Quiz.query.get_or_404(quiz_id)
    
    if request.method == 'POST':
        student_name = request.form.get('student_name', '').strip()
        register_number = request.form.get('register_number', '').strip()
        email = request.form.get('email', '').strip()
        phone = request.form.get('phone', '').strip()
        
        if not all([student_name, register_number]):
            flash('Name and register number are required.', 'error')
            return redirect(url_for('student.student_identify', login_id=login_id))
        
        # Check if student can retake
        from app.utils.quiz_logic import can_student_retake_quiz
        if not can_student_retake_quiz(quiz, register_number):
            flash('You have already submitted this quiz and cannot retake it.', 'error')
            return redirect(url_for('student.quiz_login_page', login_id=login_id))
        
        # Create new attempt
        try:
            attempt = StudentAttempt(
                quiz_id=quiz_id,
                student_name=student_name,
                register_number=register_number,
                email=email,
                phone=phone,
                start_time=datetime.utcnow(),
                status='IN_PROGRESS'
            )
            db.session.add(attempt)
            db.session.commit()
            
            # Store attempt_id in session
            session['attempt_id'] = attempt.id
            
            return redirect(url_for('student.attempt_quiz', login_id=login_id, attempt_id=attempt.id))
        
        except Exception as e:
            flash(f'Error starting quiz: {str(e)}', 'error')
            return redirect(url_for('student.student_identify', login_id=login_id))
    
    return render_template('student/identify.html', login_id=login_id, quiz=quiz)

@student_bp.route('/<login_id>/attempt/<int:attempt_id>', methods=['GET'])
def attempt_quiz(login_id, attempt_id):
    """Quiz attempt interface"""
    student_session = get_student_quiz_session()
    if not student_session or student_session['login_id'] != login_id:
        flash('Invalid session.', 'error')
        return redirect(url_for('student.quiz_login_page', login_id=login_id))
    
    attempt = StudentAttempt.query.get_or_404(attempt_id)
    quiz = Quiz.query.get_or_404(attempt.quiz_id)
    
    # Get questions
    quiz_questions = db.session.query(QuestionBank, QuizQuestion).join(
        QuizQuestion, QuestionBank.id == QuizQuestion.question_bank_id
    ).filter(QuizQuestion.quiz_id == quiz.id).order_by(QuizQuestion.order_index).all()

    # Some older/direct-added questions store JSON as a string; normalize it
    # so the attempt template can always render options safely.
    for question, _ in quiz_questions:
        if isinstance(question.options_json, str):
            try:
                question.options_json = json.loads(question.options_json)
            except json.JSONDecodeError:
                question.options_json = {}
    
    # Get student answers
    student_answers = {
        sa.question_bank_id: sa for sa in StudentAnswer.query.filter_by(attempt_id=attempt_id).all()
    }
    
    # Check if time is up
    time_limit_minutes = quiz.duration_minutes
    elapsed_minutes = int((datetime.utcnow() - attempt.start_time).total_seconds() / 60)
    time_remaining = time_limit_minutes - elapsed_minutes
    
    if time_remaining <= 0:
        # Auto-submit
        mark_attempt_complete(attempt, auto_submitted=True)
        return redirect(url_for('student.result', login_id=login_id, attempt_id=attempt_id))
    
    return render_template('student/attempt.html', 
                          quiz=quiz, 
                          attempt=attempt, 
                          login_id=login_id,
                          questions=quiz_questions,
                          student_answers=student_answers,
                          time_remaining=time_remaining)

@student_bp.route('/<login_id>/autosave/<int:attempt_id>', methods=['POST'])
def autosave_answer(login_id, attempt_id):
    """Autosave student answer"""
    student_session = get_student_quiz_session()
    if not student_session or student_session['login_id'] != login_id:
        return jsonify({'error': 'Invalid session'}), 403
    
    attempt = StudentAttempt.query.get_or_404(attempt_id)
    if attempt.status != 'IN_PROGRESS':
        return jsonify({'error': 'Quiz already submitted'}), 400
    
    try:
        question_id = request.json.get('question_id')
        selected_answer = request.json.get('answer')
        
        # Find or create student answer
        student_answer = StudentAnswer.query.filter_by(
            attempt_id=attempt_id,
            question_bank_id=question_id
        ).first()
        
        if not student_answer:
            student_answer = StudentAnswer(
                attempt_id=attempt_id,
                question_bank_id=question_id,
                selected_answer=selected_answer
            )
            db.session.add(student_answer)
        else:
            student_answer.selected_answer = selected_answer
        
        db.session.commit()
        return jsonify({'success': True})
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@student_bp.route('/<login_id>/submit/<int:attempt_id>', methods=['POST'])
def submit_quiz(login_id, attempt_id):
    """Submit quiz"""
    student_session = get_student_quiz_session()
    if not student_session or student_session['login_id'] != login_id:
        return jsonify({'error': 'Invalid session'}), 403
    
    attempt = StudentAttempt.query.get_or_404(attempt_id)
    
    try:
        # Mark as complete
        mark_attempt_complete(attempt, auto_submitted=False)
        return jsonify({'success': True, 'redirect_url': url_for('student.result', login_id=login_id, attempt_id=attempt_id)})
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@student_bp.route('/<login_id>/result/<int:attempt_id>', methods=['GET'])
def result(login_id, attempt_id):
    """Show quiz result to student"""
    attempt = StudentAttempt.query.get_or_404(attempt_id)
    quiz = Quiz.query.get_or_404(attempt.quiz_id)
    
    # Get questions and answers
    quiz_questions_with_answers = []
    for qa in db.session.query(QuestionBank, QuizQuestion).join(
        QuizQuestion, QuestionBank.id == QuizQuestion.question_bank_id
    ).filter(QuizQuestion.quiz_id == quiz.id).order_by(QuizQuestion.order_index).all():
        
        question = qa[0]
        student_answer = StudentAnswer.query.filter_by(
            attempt_id=attempt_id,
            question_bank_id=question.id
        ).first()
        
        quiz_questions_with_answers.append({
            'question': question,
            'student_answer': student_answer
        })
    
    return render_template('student/result.html', 
                          quiz=quiz, 
                          attempt=attempt, 
                          questions_with_answers=quiz_questions_with_answers)

@student_bp.route('/<login_id>/submitted', methods=['GET'])
def submitted(login_id):
    """Show submission confirmation"""
    return render_template('student/submitted.html', login_id=login_id)
