from simple_auth import get_password_hash, verify_password
from sqlalchemy.orm import Session
from database_new import get_db
from models_new import User

def get_user_by_email(db: Session, email: str):
    """Находит пользователя по email."""
    return db.query(User).filter(User.email == email).first()

def authenticate_user(db: Session, email: str, password: str):
    """Аутентифицирует пользователя по email и паролю."""
    user = get_user_by_email(db, email)
    if not user:
        return None
    if not verify_password(password, user.password_hash):
        return None
    return user