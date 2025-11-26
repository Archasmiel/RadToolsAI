import os
from datetime import timedelta
from dotenv import load_dotenv
from flask import Flask


def env_load():
    load_dotenv()


def main_config(app: Flask):
    app.config['SECRET_KEY'] = os.getenv('FLASK_SECRET_KEY')
    app.config['REMEMBER_COOKIE_DURATION'] = timedelta(weeks=1)
    app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(minutes=15)
    app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('SQLALCHEMY_DATABASE_URI')
    app.config['UPLOAD_FOLDER'] = 'users_folder'
    app.config['ALLOWED_EXTENSIONS'] = {'jpeg', 'jpg', 'png', 'dcm'}
    app.config['MAX_CONTENT_LENGTH'] = 100 * 1024 * 1024  # 100 MB
    app.config['SESSION_COOKIE_SECURE'] = True
    app.config['SESSION_COOKIE_HTTPONLY'] = True
    app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'


def mail_config(app: Flask):
    app.config['MAIL_SERVER'] = os.getenv('MAIL_SERVER')
    app.config['MAIL_PORT'] = int(os.getenv('MAIL_PORT'))
    app.config['MAIL_USE_TLS'] = True if os.getenv('MAIL_USE_TLS') == '1' else False
    app.config['MAIL_USE_SSL'] = True if os.getenv('MAIL_USE_SSL') == '1' else False
    app.config['MAIL_USERNAME'] = os.getenv('MAIL_USERNAME')
    app.config['MAIL_PASSWORD'] = os.getenv('MAIL_PASSWORD')
    app.config['MAIL_DEFAULT_SENDER'] = os.getenv('MAIL_DEFAULT_SENDER')

