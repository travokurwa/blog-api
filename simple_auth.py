import hashlib
import secrets

def get_password_hash(password: str) -> str:
    """Простое хэширование пароля"""
    salt = "blog_salt_123"  # Простая соль
    return hashlib.sha256((password + salt).encode()).hexdigest()

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Проверка пароля"""
    return get_password_hash(plain_password) == hashed_password