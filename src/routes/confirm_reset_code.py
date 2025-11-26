from flask import flash, redirect, url_for, request, render_template, Flask, make_response

from src.db_models import User
from src.services import db


def setup(app: Flask):

    @app.route('/confirm_reset_code/<string:email>', methods=['GET', 'POST'])
    def confirm_reset_code(email):
        user = User.query.filter_by(email=email).first()

        if not is_user_valid(user):
            flash('Please request a new reset code.', 'danger')
            return redirect(url_for('reset_password_request'))

        if request.method == 'POST':
            return handle_reset_code(user)

        return render_reset_code_form()

    def is_user_valid(user):
        return user and user.reset_code_flag

    def handle_reset_code(user):
        entered_code = request.form['reset_code']

        if user.verify_reset_code(entered_code):
            return confirm_reset_code_success(user)
        else:
            return handle_failed_attempts(user)

    def confirm_reset_code_success(user):
        flash('Code confirmed! Please enter your new password.', 'success')
        user.reset_code_flag = False
        user.password_change_flag = True
        db.session.commit()
        return redirect(url_for('set_new_password', email=user.email))

    def handle_failed_attempts(user):
        user.failed_reset_attempts += 1

        if user.failed_reset_attempts >= int(os.getenv('RECAPTCHA_MAX_RESET_ATTEMPTS')):
            reset_user_reset_code(user)
            flash('Too many failed attempts to enter the reset code. Please request a new reset code.', 'danger')
            return redirect(url_for('reset_password_request'))
        else:
            flash('Invalid reset code. Please try again.', 'danger')

    def reset_user_reset_code(user):
        user.reset_code = None
        user.reset_code_expires = None
        user.failed_reset_attempts = 0
        user.reset_code_flag = False
        db.session.commit()

    def render_reset_code_form():
        response = make_response(render_template('confirm_reset_code.html'))
        response.headers['Cache-Control'] = 'no-store, no-cache, must-revalidate, post-check=0, pre-check=0, max-age=0'
        response.headers['Pragma'] = 'no-cache'
        response.headers['Expires'] = '-1'
        return response
