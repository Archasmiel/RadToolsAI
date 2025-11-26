// Показать/скрыть поле Specialty в зависимости от выбора пользователя
function toggleSpecialty(isDoctor) {
    var specialtyGroup = document.getElementById('specialty_group');
    specialtyGroup.style.display = isDoctor ? 'block' : 'none';
    document.getElementById('specialty').required = isDoctor;
}

// Показать/скрыть поле "Other" для специальности
document.getElementById('specialty').addEventListener('change', function () {
    var otherSpecialtyField = document.getElementById('other_specialty');
    if (this.value === 'Other') {
        otherSpecialtyField.style.display = 'block';
        otherSpecialtyField.required = true;
    } else {
        otherSpecialtyField.style.display = 'none';
        otherSpecialtyField.required = false;
    }
});

// Password validation
const passwordField = document.getElementById('password');
const confirmPasswordField = document.getElementById('confirm_password');
const passwordError = document.getElementById('passwordError');
const confirmPasswordError = document.getElementById('confirmPasswordError');

document.getElementById('registerForm').addEventListener('submit', function (event) {
    let valid = true;

    // Password validation rules
    const password = passwordField.value;

    // Check for non-Latin characters
    if (!/^[a-zA-Z0-9!@#$%^&*(),.?":{}|<>]+$/.test(password)) {
        passwordError.textContent = 'Password must contain only Latin letters (a-z, A-Z), digits (0-9), and special characters (!@#$%^&*(),.?":{}|<>).';
        valid = false;
    } else if (password.length < 8) {
        passwordError.textContent = 'Password must be at least 8 characters long.';
        valid = false;
    } else if (!/[A-Z]/.test(password)) {
        passwordError.textContent = 'Password must contain at least one uppercase Latin letter.';
        valid = false;
    } else if (!/\d/.test(password)) {
        passwordError.textContent = 'Password must contain at least one number.';
        valid = false;
    } else if (!/[!@#$%^&*(),.?":{}|<>]/.test(password)) {
        passwordError.textContent = 'Password must contain at least one special character.';
        valid = false;
    } else {
        passwordError.textContent = ''; // Clear the error message
    }

    // Confirm password validation
    if (password !== confirmPasswordField.value) {
        confirmPasswordError.textContent = 'Passwords do not match.';
        valid = false;
    } else {
        confirmPasswordError.textContent = ''; // Clear the error message
    }

    if (!valid) {
        event.preventDefault(); // Prevent form submission if validation fails
    }
});

// Email validation (optional, if you want to validate email on the client side)
const emailField = document.getElementById('email');
const emailError = document.createElement('div');
emailError.className = 'text-danger mt-2';
emailField.parentNode.appendChild(emailError);

emailField.addEventListener('input', function () {
    const emailRegex = /^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$/;
    if (!emailRegex.test(emailField.value)) {
        emailError.textContent = 'Invalid email address. Please use only Latin letters, digits, and valid special characters.';
    } else {
        emailError.textContent = '';
    }
});
