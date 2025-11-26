from flask import render_template, Flask


def setup(app: Flask):

    @app.route('/')
    def index():
        return render_template('home.html')
