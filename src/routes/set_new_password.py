from flask import request, redirect, url_for, flash, render_template, Flask, make_response
from wtforms.validators import ValidationError

from src import utility
from src.db_models import User
from src.services import db


def setup(app: Flask):

    @app.route('/set_new_password/<string:email>', methods=['GET', 'POST'])
    def set_new_password(email):
        user = User.query.filter_by(email=email).first()

        if not user or not user.password_change_flag:
            flash('Please request a new reset code to change your password.', 'danger')
            return redirect(url_for('reset_password_request'))

        if request.method == 'POST':
            return handle_set_new_password(user, email)

        return render_set_new_password_page()

    def handle_set_new_password(user, email):
        new_password = request.form['password']
        confirm_password = request.form['confirm_password']

        validation_error = validate_new_password(new_password, confirm_password, user)
        if validation_error:
            flash(validation_error, 'danger')
            return redirect(url_for('set_new_password', email=email))

        update_user_password(user, new_password)
        flash('Your password has been updated!', 'success')
        return redirect(url_for('login'))

    def validate_new_password(new_password, confirm_password, user):
        try:
            utility.validate_password(new_password)
        except ValidationError as e:
            return str(e)

        if new_password != confirm_password:
            return 'Passwords do not match.'

        if utility.check_password(user.password, new_password):
            return 'New password cannot be the same as the current password.'

        return None

    def update_user_password(user, new_password):
        user.failed_login_attempts = 0  # Reset failed login attempts
        user.login_block_until = None  # Reset block time
        user.password = utility.crypt_password(new_password)
        user.password_change_flag = False
        db.session.commit()

    def render_set_new_password_page():
        response = make_response(render_template('set_new_password.html'))
        response.headers['Cache-Control'] = 'no-store, no-cache, must-revalidate, post-check=0, pre-check=0, max-age=0'
        response.headers['Pragma'] = 'no-cache'
        response.headers['Expires'] = '-1'
        return response
