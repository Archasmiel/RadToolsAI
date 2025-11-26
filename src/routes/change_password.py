from flask import request, flash, redirect, url_for, render_template, Flask, make_response
from flask_login import login_required, current_user

from src import utility
from src.services import db


def setup(app: Flask):

    @app.route('/change_password', methods=['GET', 'POST'])
    @login_required
    def change_password():
        if request.method == 'POST':
            current_password = request.form['current_password']
            new_password = request.form['new_password']
            confirm_password = request.form['confirm_password']

            if not utility.check_password(current_user.password, current_password):
                flash('Current password is incorrect', 'danger')
                return redirect(url_for('change_password'))

            if new_password == current_user.password:
                flash('The new password cannot be the same as the old password.', 'danger')
                return redirect(url_for('change_password'))

            if new_password != confirm_password:
                flash('New passwords do not match', 'danger')
                return redirect(url_for('change_password'))

            hashed_password = utility.crypt_password(new_password)
            current_user.password = hashed_password
            db.session.commit()
            flash('Your password has been updated!', 'success')
            return redirect(url_for('cabinet'))

        response = make_response(render_template('change_password.html'))
        response.headers['Cache-Control'] = 'no-store, no-cache, must-revalidate, post-check=0, pre-check=0, max-age=0'
        response.headers['Pragma'] = 'no-cache'
        response.headers['Expires'] = '-1'
        return response
