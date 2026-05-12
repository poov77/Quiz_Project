// Quiz Attempt JavaScript - Timer, autosave, navigation, etc.

let currentQuestion = 0;
let timeRemaining = 0;
let attemptId = 0;
let loginId = '';
let timerInterval = null;
let lastSavedTime = Date.now();

document.addEventListener('DOMContentLoaded', function() {
    initializeQuizAttempt();
});

function initializeQuizAttempt() {
    // Get current question
    const firstCard = document.querySelector('.question-card');
    if (firstCard) {
        firstCard.classList.add('active');
    }
    
    // Initialize navigation buttons
    initializeNavigation();
    
    // Get timer value from DOM
    const timerElement = document.querySelector('.timer .time');
    if (timerElement) {
        const timeText = timerElement.textContent;
        const parts = timeText.split(':');
        timeRemaining = parseInt(parts[0]) * 60 + parseInt(parts[1]);
        
        // Start timer
        startTimer();
    }
    
    // Detect tab switch
    detectTabSwitch();
    
    // Get form data from window object if available
    if (window.attemptId !== undefined) {
        attemptId = window.attemptId;
    }
    if (window.loginId !== undefined) {
        loginId = window.loginId;
    }
}

function initializeNavigation() {
    const navButtons = document.querySelectorAll('.nav-btn');
    navButtons.forEach((btn, index) => {
        btn.addEventListener('click', function(e) {
            e.preventDefault();
            showQuestion(index);
        });
    });
}

function showQuestion(index) {
    // Hide all questions
    document.querySelectorAll('.question-card').forEach(card => {
        card.classList.remove('active');
    });
    
    // Show selected question
    const cards = document.querySelectorAll('.question-card');
    if (cards[index]) {
        cards[index].classList.add('active');
        currentQuestion = index;
        
        // Update active nav button
        document.querySelectorAll('.nav-btn').forEach((btn, i) => {
            if (i === index) {
                btn.style.borderColor = '#667eea';
                btn.style.background = '#f0f3ff';
            } else {
                btn.style.borderColor = '#ddd';
                btn.style.background = 'white';
            }
        });
    }
}

function startTimer() {
    timerInterval = setInterval(function() {
        timeRemaining--;
        
        // Update timer display
        const minutes = Math.floor(timeRemaining / 60);
        const seconds = timeRemaining % 60;
        const timerElement = document.querySelector('.timer .time');
        if (timerElement) {
            timerElement.textContent = `${minutes}:${seconds.toString().padStart(2, '0')}`;
        }
        
        // Change color when low on time
        if (timeRemaining <= 60) {
            const timerBox = document.querySelector('.timer');
            if (timerBox) {
                timerBox.style.background = '#ffebee';
                timerBox.style.borderLeftColor = '#dc3545';
            }
        }
        
        // Auto-submit when time is up
        if (timeRemaining <= 0) {
            clearInterval(timerInterval);
            autoSubmitQuiz();
        }
    }, 1000);
}

function autosave(questionId, answer) {
    // Throttle autosave to prevent too many requests
    const now = Date.now();
    if (now - lastSavedTime < 1000) {
        return;
    }
    lastSavedTime = now;
    
    // Get attemptId from DOM if not in window
    if (!attemptId) {
        const dataset = document.querySelector('.attempt-header');
        if (dataset && dataset.dataset.attemptId) {
            attemptId = dataset.dataset.attemptId;
        }
    }
    
    if (!attemptId) {
        console.error('Attempt ID not found');
        return;
    }
    
    // Prepare the request
    const url = `/quiz/${loginId}/autosave/${attemptId}`;
    const payload = {
        question_id: questionId,
        answer: answer
    };
    
    // Send autosave request
    fetch(url, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-Requested-With': 'XMLHttpRequest'
        },
        body: JSON.stringify(payload)
    })
    .then(response => {
        if (!response.ok) {
            console.error('Autosave failed:', response.status);
        }
    })
    .catch(error => console.error('Autosave error:', error));
}

function submitQuiz() {
    if (!attemptId || !loginId) {
        alert('Error: Session information missing');
        return;
    }
    
    if (!confirm('Are you sure you want to submit the quiz? You cannot change your answers after submission.')) {
        return;
    }
    
    // Show loading
    const btn = document.getElementById('submitBtn');
    if (btn) {
        btn.disabled = true;
        btn.textContent = 'Submitting...';
    }
    
    // Submit the quiz
    const url = `/quiz/${loginId}/submit/${attemptId}`;
    fetch(url, {
        method: 'POST',
        headers: {
            'X-Requested-With': 'XMLHttpRequest'
        }
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            window.location.href = data.redirect_url;
        } else {
            alert('Error submitting quiz: ' + (data.error || 'Unknown error'));
            if (btn) {
                btn.disabled = false;
                btn.textContent = 'Submit Quiz';
            }
        }
    })
    .catch(error => {
        console.error('Submit error:', error);
        alert('Error submitting quiz');
        if (btn) {
            btn.disabled = false;
            btn.textContent = 'Submit Quiz';
        }
    });
}

function autoSubmitQuiz() {
    console.log('Auto-submitting quiz due to timeout');
    
    if (!attemptId || !loginId) {
        console.error('Missing session info for auto-submit');
        return;
    }
    
    const url = `/quiz/${loginId}/submit/${attemptId}`;
    fetch(url, {
        method: 'POST',
        headers: {
            'X-Requested-With': 'XMLHttpRequest'
        }
    })
    .then(response => response.json())
    .then(data => {
        if (data.success || data.redirect_url) {
            window.location.href = data.redirect_url || '/quiz/submitted';
        }
    })
    .catch(error => console.error('Auto-submit error:', error));
}

function detectTabSwitch() {
    document.addEventListener('visibilitychange', function() {
        if (document.hidden) {
            // Tab/window lost focus
            showWarning('You switched tabs. Switching tabs during the quiz may be recorded.');
        } else {
            // Tab/window regained focus
            hideWarning();
        }
    });
}

function showWarning(message) {
    let warning = document.getElementById('tabSwitchWarning');
    if (!warning) {
        warning = document.createElement('div');
        warning.id = 'tabSwitchWarning';
        warning.style.cssText = `
            position: fixed;
            top: 0;
            left: 0;
            right: 0;
            background: #ff6b6b;
            color: white;
            padding: 15px;
            text-align: center;
            z-index: 10000;
            font-weight: bold;
        `;
        document.body.appendChild(warning);
    }
    warning.textContent = message;
    warning.style.display = 'block';
}

function hideWarning() {
    const warning = document.getElementById('tabSwitchWarning');
    if (warning) {
        warning.style.display = 'none';
    }
}

// Keyboard navigation
document.addEventListener('keydown', function(e) {
    // Prevent common shortcuts that might leave the page
    if (e.ctrlKey && (e.key === 'q' || e.key === 'w')) {
        e.preventDefault();
        showWarning('You cannot leave the quiz page');
    }
    
    // Arrow keys for navigation (optional)
    if (e.key === 'ArrowLeft' && currentQuestion > 0) {
        showQuestion(currentQuestion - 1);
    } else if (e.key === 'ArrowRight') {
        const cards = document.querySelectorAll('.question-card');
        if (currentQuestion < cards.length - 1) {
            showQuestion(currentQuestion + 1);
        }
    }
});

// Save answers before leaving
window.addEventListener('beforeunload', function(e) {
    // Save all current answers before navigation
    document.querySelectorAll('input[type="radio"]:checked').forEach(input => {
        const questionId = parseInt(input.name.replace('q', ''));
        if (questionId) {
            autosave(questionId, input.value);
        }
    });
});
