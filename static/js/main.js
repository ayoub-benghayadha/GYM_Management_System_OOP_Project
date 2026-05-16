// Main JavaScript for Gym Management System

document.addEventListener('DOMContentLoaded', function() {
    // Initialize tooltips
    var tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    var tooltipList = tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });

    // Auto-hide alerts after 5 seconds
    const alerts = document.querySelectorAll('.alert');
    alerts.forEach(function(alert) {
        setTimeout(function() {
            const bsAlert = new bootstrap.Alert(alert);
            bsAlert.close();
        }, 5000);
    });

    // Form validation enhancement
    const forms = document.querySelectorAll('form');
    forms.forEach(function(form) {
        form.addEventListener('submit', function(event) {
            if (!form.checkValidity()) {
                event.preventDefault();
                event.stopPropagation();
            }
            form.classList.add('was-validated');
        });
    });

    // Search functionality for tables
    const searchInputs = document.querySelectorAll('.table-search');
    searchInputs.forEach(function(input) {
        input.addEventListener('keyup', function() {
            const filter = input.value.toLowerCase();
            const table = input.closest('.card').querySelector('table tbody');
            const rows = table.querySelectorAll('tr');

            rows.forEach(function(row) {
                const text = row.textContent.toLowerCase();
                row.style.display = text.includes(filter) ? '' : 'none';
            });
        });
    });

    // Confirmation dialogs for delete actions
    const deleteButtons = document.querySelectorAll('.btn-outline-danger');
    deleteButtons.forEach(function(button) {
        button.addEventListener('click', function(event) {
            if (button.querySelector('.fa-trash')) {
                event.preventDefault();
                if (confirm('Are you sure you want to delete this item? This action cannot be undone.')) {
                    // Proceed with deletion
                    console.log('Delete confirmed');
                }
            }
        });
    });

    // Loading states for buttons
    const submitButtons = document.querySelectorAll('button[type="submit"]');
    submitButtons.forEach(function(button) {
        button.addEventListener('click', function(event) {
            const form = button.closest('form');
            if (form && form.checkValidity()) {
                const originalText = button.innerHTML;
                button.innerHTML = '<span class="loading"></span> Processing...';
                button.disabled = true;

                // Re-enable after a short delay (in case of validation errors)
                setTimeout(function() {
                    button.innerHTML = originalText;
                    button.disabled = false;
                }, 5000);
            }
        });
    });
});

// Utility Functions
function formatCurrency(amount) {
    return new Intl.NumberFormat('en-US', {
        style: 'currency',
        currency: 'USD'
    }).format(amount);
}

function formatDate(dateString) {
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', {
        year: 'numeric',
        month: 'short',
        day: 'numeric'
    });
}

function showNotification(message, type = 'info') {
    const alertDiv = document.createElement('div');
    alertDiv.className = `alert alert-${type} alert-dismissible fade show`;
    alertDiv.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;

    const container = document.querySelector('.container');
    container.insertBefore(alertDiv, container.firstChild);

    // Auto-hide after 5 seconds
    setTimeout(function() {
        const bsAlert = new bootstrap.Alert(alertDiv);
        bsAlert.close();
    }, 5000);
}

// API Helper Functions
async function apiRequest(url, options = {}) {
    try {
        const response = await fetch(url, {
            headers: {
                'Content-Type': 'application/json',
                ...options.headers
            },
            ...options
        });

        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }

        return await response.json();
    } catch (error) {
        console.error('API request failed:', error);
        showNotification('An error occurred while processing your request.', 'danger');
        throw error;
    }
}

// Member Management Functions
function viewMember(memberId) {
    apiRequest(`/api/member/${memberId}`)
        .then(data => {
            if (data.error) {
                showNotification('Error loading member details', 'danger');
                return;
            }
            
            displayMemberModal(data);
        })
        .catch(error => {
            console.error('Error:', error);
        });
}

function displayMemberModal(memberData) {
    const modalBody = document.getElementById('memberModalBody');
    if (!modalBody) return;

    modalBody.innerHTML = `
        <div class="row">
            <div class="col-md-6">
                <h6 class="text-primary">Personal Information</h6>
                <table class="table table-sm">
                    <tr><td><strong>Name:</strong></td><td>${memberData.FirstName} ${memberData.LastName}</td></tr>
                    <tr><td><strong>Email:</strong></td><td>${memberData.Email}</td></tr>
                    <tr><td><strong>Phone:</strong></td><td>${memberData.PhoneNumber || 'N/A'}</td></tr>
                    <tr><td><strong>Gender:</strong></td><td>${memberData.Gender}</td></tr>
                    <tr><td><strong>Date of Birth:</strong></td><td>${formatDate(memberData.DateOfBirth)}</td></tr>
                    <tr><td><strong>Join Date:</strong></td><td>${formatDate(memberData.JoinDate)}</td></tr>
                </table>
            </div>
            <div class="col-md-6">
                <h6 class="text-success">Membership Information</h6>
                <table class="table table-sm">
                    <tr><td><strong>Plan:</strong></td><td>${memberData.PlanName || 'No Plan'}</td></tr>
                    <tr><td><strong>Price:</strong></td><td>${memberData.Price ? formatCurrency(memberData.Price) : 'N/A'}</td></tr>
                    <tr><td><strong>Member ID:</strong></td><td>${memberData.MemberID}</td></tr>
                </table>
            </div>
        </div>
    `;
    
    const modal = new bootstrap.Modal(document.getElementById('memberModal'));
    modal.show();
}

// Dashboard Functions
function updateDashboardMetrics() {
    // This function can be called to refresh dashboard data
    // Implementation would depend on specific requirements
    console.log('Updating dashboard metrics...');
}

// Equipment Status Functions
function updateEquipmentStatus(equipmentId, newStatus) {
    // Implementation for updating equipment status
    console.log(`Updating equipment ${equipmentId} to status: ${newStatus}`);
}

// Class Enrollment Functions
function enrollMemberInClass(memberId, classId) {
    // Implementation for enrolling member in class
    console.log(`Enrolling member ${memberId} in class ${classId}`);
}

// Payment Functions
function processPayment(memberId, amount, method) {
    // Implementation for processing payments
    console.log(`Processing payment for member ${memberId}: ${formatCurrency(amount)} via ${method}`);
}

// Attendance Functions
function checkInMember(memberId) {
    // Implementation for member check-in
    console.log(`Checking in member ${memberId}`);
}

function checkOutMember(memberId) {
    // Implementation for member check-out
    console.log(`Checking out member ${memberId}`);
}

// Export functions for use in other scripts
window.GymManagement = {
    viewMember,
    updateDashboardMetrics,
    updateEquipmentStatus,
    enrollMemberInClass,
    processPayment,
    checkInMember,
    checkOutMember,
    showNotification,
    formatCurrency,
    formatDate
};
