document.getElementById('file').addEventListener('change', function() {
    const file = this.files[0];
    if (file && file.name.endsWith('.dcm')) {
        const formData = new FormData();
        formData.append('file', file);

        fetch('/extract_dates_and_gender', {
            method: 'POST',
            headers: {
                'X-CSRFToken': csrf_token  // Используем CSRF-токен из глобальной переменной
            },
            body: formData
        })
        .then(response => response.json())
        .then(data => {
            if (data.birth_date && data.scan_date) {
                document.getElementById('birth_date').value = data.birth_date;
                document.getElementById('scan_date').value = data.scan_date;
            }
            if (data.gender) {
                setGender(data.gender);
            }
        })
        .catch(error => console.error('Error:', error));
    }
});

// Function to set the selected gender
function setGender(gender) {
    const femaleInput = document.getElementById('female');
    const maleInput = document.getElementById('male');

    if (gender === 'female') {
        femaleInput.checked = true;
        femaleInput.parentElement.style.backgroundColor = '#ff6b81';
        femaleInput.parentElement.querySelector('.gender-switch-label').style.color = '#fff';
        maleInput.parentElement.style.backgroundColor = '#ddd';
        maleInput.parentElement.querySelector('.gender-switch-label').style.color = '#666';
    } else if (gender === 'male') {
        maleInput.checked = true;
        maleInput.parentElement.style.backgroundColor = '#74b9ff';
        maleInput.parentElement.querySelector('.gender-switch-label').style.color = '#fff';
        femaleInput.parentElement.style.backgroundColor = '#ddd';
        femaleInput.parentElement.querySelector('.gender-switch-label').style.color = '#666';
    }
}

window.onload = function() {
    const gender = "{{ request.form.gender }}";
    setGender(gender);
}

function updateFileName() {
    const fileInput = document.getElementById('file');
    const fileLabel = document.querySelector('.file-label');

    if (fileInput.files.length > 0) {
        fileLabel.textContent = fileInput.files[0].name;
    } else {
        fileLabel.textContent = 'Upload hand X-ray...';
    }
}
