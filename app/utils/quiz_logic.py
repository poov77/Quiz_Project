"""
Quiz logic utilities - scoring, evaluation, etc.
"""

from datetime import datetime
from app.models import StudentAnswer, QuestionBank

def calculate_score(attempt_id):
    """
    Calculate the score for a student attempt
    Returns: (score, percentage, pass_fail)
    """
    from app.models import StudentAttempt
    
    attempt = StudentAttempt.query.get(attempt_id)
    if not attempt:
        return 0, 0, 'PENDING'
    
    quiz = attempt.quiz
    student_answers = StudentAnswer.query.filter_by(attempt_id=attempt_id).all()
    
    total_score = 0
    max_score = 0
    
    for answer in student_answers:
        question = QuestionBank.query.get(answer.question_bank_id)
        if not question:
            continue
        
        max_score += question.marks
        
        # Check if answer is correct
        if is_answer_correct(question, answer.selected_answer):
            total_score += question.marks
            answer.is_correct = True
            answer.marks_awarded = question.marks
        else:
            # Deduct negative marks for wrong answer
            if question.question_type != 'SHORT_ANSWER':
                total_score -= question.negative_marks
                answer.marks_awarded = -question.negative_marks
            else:
                answer.marks_awarded = 0
            answer.is_correct = False
    
    # Ensure score doesn't go below 0
    total_score = max(0, total_score)
    
    # Calculate percentage
    percentage = (total_score / max_score * 100) if max_score > 0 else 0
    
    # Determine pass/fail
    pass_fail = 'PASS' if total_score >= quiz.pass_marks else 'FAIL'
    
    return total_score, percentage, pass_fail

def is_answer_correct(question, selected_answer):
    """Check if the selected answer is correct"""
    if not selected_answer:
        return False
    
    if question.question_type == 'SHORT_ANSWER':
        # Short answers need manual review, return None for pending
        return None
    
    # For MCQ and TRUE_FALSE, compare with correct answer (case-insensitive)
    return str(selected_answer).upper().strip() == str(question.correct_answer).upper().strip()

def get_time_taken(attempt):
    """Calculate time taken in seconds"""
    if attempt.end_time and attempt.start_time:
        delta = attempt.end_time - attempt.start_time
        return int(delta.total_seconds())
    return None

def mark_attempt_complete(attempt, auto_submitted=False):
    """Mark an attempt as complete"""
    from app.models import db
    
    attempt.end_time = datetime.utcnow()
    attempt.time_taken_seconds = get_time_taken(attempt)
    attempt.status = 'AUTO_SUBMITTED' if auto_submitted else 'SUBMITTED'
    
    # Calculate score
    score, percentage, pass_fail = calculate_score(attempt.id)
    attempt.score = score
    attempt.percentage = percentage
    attempt.pass_fail = pass_fail
    
    db.session.commit()

def get_quiz_statistics(quiz_id):
    """Get statistics for a quiz"""
    from app.models import StudentAttempt
    
    attempts = StudentAttempt.query.filter_by(quiz_id=quiz_id, status='SUBMITTED').all()
    
    if not attempts:
        return {
            'total_attempts': 0,
            'total_students': 0,
            'average_score': 0,
            'average_percentage': 0,
            'highest_score': 0,
            'lowest_score': 0,
            'pass_count': 0,
            'fail_count': 0,
            'pass_percentage': 0
        }
    
    scores = [a.score for a in attempts if a.score is not None]
    percentages = [a.percentage for a in attempts if a.percentage is not None]
    pass_count = len([a for a in attempts if a.pass_fail == 'PASS'])
    fail_count = len([a for a in attempts if a.pass_fail == 'FAIL'])
    
    total_attempts = len(attempts)
    
    return {
        'total_attempts': total_attempts,
        'total_students': len(set([a.register_number for a in attempts])),
        'average_score': sum(scores) / len(scores) if scores else 0,
        'average_percentage': sum(percentages) / len(percentages) if percentages else 0,
        'highest_score': max(scores) if scores else 0,
        'lowest_score': min(scores) if scores else 0,
        'pass_count': pass_count,
        'fail_count': fail_count,
        'pass_percentage': (pass_count / total_attempts * 100) if total_attempts > 0 else 0
    }

def can_student_retake_quiz(quiz, register_number):
    """Check if a student can retake the quiz"""
    if not quiz.allow_one_attempt:
        return True
    
    from app.models import StudentAttempt
    
    # Check if student already has a submitted attempt
    existing_attempt = StudentAttempt.query.filter_by(
        quiz_id=quiz.id,
        register_number=register_number,
        status='SUBMITTED'
    ).first()
    
    return existing_attempt is None
