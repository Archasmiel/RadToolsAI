function onSubmit(token) {
    document.getElementById('g-recaptcha-response').value = token;
    document.querySelector('form').submit();
}

function initializeRecaptcha(siteKey) {
    // Подключаем reCAPTCHA
    const recaptchaScript = document.createElement('script');
    recaptchaScript.src = `https://www.google.com/recaptcha/api.js?render=${siteKey}`;
    document.head.appendChild(recaptchaScript);
}
