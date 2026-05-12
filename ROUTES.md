# College Quiz System - Complete Routes Documentation

This document provides comprehensive details about all API endpoints available in the College Quiz Assessment System.

## Authentication Routes

### Admin Login
```
GET /admin/login
```
Returns the admin login form page.

**Response**: HTML login form
**Session Required**: No

---

### Admin Login (Submit)
```
POST /admin/login
```
Authenticates admin credentials and creates session.

**Form Parameters**:
- `username` (string): Admin username
- `password` (string): Admin password

**Response**: 
- Success: Redirect to `/admin/dashboard` (302)
- Failure: Redirect to `/admin/login` with error message

**Validation**:
- Username must be provided
- Password must match SHA-256 hash
- Admin must exist in database

---

### Admin Logout
```
GET /admin/logout
```
Logs out admin and clears session.

**Response**: Redirect to `/admin/login` (302)
**Session Required**: Yes (admin)

---

## Admin Dashboard

### View Dashboard
```
GET /admin/dashboard
```
Displays admin dashboard with statistics.

**Response**: 
```json
{
  "total_quizzes": 5,
  "active_quizzes": 2,
  "total_students": 45,
  "total_attempts": 89,
  "recent_quizzes": [...]
}
```

**Session Required**: Yes (admin)
**Decorators**: @login_required

---

## Quiz Management Routes

### List All Quizzes
```
GET /admin/quiz/list
```
Displays table of all quizzes with actions.

**Response**: HTML table with quiz list
**Query Parameters**:
- `subject` (optional): Filter by subject
- `batch` (optional): Filter by batch
- `sort` (optional): Sort field (title, created_at, etc.)

**Session Required**: Yes (admin)

---

### Create Quiz Form
```
GET /admin/quiz/create
```
Returns the quiz creation form.

**Response**: HTML form
**Session Required**: Yes (admin)

---

### Create Quiz
```
POST /admin/quiz/create
```
Creates a new quiz with provided details.

**Form Parameters**:
- `title` (string, required): Quiz title
- `subject` (string, required): Subject name
- `description` (string): Quiz description
- `instructions` (string): Quiz instructions
- `batch_name` (string, required): Batch identifier
- `department` (string): Department name
- `semester` (string): Semester number
- `expected_students` (integer): Expected number of students
- `start_datetime` (datetime, required): Quiz start time
- `end_datetime` (datetime, required): Quiz end time
- `duration_minutes` (integer, required): Quiz duration in minutes
- `total_marks` (decimal, required): Total marks
- `pass_marks` (decimal, required): Passing marks
- `is_active` (boolean): Whether quiz is active
- `is_scheduled` (boolean): Whether quiz is scheduled
- `allow_one_attempt` (boolean): Limit to one attempt per student
- `shuffle_questions` (boolean): Randomize question order
- `shuffle_options` (boolean): Randomize option order for MCQs

**Response**: 
- Success: Redirect to quiz management page (302)
- Failure: Re-render form with validation errors

**Validation**:
- Title must be unique
- Start time < End time
- Duration must match time window
- Total marks > Pass marks
- All required fields present

**Session Required**: Yes (admin)

---

### Edit Quiz Form
```
GET /admin/quiz/<id>/edit
```
Returns the quiz editing form.

**URL Parameters**:
- `id` (integer): Quiz ID

**Response**: HTML form pre-populated with quiz data
**Session Required**: Yes (admin)
**Ownership Check**: Admin must be quiz owner

---

### Save Quiz Changes
```
POST /admin/quiz/<id>/edit
```
Updates quiz details.

**URL Parameters**:
- `id` (integer): Quiz ID

**Form Parameters**: Same as quiz creation

**Response**: Redirect to quiz list (302)
**Session Required**: Yes (admin)

---

### Preview Quiz
```
GET /admin/quiz/<id>/preview
```
Displays quiz preview as students would see it.

**URL Parameters**:
- `id` (integer): Quiz ID

**Response**: HTML preview with all questions and options
**Session Required**: Yes (admin)

---

### Duplicate Quiz
```
POST /admin/quiz/<id>/duplicate
```
Creates a copy of an existing quiz.

**URL Parameters**:
- `id` (integer): Quiz ID to duplicate

**Form Parameters**:
- `new_title` (string, required): Name for duplicated quiz

**Response**: Redirect to new quiz (302)
**Session Required**: Yes (admin)

---

### Toggle Quiz Active Status
```
POST /admin/quiz/<id>/toggle-active
```
Activates or deactivates a quiz.

**URL Parameters**:
- `id` (integer): Quiz ID

**Response**: JSON response
```json
{
  "success": true,
  "is_active": true,
  "message": "Quiz activated"
}
```

**Session Required**: Yes (admin)

---

### Launch Quiz
```
GET /admin/quiz/<id>/launch
```
Generates login credentials for students and displays them.

**URL Parameters**:
- `id` (integer): Quiz ID

**Response** (JSON):
```json
{
  "quiz_id": 1,
  "login_id": "vGKFleuu",
  "password": "14gIc1",
  "quiz_url": "http://localhost:5000/quiz/vGKFleuu"
}
```

**Login Credentials Generated**:
- `login_id`: 8-character alphanumeric string
- `password`: Auto-generated, SHA-256 hashed
- Credentials stored in quiz_access table

**Session Required**: Yes (admin)

---

### Live Status Monitoring
```
GET /admin/quiz/<id>/live-status
```
Shows real-time monitoring of student attempts.

**URL Parameters**:
- `id` (integer): Quiz ID

**Response**: HTML with live attempt table and statistics
- Total students expected
- Currently attempting
- Already submitted
- Not started

**Updates**: Page auto-refreshes every 10 seconds
**Session Required**: Yes (admin)

---

## Question Management Routes

### Manage Quiz Questions
```
GET /admin/quiz/<id>/questions
```
Displays form to add/remove/reorder questions for a quiz.

**URL Parameters**:
- `id` (integer): Quiz ID

**Response**: HTML with available questions dropdown and current question list
**Session Required**: Yes (admin)

---

### Add/Remove/Reorder Questions
```
POST /admin/quiz/<id>/questions
```
Modifies questions in a quiz.

**URL Parameters**:
- `id` (integer): Quiz ID

**Form Parameters**:
- `action` (string): "add", "delete", or "reorder"
- `question_id` (integer): For add action
- `qa_id` (integer): For delete action
- `order_data` (JSON): For reorder action

**Response**: Redirect to questions page (302)
**Session Required**: Yes (admin)

---

### View Question Bank
```
GET /admin/question-bank
```
Displays all questions in the question bank.

**Response**: HTML table with all questions
**Query Parameters**:
- `subject` (optional): Filter by subject
- `type` (optional): Filter by question type
- `search` (optional): Search in question text

**Session Required**: Yes (admin)

---

### Add Question to Bank
```
POST /admin/question-bank
```
Creates a new question in the question bank.

**Form Parameters**:
- `subject` (string): Subject name
- `question_text` (string, required): Question text
- `question_type` (string, required): MCQ, TRUE_FALSE, or SHORT_ANSWER
- `option_a`, `option_b`, `option_c`, `option_d` (string): For MCQ questions
- `correct_answer` (string, required): Correct answer
- `marks` (decimal, required): Marks for correct answer
- `negative_marks` (decimal): Marks deducted for wrong answer
- `explanation` (string): Explanation for answer

**Response**: 
- Success: Redirect to question bank (302)
- Failure: Re-render form with errors

**Validation**:
- Question text cannot be empty
- Correct answer must match question type
- Marks must be positive
- All required fields present

**Session Required**: Yes (admin)

---

### Import Questions from CSV
```
GET /admin/quiz/<id>/import-csv
```
Returns CSV import form for a quiz.

**URL Parameters**:
- `id` (integer): Quiz ID

**Response**: HTML upload form with instructions
**Session Required**: Yes (admin)

---

### Process CSV Import
```
POST /admin/quiz/<id>/import-csv
```
Processes CSV file and imports questions.

**URL Parameters**:
- `id` (integer): Quiz ID

**Form Parameters**:
- `csv_file` (file, required): CSV file

**CSV Format**:
```
question_text,question_type,option_a,option_b,option_c,option_d,correct_answer,marks,negative_marks,explanation,subject
"What is 2+2?",MCQ,"2","3","4","5","C",1,0,"The sum of 2 and 2 is 4","Mathematics"
```

**Response**: 
- Success: Redirect to questions page with count of imported questions
- Failure: Display error message with line numbers and details

**Validation**:
- File must be CSV format
- Required columns must be present
- Question data must be valid
- Correct answer must match question type

**Session Required**: Yes (admin)

---

### Get CSV Template
```
GET /csv-template
```
Downloads a CSV template for bulk import.

**Response**: CSV file download
**Headers**: Content-Type: text/csv

**Template Columns**:
- question_text
- question_type
- option_a, option_b, option_c, option_d
- correct_answer
- marks
- negative_marks
- explanation
- subject

**Session Required**: No (public)

---

## Student Quiz Routes

### Quiz Login Page
```
GET /quiz/<login_id>
```
Student login page for accessing a quiz.

**URL Parameters**:
- `login_id` (string): 8-character quiz identifier

**Response**: HTML login form asking for password
**Session Required**: No

---

### Validate Quiz Password
```
POST /quiz/<login_id>/login
```
Validates quiz password and allows student to proceed.

**URL Parameters**:
- `login_id` (string): Quiz identifier

**Form Parameters**:
- `password` (string): Quiz password

**Response**:
- Success: Redirect to student identification page (302)
- Failure: Redirect to login page with error

**Validation**:
- Quiz must be active or within scheduled time window
- Password must be correct (SHA-256 match)
- Quiz must have associated login_id

**Session Required**: No
**Creates Session**: Yes (student_quiz_session with login_id)

---

### Student Identification
```
GET /quiz/<login_id>/identify
```
Form for student to enter name and registration number.

**URL Parameters**:
- `login_id` (string): Quiz identifier

**Response**: HTML form with name and register_number fields
**Session Required**: Yes (must have completed login)

---

### Start Quiz Attempt
```
POST /quiz/<login_id>/identify
```
Records student identification and creates quiz attempt record.

**URL Parameters**:
- `login_id` (string): Quiz identifier

**Form Parameters**:
- `student_name` (string, required): Student's full name
- `register_number` (string, required): Student's registration number
- `email` (string, optional): Student's email
- `phone` (string, optional): Student's phone number

**Response**: 
- Success: Redirect to quiz attempt page (302)
- Failure: Redirect to identification page with error

**Creates Record**:
- New StudentAttempt record with:
  - status: "IN_PROGRESS"
  - start_time: current timestamp
  - quiz_questions: fetched and randomized if enabled

**Session Required**: Yes (student_quiz_session)

---

### Quiz Attempt Interface
```
GET /quiz/<login_id>/attempt/<attempt_id>
```
Main quiz taking interface with timer, questions, and navigation.

**URL Parameters**:
- `login_id` (string): Quiz identifier
- `attempt_id` (integer): StudentAttempt ID

**Response**: HTML exam interface with:
- Countdown timer (MM:SS format)
- Question navigation panel
- Current question display
- Options/textarea for answer
- Prev/Next buttons
- Auto-save status indicator

**Timer Logic**:
- Starts from quiz duration
- Updates every 1 second
- Auto-submits when reaches 0:00
- Warns at 5 minutes remaining

**Session Required**: Yes (student session must match)

---

### Auto-Save Answer
```
POST /quiz/<login_id>/autosave/<attempt_id>
```
Auto-saves student answer periodically (every 30 seconds).

**URL Parameters**:
- `login_id` (string): Quiz identifier
- `attempt_id` (integer): StudentAttempt ID

**JSON Body**:
```json
{
  "question_id": 5,
  "answer": "A"
}
```

**Response**:
```json
{
  "success": true,
  "saved_at": "2026-04-20T13:55:30"
}
```

**Throttling**: Minimum 1 second between saves to prevent database overload
**Session Required**: Yes

---

### Submit Quiz
```
POST /quiz/<login_id>/submit/<attempt_id>
```
Final submission of quiz. Triggers auto-grading for MCQ/True-False.

**URL Parameters**:
- `login_id` (string): Quiz identifier
- `attempt_id` (integer): StudentAttempt ID

**JSON Body** (optional):
```json
{
  "all_answers": [
    {"question_id": 1, "answer": "B"},
    {"question_id": 2, "answer": "True"},
    {"question_id": 3, "answer": "Long answer text"}
  ]
}
```

**Response**: 
```json
{
  "success": true,
  "attempt_id": 42,
  "redirect_url": "/quiz/vGKFleuu/result/42"
}
```

**Processing**:
1. Records end_time
2. Calculates time_taken_seconds
3. Auto-grades MCQ and True/False questions
4. Updates StudentAttempt with score and pass_fail status
5. Creates StudentAnswer records for all questions

**Score Calculation**:
- For each correct answer: add marks
- For each wrong answer: subtract negative_marks
- Calculate percentage: (score / total_marks) * 100
- Determine pass_fail: score >= pass_marks ? "PASS" : "FAIL"

**Session Required**: Yes

---

### View Quiz Results
```
GET /quiz/<login_id>/result/<attempt_id>
```
Shows quiz results, score, and review of all questions.

**URL Parameters**:
- `login_id` (string): Quiz identifier
- `attempt_id` (integer): StudentAttempt ID

**Response**: HTML results page with:
- Score display (circular graphic)
- Pass/Fail status
- Percentage
- Attempt duration
- Question review with explanations
- Answers marked as correct/incorrect

**Session Required**: Yes (must be the student who took the attempt)

---

## Results & Analytics Routes

### All Results (with Filters)
```
GET /admin/results
```
Displays all quiz results across all quizzes with filtering.

**Response**: HTML table with attempt history
**Query Parameters**:
- `batch` (optional): Filter by batch name
- `subject` (optional): Filter by subject
- `register` (optional): Search by register number
- `from_date` (optional): Filter by start date
- `to_date` (optional): Filter by end date
- `page` (optional): Pagination (default: 1)

**Session Required**: Yes (admin)

---

### Quiz Results
```
GET /admin/results/<quiz_id>
```
Displays results specific to a quiz.

**URL Parameters**:
- `quiz_id` (integer): Quiz ID

**Response**: HTML with:
- Quiz information header
- Results table for all students
- Statistics panel (avg score, pass %, highest, lowest)
- Export and print options

**Session Required**: Yes (admin)

---

### Quiz Statistics
```
GET /admin/results/<quiz_id>/statistics
```
Returns detailed statistics for a quiz.

**URL Parameters**:
- `quiz_id` (integer): Quiz ID

**Response** (JSON):
```json
{
  "quiz_id": 1,
  "total_submissions": 45,
  "avg_score": 3.2,
  "pass_count": 38,
  "fail_count": 7,
  "pass_percentage": 84.4,
  "highest_score": 5.0,
  "lowest_score": 1.0,
  "avg_time_minutes": 22.5,
  "median_score": 3.5,
  "std_deviation": 0.8
}
```

**Session Required**: Yes (admin)

---

### Individual Attempt Details
```
GET /admin/results/attempt/<attempt_id>
```
Shows detailed view of a single student's attempt.

**URL Parameters**:
- `attempt_id` (integer): StudentAttempt ID

**Response**: HTML with:
- Student information
- Score breakdown
- Question-by-question review
- Correct/incorrect indicators
- Marks awarded per question
- Explanations

**Session Required**: Yes (admin)

---

### Export Results to CSV
```
POST /admin/results/<quiz_id>/export-csv
```
Exports quiz results to CSV file.

**URL Parameters**:
- `quiz_id` (integer): Quiz ID

**Response**: CSV file download
**Filename Format**: `quiz_<id>_results_<date>.csv`

**CSV Columns**:
- Student Name
- Register Number
- Score
- Percentage
- Result (PASS/FAIL)
- Time Taken (minutes)
- Submitted Date/Time

**Session Required**: Yes (admin)

---

### Printable Results
```
GET /admin/results/<quiz_id>/print
```
Returns printable version of quiz results.

**URL Parameters**:
- `quiz_id` (integer): Quiz ID

**Response**: HTML optimized for printing
**Print-Friendly**: Basic table without navigation, suitable for A4 paper

**Session Required**: Yes (admin)

---

### Reset Student Attempt
```
POST /admin/results/attempt/<attempt_id>/reset
```
Resets a student's quiz attempt, allowing them to retake it.

**URL Parameters**:
- `attempt_id` (integer): StudentAttempt ID

**Response**:
- Success: Redirect to attempt list (302)
- Failure: Error message

**Actions**:
- Marks original attempt as "RESET"
- Deletes associated StudentAnswer records
- Is only available if quiz is active
- Requires admin ownership verification

**Session Required**: Yes (admin)

---

## Response Status Codes

| Code | Meaning |
|------|---------|
| 200 | OK - Request successful |
| 302 | Redirect - Usually to next page or login |
| 400 | Bad Request - Invalid form data |
| 401 | Unauthorized - Not logged in |
| 403 | Forbidden - No permission or quiz not active |
| 404 | Not Found - Quiz/question doesn't exist |
| 500 | Server Error - Database or logic error |

---

## Error Responses

All error routes return appropriate error pages with messages:

### 404 Page Not Found
- Quiz doesn't exist
- Question doesn't exist
- Attempt doesn't exist

### 403 Forbidden
- Quiz not active during access
- Student attempt time exceeded
- Ownership verification failed

### 400 Bad Request
- Empty required fields
- Invalid question type
- Incorrect CSV format

---

## Session Management

**Admin Session**:
- Key: `admin_id`
- Stores: Admin user ID
- Timeout: 30 minutes
- Cleared on logout

**Student Session**:
- Key: `student_quiz_session`
- Stores: `{login_id, student_name, register_number, attempt_id}`
- Timeout: Quiz duration + 5 minutes
- Auto-cleared after result viewed

---

## Rate Limiting

Auto-save endpoint throttled to prevent excessive database load:
- Minimum 1 second between saves per attempt
- Prevents tab duplication attacks

---

## Security Headers

- X-Content-Type-Options: nosniff
- X-Frame-Options: SAMEORIGIN
- X-XSS-Protection: 1; mode=block
- Secure cookies (HttpOnly, SameSite=Strict)

---

## Pagination

Results endpoints support pagination:
- Default: 20 items per page
- Query parameter: `page`
- Response includes: `total_items`, `total_pages`, `current_page`

---

## Search & Filtering

All list endpoints support:
- Full-text search on primary fields
- Date range filtering
- Multi-select categorical filters
- Sort by multiple columns

---

**Documentation Version**: 1.0  
**Last Updated**: April 2026
