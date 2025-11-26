from flask import Flask

import src.app_config as app_config
import src.app_security as app_security
from src import user_loader, error_handler
from src.megaroutes import boneage_route, pneumothorax_route
from src.routes import index, check_login, register, confirm_registration, login, logout, cabinet, change_password, \
    reset_password_request, confirm_reset_code, set_new_password, modules, extract_dates_and_gender, admin, \
    edit_user
from src.services import db, migrate, bcrypt, mail, login_manager, csrf, compress


def create_app():
    # Flask app
    app = Flask(__name__)

    # Security
    app_security.security_headers(app)

    # Config
    app_config.env_load()
    app_config.main_config(app)
    app_config.mail_config(app)

    # Services
    db.init_app(app)
    migrate.init_app(app, db)
    bcrypt.init_app(app)
    mail.init_app(app)
    csrf.init_app(app)
    compress.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = 'login'

    # Routes
    routes = [
        user_loader, error_handler,
        index,
        check_login, register, confirm_registration, login, logout,
        cabinet,
        change_password, reset_password_request, confirm_reset_code, set_new_password,
        modules, extract_dates_and_gender, boneage_route, pneumothorax_route,
        admin, edit_user
    ]

    for i in routes:
        i.setup(app)

    return app
