from flask import Flask

from src.services import db, login_manager


def setup(app: Flask):

    @login_manager.user_loader
    def load_user(user_id):
        from src.db_models import User
        return db.session.get(User, int(user_id))
