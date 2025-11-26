function updateFileName() {
    const fileInput = document.getElementById('file');
    const fileLabel = document.querySelector('.file-label');

    if (fileInput.files.length > 0) {
        fileLabel.textContent = fileInput.files[0].name;
    } else {
        fileLabel.textContent = 'Upload Chest X-Ray...'; // Совпадает с текстом в HTML
    }
}
