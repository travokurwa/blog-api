from pydantic import BaseModel, EmailStr, constr
from typing import Optional
from datetime import datetime

class UserBase(BaseModel):
    email: EmailStr
    login: constr(min_length=3, max_length=50)

class UserCreate(UserBase):
    password: constr(min_length=6)

class UserUpdate(BaseModel):
    email: Optional[EmailStr] = None
    login: Optional[constr(min_length=3, max_length=50)] = None
    password: Optional[constr(min_length=6)] = None

class UserResponse(UserBase):
    id: int
    createdAt: datetime
    updatedAt: datetime
    
    class Config:
        from_attributes = True

class PostBase(BaseModel):
    title: constr(min_length=1, max_length=200)
    content: constr(min_length=1)

class PostCreate(PostBase):
    pass

class PostUpdate(BaseModel):
    title: Optional[constr(min_length=1, max_length=200)] = None
    content: Optional[constr(min_length=1)] = None

class PostResponse(PostBase):
    id: int
    authorId: int
    createdAt: datetime
    updatedAt: datetime
    likes: int
    
    class Config:
        from_attributes = True


