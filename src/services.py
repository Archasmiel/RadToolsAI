import os

from flask_bcrypt import Bcrypt
from flask_compress import Compress
from flask_login import LoginManager
from flask_mail import Mail
from flask_migrate import Migrate
from flask_sqlalchemy import SQLAlchemy
from flask_wtf import CSRFProtect
import matplotlib.pyplot as plotter

from src.app_logging import paths_setup, user_logger_setup, admin_logger_setup

db = SQLAlchemy()
migrate = Migrate()
bcrypt = Bcrypt()
mail = Mail()
csrf = CSRFProtect()
compress = Compress()
login_manager = LoginManager()
login_manager.login_view = 'login'

plt = plotter

admin_log_path, user_log_path = paths_setup()
admin_logger = user_logger_setup(admin_log_path)
user_logger = admin_logger_setup(user_log_path)
