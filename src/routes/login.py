import os
from datetime import datetime, timedelta, timezone

import requests
from flask import redirect, url_for, request, flash, render_template, Flask
from flask_login import current_user, login_user

from src import utility
from src.db_models import User
from src.services import user_logger, db


def setup(app: Flask):

    @app.route('/login', methods=['GET', 'POST'])
    def login():
        if current_user.is_authenticated:
            return redirect(url_for('index'))

        if request.method == 'POST':
            return handle_login()

        return render_login_form()

    def handle_login():
        email = request.form['email']
        password = request.form['password']
        user = User.query.filter_by(email=email).first()

        if user:
            if user.is_login_blocked():
                return handle_blocked_user(user)

            if not verify_recaptcha(request.form['g-recaptcha-response']):
                flash('reCAPTCHA verification failed. Please try again.', 'danger')
                return render_login_form()

            if utility.check_password(user.password, password):
                return successful_login(user)

            return handle_failed_login(user, email)

        flash('Login error. Check email and password', 'danger')
        return render_login_form()

    def handle_blocked_user(user):
        block_time_remaining = (user.login_block_until - datetime.now(timezone.utc)).total_seconds() / 60
        flash(f'Too many failed login attempts. Please try again in {int(block_time_remaining)} minutes.', 'danger')
        return redirect(url_for('login'))

    def verify_recaptcha(secret_response):
        response = requests.post(
            url=f"{os.getenv('VERIFY_URL')}?secret={os.getenv('RECAPTCHA_SECRET_KEY')}&response={secret_response}"
        ).json()
        return response.get('success') and response.get('score', 0) >= 0.7

    def successful_login(user):
        login_user(user, remember=True)
        user_logger.info('Successful login by user: %s', user.username)

        # Reset failed attempts and unblock the user
        user.failed_login_attempts = 0
        user.login_block_until = None
        db.session.commit()

        next_page = request.args.get('next')
        return redirect(next_page) if next_page else redirect(url_for('index'))

    def handle_failed_login(user, email):
        user.failed_login_attempts += 1
        user_logger.warning('Failed login attempt with email: %s', email)

        if user.failed_login_attempts >= int(os.getenv('RECAPTCHA_MAX_FAILED_ATTEMPTS')):
            user.login_block_until = (datetime.now(timezone.utc) +
                                      timedelta(minutes=int( os.getenv('RECAPTCHA_BLOCK_TIME_MINUTES') )))
            flash(
                f'Too many failed login attempts. You are blocked for {os.getenv("RECAPTCHA_BLOCK_TIME_MINUTES")} minutes.',
                'danger')
        else:
            flash('Login error. Check email and password', 'danger')

        db.session.commit()
        return render_login_form()

    def render_login_form():
        return render_template('login.html', site_key=os.getenv('RECAPTCHA_SITE_KEY'))