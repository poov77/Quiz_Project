"""
CSV handling utilities for bulk question upload
"""

import csv
import json
from io import StringIO, BytesIO
from app.models import db, QuestionBank

def parse_csv_questions(file_content):
    """
    Parse CSV file with questions
    
    Expected CSV format:
    question_text, question_type, option_a, option_b, option_c, option_d, 
    correct_answer, marks, negative_marks, explanation, subject
    
    Returns: (questions_list, errors_list)
    """
    try:
        # Handle both string and bytes content
        if isinstance(file_content, bytes):
            file_content = file_content.decode('utf-8')
        
        reader = csv.DictReader(StringIO(file_content))
        questions = []
        errors = []
        
        for row_num, row in enumerate(reader, start=2):  # Start at 2 because row 1 is header
            try:
                # Validate required fields
                question_text = row.get('question_text', '').strip()
                question_type = row.get('question_type', '').strip().upper()
                subject = row.get('subject', 'General').strip()
                marks = float(row.get('marks', 1))
                negative_marks = float(row.get('negative_marks', 0))
                explanation = row.get('explanation', '').strip()
                
                if not question_text:
                    errors.append(f"Row {row_num}: Question text is required")
                    continue
                
                if question_type not in ['MCQ', 'TRUE_FALSE', 'SHORT_ANSWER']:
                    errors.append(f"Row {row_num}: Invalid question type. Must be MCQ, TRUE_FALSE, or SHORT_ANSWER")
                    continue
                
                # Handle MCQ
                if question_type == 'MCQ':
                    option_a = row.get('option_a', '').strip()
                    option_b = row.get('option_b', '').strip()
                    option_c = row.get('option_c', '').strip()
                    option_d = row.get('option_d', '').strip()
                    correct_answer = row.get('correct_answer', '').strip().upper()
                    
                    if not all([option_a, option_b, option_c, option_d]):
                        errors.append(f"Row {row_num}: MCQ requires options A, B, C, D")
                        continue
                    
                    if correct_answer not in ['A', 'B', 'C', 'D']:
                        errors.append(f"Row {row_num}: Correct answer must be A, B, C, or D")
                        continue
                    
                    options_json = {
                        'A': option_a,
                        'B': option_b,
                        'C': option_c,
                        'D': option_d
                    }
                
                # Handle TRUE_FALSE
                elif question_type == 'TRUE_FALSE':
                    correct_answer = row.get('correct_answer', '').strip().upper()
                    
                    if correct_answer not in ['TRUE', 'FALSE']:
                        errors.append(f"Row {row_num}: Correct answer must be TRUE or FALSE")
                        continue
                    
                    options_json = {
                        'TRUE': 'True',
                        'FALSE': 'False'
                    }
                
                # Handle SHORT_ANSWER
                else:  # SHORT_ANSWER
                    correct_answer = row.get('correct_answer', '').strip()
                    options_json = None
                
                # Create question object
                question = {
                    'subject': subject,
                    'question_text': question_text,
                    'question_type': question_type,
                    'options_json': options_json,
                    'correct_answer': correct_answer,
                    'marks': marks,
                    'negative_marks': negative_marks,
                    'explanation': explanation
                }
                
                questions.append(question)
            
            except ValueError as e:
                errors.append(f"Row {row_num}: Invalid number format - {str(e)}")
            except Exception as e:
                errors.append(f"Row {row_num}: {str(e)}")
        
        return questions, errors
    
    except Exception as e:
        return [], [f"Error parsing CSV: {str(e)}"]

def save_parsed_questions(questions):
    """Save parsed questions to the database"""
    try:
        for q in questions:
            question = QuestionBank(**q)
            db.session.add(question)
        
        db.session.commit()
        return len(questions), None
    
    except Exception as e:
        db.session.rollback()
        return 0, str(e)

def export_quiz_results_csv(attempt_list):
    """
    Export quiz results to CSV format
    
    Returns: CSV string
    """
    if not attempt_list:
        return ""
    
    output = StringIO()
    writer = csv.writer(output)
    
    # Header
    writer.writerow([
        'Attempt ID',
        'Student Name',
        'Register Number',
        'Email',
        'Phone',
        'Start Time',
        'End Time',
        'Time Taken (seconds)',
        'Score',
        'Percentage',
        'Result'
    ])
    
    # Data rows
    for attempt in attempt_list:
        writer.writerow([
            attempt.id,
            attempt.student_name,
            attempt.register_number,
            attempt.email or '',
            attempt.phone or '',
            attempt.start_time.strftime('%Y-%m-%d %H:%M:%S') if attempt.start_time else '',
            attempt.end_time.strftime('%Y-%m-%d %H:%M:%S') if attempt.end_time else '',
            attempt.time_taken_seconds or '',
            attempt.score or '',
            f"{attempt.percentage:.2f}%" if attempt.percentage is not None else '',
            attempt.pass_fail or 'PENDING'
        ])
    
    return output.getvalue()

def get_csv_upload_template():
    """Get a template for CSV upload"""
    output = StringIO()
    writer = csv.writer(output)
    
    writer.writerow([
        'question_text',
        'question_type',
        'option_a',
        'option_b',
        'option_c',
        'option_d',
        'correct_answer',
        'marks',
        'negative_marks',
        'explanation',
        'subject'
    ])
    
    # Add example row
    writer.writerow([
        'What is 2+2?',
        'MCQ',
        '3',
        '4',
        '5',
        '6',
        'B',
        '1',
        '0',
        'The sum of 2 and 2 is 4',
        'Mathematics'
    ])
    
    return output.getvalue()
