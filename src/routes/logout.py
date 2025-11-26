from flask import redirect, url_for, Flask, session
from flask_login import logout_user


def setup(app: Flask):

    @app.route('/logout')
    def logout():
        logout_user()
        resp = redirect(url_for('index'))
        resp.delete_cookie('remember_token')
        session.clear()
        return resp
