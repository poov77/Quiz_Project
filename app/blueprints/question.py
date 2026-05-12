"""
Question management blueprint
"""

from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from app.utils.auth import login_required, get_admin_id
from app.models import db, Quiz, QuizQuestion, QuestionBank
from app.utils.csv_handler import parse_csv_questions, save_parsed_questions, get_csv_upload_template
import json

question_bp = Blueprint('question', __name__)


def normalize_subject(subject_value):
    """Return a safe subject value for question records."""
    return (subject_value or '').strip() or 'General'

@question_bp.route('/quiz/<int:quiz_id>/questions', methods=['GET', 'POST'])
@login_required
def manage_questions(quiz_id):
    """Manage questions in a quiz"""
    admin_id = get_admin_id()
    quiz = Quiz.query.get_or_404(quiz_id)
    
    # Verify ownership
    if quiz.admin_id != admin_id:
        flash('Unauthorized access.', 'error')
        return redirect(url_for('quiz.quiz_list'))
    
    if request.method == 'POST':
        action = request.form.get('action')
        
        if action == 'add':
            # Add existing question to quiz
            question_id = request.form.get('question_id')
            if not question_id:
                flash('Please select a question.', 'error')
                return redirect(url_for('question.manage_questions', quiz_id=quiz_id))
            
            # Get the max order_index
            max_order = db.session.query(db.func.max(QuizQuestion.order_index)).filter_by(quiz_id=quiz_id).scalar()
            order_index = (max_order or 0) + 1
            
            try:
                qq = QuizQuestion(
                    quiz_id=quiz_id,
                    question_bank_id=int(question_id),
                    order_index=order_index
                )
                db.session.add(qq)
                db.session.commit()
                flash('Question added to quiz!', 'success')
            except Exception as e:
                flash(f'Error adding question: {str(e)}', 'error')
        
        elif action == 'delete':
            # Delete question from quiz
            qa_id = request.form.get('qa_id')
            try:
                qa = QuizQuestion.query.get_or_404(qa_id)
                if qa.quiz_id != quiz_id:
                    flash('Unauthorized.', 'error')
                    return redirect(url_for('question.manage_questions', quiz_id=quiz_id))
                
                db.session.delete(qa)
                db.session.commit()
                flash('Question removed from quiz!', 'success')
            except Exception as e:
                flash(f'Error deleting question: {str(e)}', 'error')
        
        elif action == 'reorder':
            # Reorder questions
            try:
                order_data = request.form.get('order_data', '[]')
                import json
                orders = json.loads(order_data)
                
                for idx, qa_id in enumerate(orders, 1):
                    qa = QuizQuestion.query.get(qa_id)
                    if qa and qa.quiz_id == quiz_id:
                        qa.order_index = idx
                
                db.session.commit()
                flash('Questions reordered successfully!', 'success')
            except Exception as e:
                flash(f'Error reordering: {str(e)}', 'error')
        
        return redirect(url_for('question.manage_questions', quiz_id=quiz_id))
    
    # Get questions in quiz
    quiz_questions = db.session.query(QuestionBank, QuizQuestion).join(
        QuizQuestion, QuestionBank.id == QuizQuestion.question_bank_id
    ).filter(QuizQuestion.quiz_id == quiz_id).order_by(QuizQuestion.order_index).all()
    
    # Get all available questions for selection
    available_questions = QuestionBank.query.all()
    
    return render_template('admin/quiz/questions.html', quiz=quiz, 
                         quiz_questions=quiz_questions, 
                         available_questions=available_questions)

@question_bp.route('/question-bank', methods=['GET', 'POST'])
@login_required
def question_bank():
    """Manage question bank"""
    admin_id = get_admin_id()
    
    if request.method == 'POST':
        action = request.form.get('action')
        
        if action == 'add':
            try:
                question_text = request.form.get('question_text', '').strip()
                question_type = request.form.get('question_type', 'MCQ').upper()
                subject = normalize_subject(request.form.get('subject'))
                marks = float(request.form.get('marks', 1))
                negative_marks = float(request.form.get('negative_marks', 0))
                explanation = request.form.get('explanation', '').strip()
                
                if not question_text:
                    flash('Question text is required.', 'error')
                    return redirect(url_for('question.question_bank'))
                
                if question_type == 'MCQ':
                    option_a = request.form.get('option_a', '').strip()
                    option_b = request.form.get('option_b', '').strip()
                    option_c = request.form.get('option_c', '').strip()
                    option_d = request.form.get('option_d', '').strip()
                    correct_answer = request.form.get('correct_answer', '').strip().upper()
                    
                    if not all([option_a, option_b, option_c, option_d]):
                        flash('All MCQ options are required.', 'error')
                        return redirect(url_for('question.question_bank'))
                    
                    if correct_answer not in ['A', 'B', 'C', 'D']:
                        flash('Correct answer must be A, B, C, or D.', 'error')
                        return redirect(url_for('question.question_bank'))
                    
                    import json
                    options_json = {
                        'A': option_a,
                        'B': option_b,
                        'C': option_c,
                        'D': option_d
                    }
                
                elif question_type == 'TRUE_FALSE':
                    correct_answer = request.form.get('correct_answer', 'TRUE').upper()
                    if correct_answer not in ['TRUE', 'FALSE']:
                        flash('Correct answer must be TRUE or FALSE.', 'error')
                        return redirect(url_for('question.question_bank'))
                    
                    import json
                    options_json = {'TRUE': 'True', 'FALSE': 'False'}
                
                else:  # SHORT_ANSWER
                    correct_answer = request.form.get('correct_answer', '').strip()
                    options_json = None
                
                q = QuestionBank(
                    subject=subject,
                    question_text=question_text,
                    question_type=question_type,
                    options_json=options_json,
                    correct_answer=correct_answer,
                    marks=marks,
                    negative_marks=negative_marks,
                    explanation=explanation
                )
                db.session.add(q)
                db.session.commit()
                flash('Question added to bank!', 'success')
            
            except Exception as e:
                flash(f'Error adding question: {str(e)}', 'error')
            
            return redirect(url_for('question.question_bank'))
    
    # Get all questions
    questions = QuestionBank.query.order_by(QuestionBank.subject, QuestionBank.created_at.desc()).all()
    
    return render_template('admin/question-bank.html', questions=questions)

@question_bp.route('/quiz/<int:quiz_id>/import-csv', methods=['GET', 'POST'])
@login_required
def import_csv(quiz_id):
    """Import questions from CSV"""
    admin_id = get_admin_id()
    quiz = Quiz.query.get_or_404(quiz_id)
    
    # Verify ownership
    if quiz.admin_id != admin_id:
        flash('Unauthorized access.', 'error')
        return redirect(url_for('quiz.quiz_list'))
    
    if request.method == 'POST':
        # Check if file was uploaded
        if 'csv_file' not in request.files:
            flash('No file selected.', 'error')
            return redirect(url_for('question.import_csv', quiz_id=quiz_id))
        
        file = request.files['csv_file']
        if file.filename == '':
            flash('No file selected.', 'error')
            return redirect(url_for('question.import_csv', quiz_id=quiz_id))
        
        try:
            if not file.filename.endswith('.csv'):
                flash('Please upload a CSV file.', 'error')
                return redirect(url_for('question.import_csv', quiz_id=quiz_id))
            
            # Read file content
            content = file.read()
            
            # Parse CSV
            questions, errors = parse_csv_questions(content)
            
            if errors:
                flash(f'CSV had errors: {"; ".join(errors[:5])}', 'warning')
            
            if questions:
                # Save questions to question_bank
                saved_count, error = save_parsed_questions(questions)
                
                if error:
                    flash(f'Error saving questions: {error}', 'error')
                else:
                    flash(f'{saved_count} questions imported!', 'success')
            
            return redirect(url_for('question.manage_questions', quiz_id=quiz_id))
        
        except Exception as e:
            flash(f'Error processing file: {str(e)}', 'error')
            return redirect(url_for('question.import_csv', quiz_id=quiz_id))
    
    return render_template('admin/quiz/import-csv.html', quiz=quiz)

@question_bp.route('/quiz/<int:quiz_id>/add-direct-question', methods=['POST'])
@login_required
def add_direct_question(quiz_id):
    """Create a new question directly and add to quiz"""
    admin_id = get_admin_id()
    quiz = Quiz.query.get_or_404(quiz_id)
    
    # Verify ownership
    if quiz.admin_id != admin_id:
        flash('Unauthorized access.', 'error')
        return redirect(url_for('quiz.quiz_list'))
    
    try:
        # Get form data
        subject = normalize_subject(request.form.get('subject'))
        question_text = request.form.get('question_text', '').strip()
        question_type = request.form.get('question_type', 'MCQ').upper()
        marks = float(request.form.get('marks', 1))
        negative_marks = float(request.form.get('negative_marks', 0))
        explanation = request.form.get('explanation', '').strip()
        
        if not question_text:
            flash('Question text is required.', 'error')
            return redirect(url_for('question.manage_questions', quiz_id=quiz_id))
        
        if question_type == 'MCQ':
            option_a = request.form.get('option_a', '').strip()
            option_b = request.form.get('option_b', '').strip()
            option_c = request.form.get('option_c', '').strip()
            option_d = request.form.get('option_d', '').strip()
            correct_answer = request.form.get('correct_answer', '').strip().upper()
            
            if not all([option_a, option_b, option_c, option_d]):
                flash('All MCQ options are required.', 'error')
                return redirect(url_for('question.manage_questions', quiz_id=quiz_id))
            
            if correct_answer not in ['A', 'B', 'C', 'D']:
                flash('Correct answer must be A, B, C, or D.', 'error')
                return redirect(url_for('question.manage_questions', quiz_id=quiz_id))
            
            options_json = {
                'A': option_a,
                'B': option_b,
                'C': option_c,
                'D': option_d
            }
        
        elif question_type == 'TRUE_FALSE':
            correct_answer = request.form.get('tf_answer', 'TRUE').upper()
            if correct_answer not in ['TRUE', 'FALSE']:
                flash('Correct answer must be TRUE or FALSE.', 'error')
                return redirect(url_for('question.manage_questions', quiz_id=quiz_id))
            
            options_json = {'TRUE': 'True', 'FALSE': 'False'}
        
        else:  # SHORT_ANSWER
            correct_answer = request.form.get('short_answer', '').strip()
            if not correct_answer:
                flash('Correct answer is required for short answer questions.', 'error')
                return redirect(url_for('question.manage_questions', quiz_id=quiz_id))
            options_json = None
        
        # Create question in question bank
        q = QuestionBank(
            subject=subject,
            question_text=question_text,
            question_type=question_type,
            options_json=json.dumps(options_json) if options_json else None,
            correct_answer=correct_answer,
            marks=marks,
            negative_marks=negative_marks,
            explanation=explanation
        )
        db.session.add(q)
        db.session.flush()  # Get the ID without committing
        
        # Now add to quiz
        max_order = db.session.query(db.func.max(QuizQuestion.order_index)).filter_by(quiz_id=quiz_id).scalar()
        order_index = (max_order or 0) + 1
        
        qq = QuizQuestion(
            quiz_id=quiz_id,
            question_bank_id=q.id,
            order_index=order_index
        )
        db.session.add(qq)
        db.session.commit()
        
        flash('Question created and added to quiz successfully!', 'success')
    
    except Exception as e:
        db.session.rollback()
        flash(f'Error creating question: {str(e)}', 'error')
    
    return redirect(url_for('question.manage_questions', quiz_id=quiz_id))

@question_bp.route('/quiz/<int:quiz_id>/import-documents', methods=['GET', 'POST'])
@login_required
def import_documents(quiz_id):
    """Import questions from PDF or Word documents"""
    admin_id = get_admin_id()
    quiz = Quiz.query.get_or_404(quiz_id)
    
    # Verify ownership
    if quiz.admin_id != admin_id:
        flash('Unauthorized access.', 'error')
        return redirect(url_for('quiz.quiz_list'))
    
    if request.method == 'POST':
        if 'doc_file' not in request.files:
            flash('No file selected.', 'error')
            return redirect(url_for('question.import_documents', quiz_id=quiz_id))
        
        file = request.files['doc_file']
        if file.filename == '':
            flash('No file selected.', 'error')
            return redirect(url_for('question.import_documents', quiz_id=quiz_id))
        
        subject = normalize_subject(request.form.get('subject'))
        
        try:
            filename = file.filename.lower()
            extracted_text = ""
            
            if filename.endswith('.pdf'):
                extracted_text = extract_text_from_pdf(file)
            elif filename.endswith(('.docx', '.doc')):
                extracted_text = extract_text_from_docx(file)
            else:
                flash('Please upload a PDF or Word document (.pdf, .docx, .doc).', 'error')
                return redirect(url_for('question.import_documents', quiz_id=quiz_id))
            
            if not extracted_text:
                flash('Could not extract text from document.', 'error')
                return redirect(url_for('question.import_documents', quiz_id=quiz_id))
            
            # Split text into questions
            questions_text = extract_text_from_document(extracted_text)
            
            return render_template('admin/quiz/import-preview.html', 
                                 quiz=quiz, 
                                 questions=questions_text,
                                 subject=subject)
        
        except Exception as e:
            flash(f'Error processing document: {str(e)}', 'error')
            return redirect(url_for('question.import_documents', quiz_id=quiz_id))
    
    return render_template('admin/quiz/import-documents.html', quiz=quiz)

def extract_text_from_pdf(file):
    """Extract text from PDF file"""
    try:
        import PyPDF2
        pdf_reader = PyPDF2.PdfReader(file)
        text = ""
        for page in pdf_reader.pages:
            text += page.extract_text() + "\n"
        return text
    except Exception as e:
        flash(f'Error reading PDF: {str(e)}', 'error')
        return ""

def extract_text_from_docx(file):
    """Extract text from DOCX file"""
    try:
        from docx import Document
        doc = Document(file)
        text = ""
        for para in doc.paragraphs:
            if para.text.strip():
                text += para.text + "\n"
        return text
    except Exception as e:
        flash(f'Error reading Word document: {str(e)}', 'error')
        return ""

def extract_text_from_document(text):
    """Parse extracted text into question items"""
    # Split by common delimiters
    lines = text.split('\n')
    questions = []
    current_question = ""
    
    for line in lines:
        line = line.strip()
        if not line:
            if current_question:
                questions.append(current_question)
                current_question = ""
        else:
            if current_question:
                current_question += " " + line
            else:
                current_question = line
    
    if current_question:
        questions.append(current_question)
    
    return [q for q in questions if len(q) > 10]

@question_bp.route('/csv-template', methods=['GET'])
@login_required
def get_csv_template():
    """Download CSV template"""
    csv_content = get_csv_upload_template()
    
    from flask import make_response
    response = make_response(csv_content)
    response.headers['Content-Disposition'] = 'attachment; filename=questions_template.csv'
    response.headers['Content-Type'] = 'text/csv'
    
    return response
