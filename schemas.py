from pydantic import BaseModel, EmailStr, constr
from typing import Optional, List, Any
from datetime import datetime
from enum import Enum

class OrderByEnum(str, Enum):
    created_at_asc = "created_at_asc"
    created_at_desc = "created_at_desc"
    title_asc = "title_asc"
    title_desc = "title_desc"
    likes_asc = "likes_asc"
    likes_desc = "likes_desc"

class RoleEnum(str, Enum):
    user = "user"
    moderator = "moderator"
    admin = "admin"

class UserBase(BaseModel):
    email: EmailStr
    login: constr(min_length=3, max_length=50)

class UserCreate(UserBase):
    password: constr(min_length=6)

class UserUpdate(BaseModel):
    email: Optional[EmailStr] = None
    login: Optional[constr(min_length=3, max_length=50)] = None
    password: Optional[constr(min_length=6)] = None
    role: Optional[RoleEnum] = None

class UserResponse(UserBase):
    id: int
    role: str
    is_active: bool
    created_at: datetime
    updated_at: datetime
    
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
    author_id: int
    author_login: str
    likes_count: int
    comments_count: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

class CommentBase(BaseModel):
    content: constr(min_length=1, max_length=1000)

class CommentCreate(CommentBase):
    pass

class CommentResponse(CommentBase):
    id: int
    post_id: int
    user_id: int
    author_login: str
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

class PaginationParams(BaseModel):
    page: int = 1
    per_page: int = 10

class PostFilter(PaginationParams):
    author_id: Optional[int] = None
    search: Optional[str] = None
    order_by: OrderByEnum = OrderByEnum.created_at_desc

class UserFilter(PaginationParams):
    search: Optional[str] = None

class PaginatedResponse(BaseModel):
    items: List[Any]
    total: int
    page: int
    per_page: int
    total_pages: int

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    email: Optional[str] = None

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserRegister(UserBase):
    password: constr(min_length=6)

class StatsResponse(BaseModel):
    total_users: int
    total_posts: int
    total_comments: int
    total_likes: int