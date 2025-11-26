from flask import redirect, url_for, request, session, flash, render_template, Flask
from flask_login import current_user
from wtforms.validators import ValidationError

from src import utility


def setup(app: Flask):

    @app.route('/register', methods=['GET', 'POST'])
    def register():
        if current_user.is_authenticated:
            return redirect(url_for('index'))

        if request.method == 'POST':
            return handle_registration()

        return render_template('register.html')

    def handle_registration():
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        confirm_password = request.form['confirm_password']
        is_doctor = request.form['is_doctor'] == 'yes'
        specialty = request.form.get('specialty', None) if is_doctor else None
        other_specialty = request.form.get('other_specialty',
                                           '').strip() if is_doctor and specialty == 'Other' else None

        validation_error = validate_registration_data(username, email, password, confirm_password, other_specialty)
        if validation_error:
            flash(validation_error, 'danger')
            return redirect(url_for('register'))

        confirmation_code = utility.generate_confirmation_code()
        save_registration_data_to_session(username, email, password, is_doctor, specialty, confirmation_code)

        utility.send_confirmation_email(email, confirmation_code)
        flash('A confirmation code has been sent to your email. Please enter it to complete registration.', 'info')
        return redirect(url_for('confirm_registration'))

    def validate_registration_data(username, email, password, confirm_password, other_specialty):
        try:
            utility.validate_username(username)  # Check username for uniqueness
            utility.validate_email(email)  # Check email for uniqueness
            utility.validate_password(password)
        except ValidationError as e:
            return str(e)

        if password != confirm_password:
            return 'Passwords do not match.'

        return None

    def save_registration_data_to_session(username, email, password, is_doctor, specialty, confirmation_code):
        session.permanent = True
        session['registration_data'] = {
            'username': username,
            'email': email,
            'password': utility.crypt_password(password),
            'is_doctor': is_doctor,
            'specialty': specialty if specialty != 'Other' else None
        }
        session['confirmation_code'] = confirmation_code
        session['confirmation_code_attempts'] = 0  # Counter for attempts
        session['confirmation_code_flag'] = True  # Flag for confirmation code

