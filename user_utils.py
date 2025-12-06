from auth import get_password_hash, verify_password

def set_user_password(user, password: str):
    """Устанавливает хэшированный пароль для пользователя."""
    user.password_hash = get_password_hash(password)

def check_user_password(user, password: str) -> bool:
    """Проверяет пароль пользователя."""
    return verify_password(password, user.password_hash)