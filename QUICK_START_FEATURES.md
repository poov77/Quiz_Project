# 📚 QUICK START GUIDE - NEW FEATURES

## How to Access the New Features

1. **Log in as Admin**: http://localhost:5000/admin/login
   - Username: `admin`
   - Password: `admin123`

2. **Create or Edit a Quiz**
   - Go to Quizzes → Create Quiz (or edit existing)
   - Click "Manage Questions" button

3. **You'll see 4 tabs** at the top:
   - From Question Bank
   - Type Question
   - Import from Documents  
   - Import from CSV

---

## 🎯 FEATURE 1: Type Question Directly

### Step-by-Step:

**Step 1**: Click the **"Type Question"** tab

**Step 2**: Fill in the form
```
Subject: Mathematics
Question Type: (select MCQ, True/False, or Short Answer)
Question Text: What is the derivative of x²?
```

**Step 3**: Choose Question Type and fill appropriate fields

### Example 1: MCQ Question
```
Subject: Mathematics
Question Type: MCQ

Question: What is 15 × 12?
Options:
  A) 150
  B) 180
  C) 200
  D) 220

Correct Answer: B
Marks: 1
Negative Marks: 0
Explanation: 15 × 12 = 180 (multiplication of 15 by 12)

→ Click "Create & Add to Quiz"
✓ Question instantly added!
```

### Example 2: True/False Question
```
Subject: Science
Question Type: True/False

Question: The Earth revolves around the Sun.
Correct Answer: True
Marks: 1
Negative Marks: 0.25

→ Click "Create & Add to Quiz"
✓ Question instantly added!
```

### Example 3: Short Answer Question
```
Subject: English Literature
Question Type: Short Answer

Question: Write a brief summary of Shakespeare's Hamlet.
Correct Answer: [Leave as placeholder - manual grading]
Marks: 5
Negative Marks: 0

→ Click "Create & Add to Quiz"
✓ Question instantly added (manual grading needed)!
```

### Key Features:
- ✓ Form updates dynamically based on question type
- ✓ Options only show for MCQ type
- ✓ Can configure marks per question
- ✓ Add explanation/solution
- ✓ Question added to quiz immediately

---

## 📄 FEATURE 2: Import from PDF/DOC Documents

### Supported Formats:
- 📕 **.pdf** - PDF documents (all versions)
- 📗 **.docx** - Modern Microsoft Word
- 📘 **.doc** - Legacy Microsoft Word

### Step-by-Step:

**Step 1**: Click **"Import from Documents"** tab

**Step 2**: Upload your document
```
Click "Choose File"
Select your PDF, DOCX, or DOC file
```

**Step 3**: Set subject for questions
```
Subject: Biology
(All extracted questions will be tagged with this subject)
```

**Step 4**: Click "Upload & Extract"
- System reads the document
- Extracts all text
- Shows preview screen

**Step 5**: Review extracted questions
- Each question shown in a card
- Click "Show Full" to see complete text
- Edit any question text if needed
- Delete unwanted questions (click X)

**Step 6**: Add to quiz
- Option 1: Click "Add to Quiz" on individual question
- Option 2: Click "Add All as Short Answer" at top

### Example: Importing from PDF
```
Original PDF content:
─────────────────────────────
1. What is photosynthesis?
2. Name the 7 continents.
3. Write an essay on climate change.
4. How many bones does human have?
─────────────────────────────

After extraction:
✓ Q1: What is photosynthesis?
✓ Q2: Name the 7 continents.
✓ Q3: Write an essay on climate change.
✓ Q4: How many bones does human have?

Options in preview:
- Delete unwanted questions
- Edit text if needed
- Add all or individually
```

### Document Format Best Practices:
```
Good Format (one question per line/paragraph):
─────────────────────────────
What is the capital of France?

What is the largest planet in our solar system?

Define photosynthesis in 50 words.
─────────────────────────────

Also Supported (with options):
─────────────────────────────
Question 1: What is 5 + 5?
A) 8
B) 10
C) 12
D) 15
Answer: B

Question 2: The Earth is flat.
True / False
Answer: False
─────────────────────────────
```

### Key Features:
- ✓ Automatic text extraction
- ✓ Preview before saving
- ✓ Edit individual questions
- ✓ Delete questions
- ✓ Batch add to quiz
- ✓ Shows question count

---

## 📊 FEATURE 3: Import from CSV (Enhanced)

### File Format:
```
question_text | question_type | option_a | option_b | option_c | option_d | correct_answer | marks | negative_marks | explanation | subject
```

### Step-by-Step:

**Step 1**: Click **"Import from CSV"** tab

**Step 2**: Download template
- Click "Download CSV Template"
- Opens in your default spreadsheet app

**Step 3**: Fill in your questions
```
Example:
─────────────────────────────
What is 2+2? | MCQ | 3 | 4 | 5 | 6 | B | 1 | 0 | 2+2 equals 4 | Mathematics
True or False: Sky is blue | TRUE_FALSE | | | | | TRUE | 1 | 0.5 | Sky appears blue | Science
─────────────────────────────
```

**Step 4**: Save as CSV

**Step 5**: Upload CSV file via "Import from CSV" tab

**Step 6**: Questions imported
- ✓ All questions added to question bank
- ✓ Automatically linked to quiz
- ✓ Shows count of imported questions

### CSV Template Format:
```
question_text,question_type,option_a,option_b,option_c,option_d,correct_answer,marks,negative_marks,explanation,subject
"What is the capital of India?",MCQ,"Delhi","Mumbai","Bangalore","Chennai","A",1,0,"New Delhi is the capital","Geography"
"Python is a programming language",TRUE_FALSE,"","","","","TRUE",1,0.5,"Python is indeed a programming language","Computer Science"
"Explain Newton's First Law",SHORT_ANSWER,"","","","","","3,0,"","Physics"
```

### Key Features:
- ✓ Bulk import (unlimited questions)
- ✓ Template download for reference
- ✓ All 3 question types supported
- ✓ Marks configuration per question
- ✓ Explanations included

---

## 🔄 FEATURE 4: From Question Bank (Simple)

### Step-by-Step:

**Step 1**: Click **"From Question Bank"** tab

**Step 2**: Select question from dropdown
```
Dropdown shows:
- What is the capital of France?
- What is 2+2?
- Name the continents.
...etc
```

**Step 3**: Click "Add to Quiz"
- ✓ Question instantly added
- ✓ Maintains order

### When to Use:
- Reusing questions from previous quizzes
- Building quizzes from existing libraries
- Quick question re-ordering

---

## 💡 Tips & Tricks

### Tip 1: Quick MCQ Creation
- Use "Type Question" tab
- Fill all fields
- Click "Create & Add" for instant MCQ
- Marks auto-calculate total quiz mark

### Tip 2: Digitize Old Exams
- Use "Import Documents" tab
- Upload scanned/PDF exam paper
- System extracts all questions
- Edit as needed
- Add in 1 click

### Tip 3: Bulk Population
- Prepare CSV with 100+ questions
- Upload once
- System creates all
- Save tons of time

### Tip 4: Mix & Match
- Use all 4 methods in one quiz
- Add some by typing
- Import some from documents
- Reuse others from question bank
- Perfect flexibility

### Tip 5: Quality Control
- Always preview before adding bulk
- Edit extracted questions if needed
- Delete irrelevant questions
- Check marks configuration

---

## ⚡ Workflow Scenarios

### Scenario 1: Creating a New Quiz in 5 Minutes
```
Time: 5 minutes | Questions: 10

Step 1 (1 min): Type 3-4 quick MCQs directly
Step 2 (2 min): Upload PDF with remaining 6-7 questions
Step 3 (1 min): Review and add all
Step 4 (1 min): Configure marks and times

✓ Quiz ready!
```

### Scenario 2: Reusing Previous Exam
```
Time: 10 minutes | Questions: 50

Step 1 (5 min): Upload previous year exam PDF
Step 2 (3 min): Review extracted questions
Step 3 (2 min): Click "Add All"

✓ 50 questions added instantly!
```

### Scenario 3: Building from Scratch
```
Time: 30 minutes | Questions: 20

Step 1 (10 min): Use "Type Question" for 10 MCQs
Step 2 (10 min): Use "Import Documents" for 6 T/F questions
Step 3 (5 min): Select 4 reusable short answers from bank
Step 4 (5 min): Review and finalize

✓ Quiz complete!
```

---

## 🛠️ Troubleshooting

### Issue: PDF won't upload
**Solution**: 
- ✓ Check file size (max 10MB)
- ✓ Ensure file is .pdf not .PDF or other
- ✓ Try opening PDF in reader first (check if readable)

### Issue: Document extract empty
**Solution**:
- ✓ PDF might be image-based (scan)
- ✓ Try exporting from Word to PDF
- ✓ Use "Type Question" instead for manual entry

### Issue: Extracted questions missing content
**Solution**:
- ✓ Click "Show Full" to see complete text
- ✓ Click "Edit" to fix extracted text
- ✓ Delete and re-upload if severely damaged

### Issue: CSV import failed
**Solution**:
- ✓ Download template to check exact format
- ✓ Ensure commas are proper delimiters (not in text)
- ✓ Check question_type is exactly: MCQ, TRUE_FALSE, or SHORT_ANSWER

### Issue: Questions not appearing after add
**Solution**:
- ✓ Refresh page (F5)
- ✓ Check browser console for errors
- ✓ Try adding 1 question manually first

---

## ✅ Best Practices

### ✓ DO:
- Use "Type Question" for quick creation
- Use "Import Documents" for bulk digitization
- Use "CSV" for large pre-existing databases
- Review before bulk adding
- Set marks per question type
- Add explanations for learning

### ✗ DON'T:
- Leave questions without marks configured
- Add duplicate questions
- Forget to set correct answers
- Upload corrupted files
- Add 1000+ questions at once (system slow)

---

## 📞 Quick Reference

| Need To... | Use This | Time |
|-----------|----------|------|
| Add 1 MCQ | Type Question | 30 sec |
| Add 10 questions | Import Documents | 1 min |
| Add 100 questions | import CSV | 1 min |
| Reuse question | From Question Bank | 10 sec |
| Fix extracted text | Preview Screen | 1 min |

---

## 🎓 Next Steps

1. **Try typing a question** - Easiest way to start
2. **Import a test document** - See how extraction works
3. **Review and edit** - Understand the preview flow
4. **Add to quiz** - Complete your first question set
5. **Test student access** - Launch quiz and check

---

**Ready to use? Start here**: http://localhost:5000/admin/quiz/1/questions

**Need help?** Check inline help text on each tab.

**Found a bug?** Check terminal logs for error messages.

---

**Version**: 2.0 (Enhanced)  
**Last Updated**: April 2026  
**Status**: ✅ READY TO USE
