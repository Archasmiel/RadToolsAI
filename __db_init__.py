import uuid

from flask import Flask

import src.app_config
from src.services import db, bcrypt
from src.db_models import User

admin_data = {
    'username': 'admin',
    'email': 'admin@example.com',
    'password': '!!!QQQ111',
    'is_admin': True,  # Добавьте флаг администратора
    'is_doctor': False,  # Установите, если необходимо
    'specialty': None  # Или укажите специальность
}


def crypt_password(password):
    return bcrypt.generate_password_hash(password).decode('utf-8')


def create_admin_user():
    with app.app_context():
        # Поиск пользователя с именем 'admin'
        admin_user = User.query.filter_by(username=admin_data['username']).first()
        if admin_user:
            # Если пользователь найден, обновляем его email, пароль и другие поля
            admin_user.email = admin_data['email']
            admin_user.password = crypt_password(admin_data['password'])  # Хешируем новый пароль
            admin_user.is_admin = admin_data['is_admin']  # Убедитесь, что пользователь остается администратором
            admin_user.is_doctor = admin_data['is_doctor']  # Обновляем флаг
            admin_user.specialty = admin_data['specialty']  # Обновляем специальность
            admin_user.failed_login_attempts = 0  # Сбрасываем счетчик неудачных попыток
            admin_user.login_block_until = None  # Удаляем блокировку, если она есть
            admin_user.unique_id = str(uuid.uuid4())  # Генерируем уникальный идентификатор
            db.session.commit()
            print("Admin user updated successfully.")
        else:
            # Если пользователь не существует, создаем нового администратора
            hashed_password = crypt_password(admin_data['password'])
            admin_user = User(
                username=admin_data['username'],
                email=admin_data['email'],
                password=hashed_password,
                is_admin=admin_data['is_admin'],
                is_doctor=admin_data['is_doctor'],
                specialty=admin_data['specialty'],
                unique_id=str(uuid.uuid4()),  # Генерируем уникальный идентификатор
                failed_login_attempts=0,  # Счетчик неудачных попыток
                login_block_until=None  # Отсутствие блокировки
            )
            db.session.add(admin_user)
            db.session.commit()
            print("Admin user created successfully.")

if __name__ == '__main__':
    app = Flask(__name__)
    src.app_config.load_dotenv()
    src.app_config.main_config(app)
    src.app_config.mail_config(app)
    with app.app_context():
        db.init_app(app)
        db.drop_all()  # Удаляет все таблицы
        db.create_all()  # Создает все таблицы заново
        create_admin_user()  # Создает или обновляет администратора

