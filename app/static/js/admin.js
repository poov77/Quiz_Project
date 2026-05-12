// Admin JavaScript - Form validation, modals, interactions

document.addEventListener('DOMContentLoaded', function() {
    // Initialize any admin-specific interactions
    initializeAdminUI();
});

function initializeAdminUI() {
    // Close alerts when X button is clicked
    document.querySelectorAll('.alert .close').forEach(btn => {
        btn.addEventListener('click', function() {
            this.parentElement.style.display = 'none';
        });
    });
    
    // Auto-hide success alerts after 5 seconds
    document.querySelectorAll('.alert-success').forEach(alert => {
        setTimeout(() => {
            alert.style.display = 'none';
        }, 5000);
    });
}

// Question reordering with drag and drop
function initializeQuestionReordering() {
    const questions = document.querySelectorAll('.question-item');
    questions.forEach(item => {
        item.draggable = true;
        item.addEventListener('dragstart', handleDragStart);
        item.addEventListener('dragend', handleDragEnd);
        item.addEventListener('dragover', handleDragOver);
        item.addEventListener('drop', handleDrop);
    });
}

let draggedElement = null;

function handleDragStart(e) {
    draggedElement = this;
    this.style.opacity = '0.5';
}

function handleDragEnd(e) {
    this.style.opacity = '1';
    draggedElement = null;
}

function handleDragOver(e) {
    if (e.preventDefault) {
        e.preventDefault();
    }
    e.dataTransfer.dropEffect = 'move';
    return false;
}

function handleDrop(e) {
    if (e.stopPropagation) {
        e.stopPropagation();
    }
    
    if (draggedElement !== this && draggedElement) {
        const container = this.parentNode;
        const allItems = Array.from(container.querySelectorAll('.question-item'));
        const draggedIndex = allItems.indexOf(draggedElement);
        const targetIndex = allItems.indexOf(this);
        
        if (draggedIndex < targetIndex) {
            this.parentNode.insertBefore(draggedElement, this.nextSibling);
        } else {
            this.parentNode.insertBefore(draggedElement, this);
        }
        
        // Update order display
        updateQuestionOrder();
    }
    return false;
}

function updateQuestionOrder() {
    const items = document.querySelectorAll('.question-item');
    items.forEach((item, index) => {
        item.querySelector('.order-display').textContent = index + 1;
    });
}

// CSV upload preview
function handleCSVUpload(input) {
    if (input.files && input.files[0]) {
        const file = input.files[0];
        const reader = new FileReader();
        
        reader.onload = function(e) {
            const csv = e.target.result;
            const lines = csv.split('\n');
            const preview = document.getElementById('csvPreview');
            
            if (preview) {
                const table = '<table><thead><tr><th>Preview</th></tr></thead><tbody>';
                const tableRows = lines.slice(1, 6).map(line => {
                    return '<tr><td>' + line.split(',')[0] + '</td></tr>';
                }).join('');
                preview.innerHTML = table + tableRows + '</tbody></table>';
            }
        };
        
        reader.readAsText(file);
    }
}

// Form validation
function validateQuizForm() {
    const title = document.getElementById('title').value.trim();
    const subject = document.getElementById('subject').value.trim();
    const batch = document.getElementById('batch_name').value.trim();
    const startDateTime = document.getElementById('start_datetime').value;
    const endDateTime = document.getElementById('end_datetime').value;
    
    if (!title || !subject || !batch) {
        alert('Please fill in all required fields');
        return false;
    }
    
    if (!startDateTime || !endDateTime) {
        alert('Please select start and end dates/times');
        return false;
    }
    
    if (new Date(endDateTime) <= new Date(startDateTime)) {
        alert('End time must be after start time');
        return false;
    }
    
    return true;
}

// Toggle active status
function toggleQuizActive(quizId) {
    fetch(`/admin/quiz/${quizId}/toggle-active`, {
        method: 'POST'
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            // Refresh the page or update UI
            location.reload();
        } else {
            alert('Error updating quiz status');
        }
    })
    .catch(error => console.error('Error:', error));
}

// Delete confirmation
function confirmDelete(message = 'Are you sure?') {
    return confirm(message || 'Are you sure you want to delete this?');
}

// Modal handling
function showModal(modalId) {
    const modal = document.getElementById(modalId);
    if (modal) {
        modal.classList.add('show');
    }
}

function closeModal(modalId) {
    const modal = document.getElementById(modalId);
    if (modal) {
        modal.classList.remove('show');
    }
}

// Close modal when clicking outside
window.addEventListener('click', function(event) {
    if (event.target.classList.contains('modal')) {
        event.target.classList.remove('show');
    }
});

// Export results
function exportResults(quizId) {
    window.location.href = `/admin/results/${quizId}/export-csv`;
}

// Print results
function printResults(quizId) {
    window.location.href = `/admin/results/${quizId}/print`;
}
