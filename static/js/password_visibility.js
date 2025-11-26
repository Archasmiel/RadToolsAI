function togglePasswordVisibility(passwordFieldId, toggleButtonId) {
    const passwordField = document.getElementById(passwordFieldId);
    const toggleButton = document.getElementById(toggleButtonId);
    if (passwordField && toggleButton) {
        const icon = toggleButton.querySelector('i');
        const type = passwordField.getAttribute('type') === 'password' ? 'text' : 'password';
        passwordField.setAttribute('type', type);

        // Очистка всех классов и установка правильного класса
        icon.classList.remove('fa-eye', 'fa-eye-slash');
        if (type === 'password') {
            icon.classList.add('fa-eye');
        } else {
            icon.classList.add('fa-eye-slash');
        }

        toggleButton.classList.toggle('active'); // Добавляем класс active при изменении видимости
    }
}

// Инициализация обработчиков
document.addEventListener('DOMContentLoaded', function() {
    const togglePasswordButton = document.getElementById('togglePassword');
    const toggleConfirmPasswordButton = document.getElementById('toggleConfirmPassword');
    const toggleCurrentPasswordButton = document.getElementById('toggleCurrentPassword');
    const toggleNewPasswordButton = document.getElementById('toggleNewPassword');

    if (togglePasswordButton) {
        togglePasswordButton.addEventListener('click', function () {
            togglePasswordVisibility('password', 'togglePassword');
        });
    }

    if (toggleConfirmPasswordButton) {
        toggleConfirmPasswordButton.addEventListener('click', function () {
            togglePasswordVisibility('confirm_password', 'toggleConfirmPassword');
        });
    }

    if (toggleCurrentPasswordButton) {
        toggleCurrentPasswordButton.addEventListener('click', function () {
            togglePasswordVisibility('current_password', 'toggleCurrentPassword');
        });
    }

    if (toggleNewPasswordButton) {
        toggleNewPasswordButton.addEventListener('click', function () {
            togglePasswordVisibility('new_password', 'toggleNewPassword');
        });
    }
});
