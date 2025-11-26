import os
import random
import re
from datetime import datetime, timezone
from functools import wraps
from threading import Thread
from zoneinfo import ZoneInfo

import magic
from PIL import Image
from flask import redirect, url_for, current_app
from flask_login import current_user
from flask_mail import Message
from wtforms import ValidationError

from src.services import bcrypt, mail


def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin:
            return redirect(url_for('index'))
        return f(*args, **kwargs)

    return decorated_function


def gmt_now():
    gmt = timezone.utc
    return datetime.now(gmt)


def gmt_plus_3_now():
    gmt_plus_3 = ZoneInfo("Europe/Kiev")
    return datetime.now(gmt_plus_3)


def crypt_password(password):
    return bcrypt.generate_password_hash(password).decode('utf-8')


def check_password(user_pwd, password):
    return bcrypt.check_password_hash(user_pwd, password)


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in current_app.config['ALLOWED_EXTENSIONS']


def validate_mime_type(file):
    mime = magic.Magic(mime=True)
    mime_type = mime.from_buffer(file.read(1024))  # Чтение первых 1024 байт
    allowed_mime_types = [
        'image/jpeg',
        'image/png',
        'application/dicom',
        'application/octet-stream',
        'application/dicom+zip'
    ]

    # Сброс указателя в начало для последующих операций
    file.seek(0)

    return mime_type in allowed_mime_types


def validate_image_content(file):
    try:
        # Если файл — DICOM
        if file.filename.endswith('.dcm'):
            file.seek(128)  # Перемещаемся к 128 байту, где должна быть сигнатура DICM
            prefix = file.read(4)
            if prefix == b'DICM':
                return True
            else:
                return False

        # Если файл — изображение (JPEG, PNG)
        else:
            img = Image.open(file)
            img.verify()  # Проверка целостности изображения
            # Проверка, что формат изображения находится в разрешенных
            return img.format.lower() in current_app.config['ALLOWED_EXTENSIONS']
    except (IOError, SyntaxError):
        return False
    finally:
        # Восстановление указателя в начало файла для дальнейших операций
        file.seek(0)


def ensure_users_folder_exists():
    users_folder = current_app.config['UPLOAD_FOLDER']
    if not os.path.exists(users_folder):
        os.makedirs(users_folder, exist_ok=True)


def create_user_folder(identifier):
    ensure_users_folder_exists()  # Убедимся, что основная папка существует
    user_folder = os.path.join(current_app.config['UPLOAD_FOLDER'], str(identifier))
    os.makedirs(user_folder, exist_ok=True)
    return user_folder


def create_module_folder(user_folder, module_name):
    module_folder = os.path.join(user_folder, module_name)
    os.makedirs(module_folder, exist_ok=True)
    return module_folder


def create_research_folder(user_folder):
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    research_folder = os.path.join(user_folder, timestamp)
    os.makedirs(research_folder, exist_ok=True)
    return research_folder


def validate_email(email):
    from src.db_models import User
    # Регулярное выражение для проверки формата email
    email_regex = r'^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$'

    # Проверка соответствия email регулярному выражению
    if not re.match(email_regex, email):
        raise ValidationError(
            'Invalid email address. Please use only Latin letters, digits, and valid special characters.')

    # Проверка длины email
    if len(email) > 254:
        raise ValidationError('Email address is too long.')

    # Проверка на уникальность email
    existing_user = User.query.filter_by(email=email).first()
    if existing_user:
        raise ValidationError('Email is already registered. Please use a different email.')


def validate_username(username):
    from src.db_models import User
    # Проверка на запрещенные символы и несколько точек подряд
    if not re.match(r'^[a-zA-Z0-9](?!.*\.\.)[a-zA-Z0-9.]*[a-zA-Z0-9]$', username):
        raise ValidationError(
            "Username can contain only letters (a-z, A-Z), digits (0-9), and dots (.). "
            "No special characters like &, =, +, <, >, _, ', -, multiple dots, "
            "or dots at the start/end are allowed."
        )
    # Проверка на латиницу
    if not all(ord(char) < 128 for char in username):
        raise ValidationError("Username must contain only Latin letters (a-z, A-Z) and digits (0-9).")

    # Проверка длины имени пользователя
    if len(username) > 20:
        raise ValidationError('Username is too long.')

    # Проверка на уникальность имени пользователя
    existing_user = User.query.filter_by(username=username).first()
    if existing_user:
        raise ValidationError('Username is already taken. Please choose a different username.')


def validate_password(password):
    if len(password) < 8:
        raise ValidationError('Password must be at least 8 characters long.')
    if not re.search(r'[A-Z]', password):
        raise ValidationError('Password must contain at least one uppercase letter.')
    if not re.search(r'\d', password):
        raise ValidationError('Password must contain at least one number.')
    if not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
        raise ValidationError('Password must contain at least one special character.')
    if not re.match(r'^[a-zA-Z0-9!@#$%^&*(),.?":{}|<>]+$', password):
        raise ValidationError(
            'Password must contain only Latin letters (a-z, A-Z), digits (0-9), and special characters.')


def generate_confirmation_code(length=6):
    """Генерация случайного кода подтверждения"""
    return ''.join(random.choices('0123456789', k=length))


def send_async_email(func, *args):
    # Обернем выполнение в контекст приложения
    thread = Thread(target=lambda: run_in_app_context(func, *args))
    thread.start()


def run_in_app_context(func, *args):
    # Создаем контекст приложения для потока
    with current_app.app_context():
        func(*args)


def send_email_notification(subject, recipient, body):
    """Отправка уведомления пользователю по электронной почте."""
    msg = Message(
        subject,
        sender=os.getenv('MAIL_DEFAULT_SENDER'),
        recipients=[recipient]
    )
    msg.body = body
    mail.send(msg)


def send_confirmation_email(email, confirmation_code):
    """Отправка email с кодом подтверждения."""
    msg = Message('Confirm your email', sender=os.getenv('MAIL_DEFAULT_SENDER'), recipients=[email])
    msg.body = f'Your confirmation code is: {confirmation_code}'
    mail.send(msg)


def send_reset_email(email, reset_code):
    """Отправка email с кодом сброса пароля."""
    msg = Message(
        'Password Reset Request',
        sender=os.getenv('MAIL_DEFAULT_SENDER'),
        recipients=[email]
    )
    msg.body = (
        f'Your password reset code is: {reset_code}\n\n'
        'If you did not request a password reset, please secure your account by changing your password immediately.'
    )
    mail.send(msg)


def send_notification_async(subject, recipient, body):
    send_async_email(send_email_notification, subject, recipient, body)


def send_confirmation_email_async(email, confirmation_code):
    send_async_email(send_confirmation_email, email, confirmation_code)


def send_reset_email_async(email, reset_code):
    send_async_email(send_reset_email, email, reset_code)

