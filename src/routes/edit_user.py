from flask import request, flash, redirect, url_for, render_template, Flask
from flask_login import login_required
from wtforms.validators import ValidationError

from src.utility import admin_required
from src import utility
from src.services import db
from src.db_models import User


def setup(app: Flask):

    @app.route('/admin/edit_user/<int:user_id>', methods=['GET', 'POST'])
    @login_required
    @admin_required
    def edit_user(user_id):
        user = User.query.get_or_404(user_id)

        if request.method == 'POST':
            return handle_user_edit(user)

        return render_edit_user_form(user)

    def handle_user_edit(user):
        username = request.form['username']
        email = request.form['email']

        if not is_username_valid(username):
            flash('Username is too long.', 'danger')
            return redirect(url_for('edit_user', user_id=user.id))

        user.username = username

        if email_has_changed(email, user.email):
            return update_user_email(user, email)

        user.is_admin = 'is_admin' in request.form
        db.session.commit()
        flash('User information has been updated!', 'success')
        return redirect(url_for('admin'))

    def is_username_valid(username):
        return len(username) <= 20

    def email_has_changed(new_email, current_email):
        return new_email != current_email

    def update_user_email(user, email):
        try:
            utility.validate_email(email)
            user.email = email
        except ValidationError as e:
            flash(str(e), 'danger')
            return redirect(url_for('edit_user', user_id=user.id))

    def render_edit_user_form(user):
        return render_template('edit_user.html', user=user)
