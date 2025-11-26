from flask import redirect, url_for, request, session, flash, render_template, Flask, make_response

from src.services import db
from src import utility
from src.db_models import User


def setup(app: Flask):

    @app.route('/confirm_registration', methods=['GET', 'POST'])
    def confirm_registration():
        if not is_confirmation_code_flag_set():
            flash('Please fill out the registration form first to receive a confirmation code.', 'danger')
            return redirect(url_for('register'))

        if request.method == 'POST':
            return handle_confirmation_code()

        return render_confirmation_form()

    def is_confirmation_code_flag_set():
        return session.get('confirmation_code_flag', False)

    def handle_confirmation_code():
        entered_code = request.form['confirmation_code']
        registration_data = session.get('registration_data')
        attempts = session.get('confirmation_code_attempts', 0)

        if is_confirmation_code_valid(entered_code):
            return complete_registration(registration_data)
        else:
            return handle_failed_attempts(attempts)

    def is_confirmation_code_valid(entered_code):
        return entered_code == session.get('confirmation_code')

    def complete_registration(registration_data):
        if registration_data:
            user = create_user_from_registration_data(registration_data)
            db.session.add(user)
            db.session.commit()
            clear_session_data()

            flash('Registration complete! You can now log in.', 'success')
            return redirect(url_for('login'))
        else:
            flash('Session expired. Please register again.', 'danger')
            return redirect(url_for('register'))

    def create_user_from_registration_data(registration_data):
        return User(
            username=registration_data['username'],
            email=registration_data['email'],
            password=registration_data['password'],
            is_doctor=registration_data['is_doctor'],
            specialty=registration_data['specialty']
        )

    def clear_session_data():
        session.pop('registration_data', None)
        session.pop('confirmation_code', None)
        session.pop('confirmation_code_attempts', None)
        session.pop('confirmation_code_flag', None)

    def handle_failed_attempts(attempts):
        attempts += 1
        session['confirmation_code_attempts'] = attempts

        if attempts >= 5:
            clear_session_data()
            flash('Too many failed attempts. Please register again.', 'danger')
            return redirect(url_for('register'))
        else:
            flash('Invalid confirmation code', 'danger')

    def render_confirmation_form():
        response = make_response(render_template('confirm_registration.html'))
        response.headers['Cache-Control'] = 'no-store, no-cache, must-revalidate, post-check=0, pre-check=0, max-age=0'
        response.headers['Pragma'] = 'no-cache'
        response.headers['Expires'] = '-1'
        return response
