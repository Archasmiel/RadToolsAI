from flask import render_template, Flask
from flask_login import login_required, current_user


def setup(app: Flask):

    @app.route('/cabinet')
    @login_required
    def cabinet():
        return render_template('cabinet.html', user=current_user)
