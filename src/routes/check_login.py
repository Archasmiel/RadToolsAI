from flask import session, redirect, url_for, Flask


def setup(app: Flask):

    @app.route('/check_login')
    def check_login():
        if 'user_id' in session:  # Проверка, если пользователь залогинен
            return redirect(url_for('modules'))
        else:
            return redirect(url_for('login'))
