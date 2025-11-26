import logging
import os
from logging.handlers import RotatingFileHandler


def paths_setup():
    log_dir = os.path.join(os.getcwd(), 'log')
    os.makedirs(log_dir, exist_ok=True)

    admin_log_path = os.path.join(log_dir, 'admin_access.log')
    user_log_path = os.path.join(log_dir, 'user_access.log')
    return admin_log_path, user_log_path


def admin_logger_setup(admin_log_path):
    admin_logger = logging.getLogger('admin_access')
    admin_logger.setLevel(logging.INFO)
    admin_file_handler = RotatingFileHandler(admin_log_path, maxBytes=10000, backupCount=1)
    admin_formatter = logging.Formatter('%(asctime)s %(levelname)s: %(message)s [in %(pathname)s:%(lineno)d]')
    admin_file_handler.setFormatter(admin_formatter)
    admin_logger.addHandler(admin_file_handler)
    return admin_logger


def user_logger_setup(user_log_path):
    user_logger = logging.getLogger('user_access')
    user_logger.setLevel(logging.INFO)
    user_file_handler = RotatingFileHandler(user_log_path, maxBytes=10000, backupCount=1)
    user_formatter = logging.Formatter('%(asctime)s %(levelname)s: %(message)s [in %(pathname)s:%(lineno)d]')
    user_file_handler.setFormatter(user_formatter)
    user_logger.addHandler(user_file_handler)
    return user_logger

