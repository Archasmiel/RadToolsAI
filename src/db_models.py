import os
from datetime import datetime, timedelta

from flask import flash
from flask_login import UserMixin
from wtforms import ValidationError
import uuid

from src.services import db
from src import utility


class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(20), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(60), nullable=False)
    is_admin = db.Column(db.Boolean, default=False)
    is_doctor = db.Column(db.Boolean, default=False)
    specialty = db.Column(db.String(120), nullable=True)
    unique_id = db.Column(db.String(36), unique=True, default=lambda: str(uuid.uuid4()), nullable=False)

    failed_login_attempts = db.Column(db.Integer, default=0)
    login_block_until = db.Column(db.DateTime, nullable=True)

    last_reset_request = db.Column(db.DateTime, nullable=True)
    reset_code = db.Column(db.String(6), nullable=True)
    reset_code_expires = db.Column(db.DateTime, nullable=True)
    reset_code_flag = db.Column(db.Boolean, default=False)
    password_change_flag = db.Column(db.Boolean, default=False)
    failed_reset_attempts = db.Column(db.Integer, default=0)

    def is_login_blocked(self):
        """Проверяет, заблокирован ли вход в аккаунт."""
        return self.login_block_until and utility.gmt_now() < self.login_block_until

    def verify_password(self, password):
        """Проверяет правильность введенного пароля, используя функцию check_password."""
        if self.is_login_blocked():
            return False

        if utility.check_password(self.password, password):
            self.failed_login_attempts = 0  # Сброс счетчика при успешном входе
            db.session.commit()
            return True

        self.failed_login_attempts += 1
        if self.failed_login_attempts >= int(os.getenv('RECAPTCHA_MAX_FAILED_ATTEMPTS')):
            self.login_block_until = (
                    utility.gmt_now() + timedelta(minutes=int(os.getenv('RECAPTCHA_BLOCK_TIME_MINUTES'))))
            # Уведомление через flash вместо отправки на почту
            flash(
                'Your account has been temporarily locked due to multiple failed login attempts. Please try again later.',
                'danger')
        db.session.commit()
        return False

    def clear_reset_code(self):
        self.reset_code = None
        self.reset_code_expires = None
        self.failed_reset_attempts = 0
        self.reset_code_flag = False  # Если вы хотите сбросить и этот флаг

    def request_reset(self):
        """Запрашивает код сброса пароля, если прошло 5 минут с последнего запроса."""
        # Проверяем, прошло ли 5 минут с последнего запроса
        if self.last_reset_request and (utility.gmt_now() - self.last_reset_request).total_seconds() < 300:
            return False  # Код сброса еще действителен

        # Генерация нового кода
        self.reset_code = utility.generate_confirmation_code()
        self.reset_code_expires = utility.gmt_now() + timedelta(minutes=15)
        self.failed_reset_attempts = 0  # Сброс счётчика неудачных попыток
        self.last_reset_request = utility.gmt_now()  # Обновляем время последнего запроса
        db.session.commit()
        utility.send_notification_async(
            subject='Password Reset Code',
            recipient=self.email,
            body=f'Your password reset code is: {self.reset_code}'
        )
        return True

    def verify_reset_code(self, code):
        """Проверяет код сброса пароля и его действительность."""
        if self.failed_reset_attempts >= int(os.getenv('RECAPTCHA_MAX_RESET_ATTEMPTS')):
            # Удаляем код из базы и обнуляем счетчик ошибок
            self.reset_code = None
            self.reset_code_expires = None
            self.failed_reset_attempts = 0  # Обнуляем количество попыток
            db.session.commit()  # Сохраняем изменения в базе данных
            return False  # Прекращаем выполнение метода

        # Проверка кода сброса
        if self.reset_code == code and utility.gmt_now() < self.reset_code_expires:
            # Если код верен, очищаем его и обнуляем счетчик ошибок
            self.reset_code = None
            self.reset_code_expires = None
            self.failed_reset_attempts = 0  # Обнуляем количество попыток
            db.session.commit()  # Сохраняем изменения в базе данных
            return True

        # Если код неверен, увеличиваем счётчик попыток
        self.failed_reset_attempts += 1
        db.session.commit()  # Сохраняем изменения после увеличения счетчика

        return False

    def reset_password(self, new_password):
        # Проверяем, был ли использован код
        if not self.reset_code_flag:
            raise ValidationError("The reset code has already been used or is invalid.")
        # Ваш существующий код для сброса пароля...
        self.reset_code_flag = False  # Удаляем флаг после смены пароля


class ResearchLog(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(20), nullable=False)
    date = db.Column(db.DateTime, default=utility.gmt_now, nullable=False)
    research_name = db.Column(db.String(120), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
