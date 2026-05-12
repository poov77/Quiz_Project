# College Quiz Assessment System

A complete, production-grade college quiz assessment system built with Flask, MySQL, and vanilla HTML/CSS/JavaScript. Designed for academic institutions to create, manage, and evaluate student quizzes with auto-grading capabilities.

## Features

### For Administrators
- **Dashboard**: View quiz statistics, active quizzes, student attempts, and pass rates at a glance
- **Quiz Management**: Create, edit, duplicate, and delete quizzes with detailed configurations
- **Question Bank**: Build a repository of reusable questions across different subjects
- **CSV Import**: Bulk import questions from CSV files
- **Quiz Launch**: Generate secure login credentials for students to access quizzes
- **Results Analytics**: View detailed results, statistics, and export to CSV
- **Live Monitoring**: Track student attempts in real-time
- **Student Management**: View per-student results and reset attempts if needed

### For Students
- **Secure Login**: Access quizzes using unique credentials per quiz
- **Student Identification**: Enter name and registration number for tracking
- **Quiz Attempt Interface**: Full-featured exam interface with:
  - Countdown timer with auto-submission
  - Question navigation panel
  - Multiple question types (MCQ, True/False, Short Answer)
  - Auto-save every 30 seconds
  - Tab-switch detection and warning
  - Keyboard shortcuts prevention
- **Instant Results**: View score, percentage, pass/fail status
- **Answer Review**: Review all questions, correct answers, and explanations
- **One-Attempt Enforcement**: Optional limitation on quiz retakes

### Scoring & Grading
- **Auto-Grading**: MCQ and True/False questions evaluated automatically
- **Partial Marking**: Configurable marks and negative marking per question
- **Statistics**: Calculate average score, pass percentage, difficulty analysis
- **Manual Review**: Short answer questions marked by instructors

## Technology Stack

- **Backend**: Flask 3.1.3 with Blueprints
- **Database**: MySQL 8.0 with SQLAlchemy ORM
- **Frontend**: Jinja2 templates, vanilla HTML/CSS/JavaScript
- **Authentication**: Flask-Login with SHA-256 password hashing
- **Data**: CSV import/export with pandas

## Installation & Setup

### Prerequisites
- Python 3.8+
- MySQL 8.0+ running on localhost:3306
- MySQL user with credentials: `root` / `3006`

### Step 1: Clone or Download Project
```bash
# Navigate to your workspace
cd k:\Quiz_Project
```

### Step 2: Create Virtual Environment
```bash
python -m venv venv
```

### Step 3: Activate Virtual Environment
```bash
# On Windows PowerShell
.\venv\Scripts\Activate.ps1

# Or on Windows Command Prompt
venv\Scripts\activate
```

### Step 4: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 5: Configure Database Connection
The `.env` file is already configured with:
```
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=3006
DB_NAME=college_quiz_db
```

### Step 6: Initialize Database
```bash
python seeds/init_db.py
```

This will:
- Create the `college_quiz_db` database
- Create all required tables with relationships
- Set up proper schema and indexes

### Step 7: Seed Sample Data
```bash
python seeds/seed_data.py
```

This will populate:
- Default admin user (username: `admin`, password: `admin123`)
- 10 sample questions across Math, Science, English, History subjects
- 1 sample quiz "Sample Mathematics Quiz"

### Step 8: Start Development Server
```bash
python run.py
```

The application will be available at: **http://localhost:5000**

## Quick Start Guide

### For Administrators

1. **Login**
   - Go to http://localhost:5000/admin/login
   - Username: `admin`
   - Password: `admin123`

2. **Create a Quiz**
   - Click "Create Quiz" on the dashboard
   - Fill quiz details (title, subject, batch, timing, scoring rules)
   - Set start/end times and duration
   - Configure pass marks and marking scheme

3. **Add Questions**
   - After creating a quiz, go to "Manage Questions"
   - Add questions from the question bank
   - Or bulk import from CSV file

4. **Launch Quiz**
   - Click "Launch" on the quiz
   - System generates secure login credentials
   - Share login_id and password with students

5. **Monitor Results**
   - View results in "Results" section
   - Export to CSV for record-keeping
   - Reset student attempts if needed

### For Students

1. **Access Quiz**
   - Go to http://localhost:5000/quiz/[login_id]
   - Enter the shared password

2. **Identify Yourself**
   - Enter your name and registration number
   - Click "Start Quiz"

3. **Take the Quiz**
   - Read each question carefully
   - Select answers or type responses
   - Use question navigation panel to jump between questions
   - Watch the countdown timer
   - Click "Submit" before time runs out (or it auto-submits)

4. **View Results**
   - See your score and pass/fail status immediately
   - Review all questions and correct answers
   - Check explanations provided by instructors

## Database Schema

### Core Tables

**admins**
- id, username, password_hash, email, created_at

**quizzes**
- id, admin_id, title, subject, description, instructions, batch_name, department, semester, expected_students, start_datetime, end_datetime, duration_minutes, total_marks, pass_marks, is_active, is_scheduled, allow_one_attempt, shuffle_questions, shuffle_options, created_at

**question_bank**
- id, subject, question_text, question_type, options_json, correct_answer, marks, negative_marks, explanation, created_at

**quiz_questions**
- id, quiz_id, question_bank_id, order_index (junction table)

**quiz_access**
- id, quiz_id, login_id (8-char alphanumeric), password_hash, created_at

**student_attempts**
- id, quiz_id, student_name, register_number, email, phone, start_time, end_time, time_taken_seconds, score, percentage, pass_fail, status, created_at

**student_answers**
- id, attempt_id, question_bank_id, selected_answer, is_correct, marks_awarded, created_at

## API Routes

### Authentication Routes

```
POST   /admin/login                    - Admin login
GET    /admin/logout                   - Admin logout
```

### Admin Dashboard

```
GET    /admin/dashboard                - Dashboard with statistics
```

### Quiz Management

```
GET    /admin/quiz/list                - List all quizzes
GET    /admin/quiz/create              - Create quiz form
POST   /admin/quiz/create              - Submit new quiz
GET    /admin/quiz/<id>/edit           - Edit quiz form
POST   /admin/quiz/<id>/edit           - Save quiz changes
GET    /admin/quiz/<id>/preview        - Preview quiz as student
POST   /admin/quiz/<id>/duplicate      - Duplicate an existing quiz
POST   /admin/quiz/<id>/toggle-active  - Enable/disable quiz
GET    /admin/quiz/<id>/launch         - Generate login credentials
GET    /admin/quiz/<id>/live-status    - Monitor live attempts
```

### Question Management

```
GET    /admin/quiz/<id>/questions           - Manage quiz questions
POST   /admin/quiz/<id>/questions           - Add/delete/reorder questions
GET    /admin/question-bank                 - View all questions
POST   /admin/question-bank                 - Add new question
GET    /admin/quiz/<id>/import-csv          - CSV import form
POST   /admin/quiz/<id>/import-csv          - Process CSV import
GET    /csv-template                        - Download CSV template
```

### Student Quiz Access

```
GET    /quiz/<login_id>                     - Login page
POST   /quiz/<login_id>/login               - Validate password
GET    /quiz/<login_id>/identify            - Student identification form
POST   /quiz/<login_id>/identify            - Start quiz attempt
GET    /quiz/<login_id>/attempt/<attempt_id>    - Quiz interface
POST   /quiz/<login_id>/autosave/<attempt_id>   - Auto-save answer
POST   /quiz/<login_id>/submit/<attempt_id>     - Submit quiz
GET    /quiz/<login_id>/result/<attempt_id>     - View results
```

### Results & Analytics

```
GET    /admin/results                       - All results with filters
GET    /admin/results/<quiz_id>             - Quiz-specific results
GET    /admin/results/<quiz_id>/statistics  - Quiz statistics
GET    /admin/results/attempt/<attempt_id>  - Individual attempt detail
POST   /admin/results/<quiz_id>/export-csv  - Export results to CSV
GET    /admin/results/<quiz_id>/print       - Printable results
POST   /admin/results/attempt/<attempt_id>/reset - Reset attempt
```

## Question Types

### 1. Multiple Choice Questions (MCQ)
- 4 options with one correct answer
- Marks awarded for correct, deducted for wrong

### 2. True/False
- 2 options (True/False)
- Same marking as MCQ

### 3. Short Answer
- Text input by student
- Manually evaluated by instructors
- Default marks (no auto-grading)

## CSV Import Format

Download the template: `/csv-template`

### Required Columns:
| Column | Type | Example |
|--------|------|---------|
| question_text | Text | "What is the capital of India?" |
| question_type | MCQ, TRUE_FALSE, SHORT_ANSWER | "MCQ" |
| option_a | Text (for MCQ/TRUE_FALSE) | "New Delhi" |
| option_b | Text (for MCQ/TRUE_FALSE) | "Mumbai" |
| option_c | Text (for MCQ/TRUE_FALSE) | "Bangalore" |
| option_d | Text (for MCQ/TRUE_FALSE) | "Delhi" |
| correct_answer | A, B, C, D, True, False | "A" |
| marks | Number | 1 |
| negative_marks | Number | 0 |
| explanation | Text | "New Delhi is the capital city of India" |
| subject | Text | "General Knowledge" |

## Configuration

Edit `config.py` to modify:
- Database connection
- Session timeout
- Debug mode
- Flask environment

Create a `.env` file to override database credentials:
```
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=3006
DB_NAME=college_quiz_db
```

## Security Features

- **Password Hashing**: SHA-256 hashing for both admin and student passwords
- **Session Management**: Secure session tracking with Flask-Login
- **Route Protection**: Login required decorators on admin routes
- **Tab Detection**: Warning if student opens quiz in multiple tabs
- **Keyboard Prevention**: Prevents common cheating shortcuts (Ctrl+C, Ctrl+Q, etc.)
- **Ownership Verification**: Admins can only access their own quizzes

## Troubleshooting

### Database Connection Error
- Verify MySQL is running on localhost:3306
- Check credentials in `.env`
- Run `seeds/init_db.py` to initialize database

### Port 5000 Already in Use
- Change port in `run.py` or set environment variable: `FLASK_PORT=5001`

### Templates Not Loading
- Check Flask is running in debug mode
- Clear browser cache (Ctrl+Shift+Delete)
- Restart Flask server

### Session Timeout
- Modify SESSION_PERMANENT_LIFETIME in `config.py`
- Default: 30 minutes

## File Structure

```
k:\Quiz_Project\
├── app/
│   ├── __init__.py              - Flask app factory
│   ├── models/
│   │   └── models.py            - SQLAlchemy models
│   ├── blueprints/
│   │   ├── auth.py              - Authentication
│   │   ├── dashboard.py         - Admin dashboard
│   │   ├── quiz.py              - Quiz management
│   │   ├── question.py          - Question management
│   │   ├── student.py           - Student quiz flow
│   │   └── results.py           - Results analytics
│   ├── utils/
│   │   ├── auth.py              - Password & session utilities
│   │   ├── quiz_logic.py        - Scoring logic
│   │   └── csv_handler.py       - CSV import/export
│   ├── templates/
│   │   ├── layouts/             - Base templates
│   │   ├── admin/               - Admin templates
│   │   └── student/             - Student templates
│   └── static/
│       ├── css/                 - Stylesheets
│       └── js/                  - JavaScript files
├── seeds/
│   ├── init_db.py               - Database initialization
│   └── seed_data.py             - Sample data
├── config.py                    - Configuration
├── .env                         - Environment variables
├── run.py                       - Entry point
└── requirements.txt             - Dependencies
```

## Default Credentials

### Admin Access
- **URL**: http://localhost:5000/admin/login
- **Username**: `admin`
- **Password**: `admin123`

### Sample Quiz
- **Quiz Title**: Sample Mathematics Quiz
- **Batch**: CSE-A
- **Duration**: 30 minutes
- **Total Marks**: 5
- **Pass Marks**: 3
- Login credentials generated at first launch

## Performance Optimization

- Auto-save throttled to 30 seconds to reduce database load
- Question shuffling option to prevent answer memorization
- Results cached for dashboard statistics
- CSV export with pagination for large datasets

## Future Enhancements

- [ ] Email notifications for quiz availability
- [ ] Mobile-responsive design improvements
- [ ] Advanced question types (matching, fill-in-blanks)
- [ ] Question difficulty analytics
- [ ] Plagiarism detection for short answers
- [ ] Multi-admin support with permission levels
- [ ] Real-time collaboration features
- [ ] Integration with institutional database

## Support & Debugging

Enable verbose logging:
```python
# In app/__init__.py
app.logger.setLevel(logging.DEBUG)
```

Check Flask server logs for errors and debug information.

## License

This project is provided as-is for educational and institutional use.

## Contact

For issues, questions, or suggestions, please contact the system administrator.

---

**Last Updated**: April 2026  
**Version**: 1.0.0  
**Status**: Production Ready
