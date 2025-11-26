from datetime import datetime, timedelta, timezone

from flask import render_template, redirect, url_for, flash, request, Blueprint, Flask

from src import utility
from src.services import db
from src.db_models import User


def setup(app: Flask):

    @app.route('/reset_password_request', methods=['GET', 'POST'])
    def reset_password_request():
        if request.method == 'POST':
            return handle_reset_password_request()

        return render_template('reset_password_request.html')

    def handle_reset_password_request():
        email = request.form['email']
        user = User.query.filter_by(email=email).first()

        if user:
            if not can_request_reset(user):
                return redirect(url_for('reset_password_request'))

            update_reset_request(user)
            utility.send_reset_email_async(user.email, user.reset_code)
            flash('A reset code has been sent to your email. Please enter it to reset your password.', 'info')
            return redirect(url_for('confirm_reset_code', email=email))
        else:
            flash('Email address not found.', 'danger')

        return redirect(url_for('reset_password_request'))

    def can_request_reset(user):
        now = datetime.now(timezone.utc)
        if user.last_reset_request:
            elapsed_time = (now - user.last_reset_request).total_seconds()
            if elapsed_time < 300:  # 300 seconds = 5 minutes
                flash('You can only request a password reset once every 5 minutes. Please try again later.', 'danger')
                return False
        return True

    def update_reset_request(user):
        now = datetime.now(timezone.utc)
        user.last_reset_request = now
        user.reset_code = utility.generate_confirmation_code()
        user.reset_code_expires = now + timedelta(minutes=15)
        user.reset_code_flag = True  # Set reset flag
        db.session.commit()  # Save changes to the database
