from pydantic import BaseModel, EmailStr
from typing import Optional

class UserRegister(BaseModel):
    """Схема для регистрации пользователя."""
    email: EmailStr
    login: str
    password: str

class UserLogin(BaseModel):
    """Схема для входа пользователя."""
    email: EmailStr
    password: str

class Token(BaseModel):
    """Схема для JWT токена."""
    access_token: str
    token_type: str

class TokenData(BaseModel):
    """Схема для данных в токене."""
    email: Optional[str] = None

class UserResponse(BaseModel):
    """Схема для ответа с данными пользователя."""
    id: int
    email: EmailStr
    login: str
    created_at: str

    class Config:
        from_attributes = True