from flask import redirect, url_for, Flask
from werkzeug.exceptions import Forbidden


def setup(app: Flask):

    @app.errorhandler(Forbidden)
    def handle_csrf_error(e):
        return redirect(url_for('index'))