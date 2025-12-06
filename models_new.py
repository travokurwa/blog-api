from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, ForeignKey, Table, func
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime
from sqlalchemy import Table, Column, Integer, ForeignKey
from enum import Enum as PyEnum

Base = declarative_base()

class RoleType(PyEnum):
    USER = "user"
    MODERATOR = "moderator"
    ADMIN = "admin"

# Связь многие-ко-многим для лайки
likes = Table(
    'likes',
    Base.metadata,
    Column('user_id', Integer, ForeignKey('users.id'), primary_key=True),
    Column('post_id', Integer, ForeignKey('posts.id'), primary_key=True),
    Column('created_at', DateTime, default=datetime.utcnow)
)

# Связь многие-ко-многим для избранное
favorites = Table(
    'favorites',
    Base.metadata,
    Column('user_id', Integer, ForeignKey('users.id'), primary_key=True),
    Column('post_id', Integer, ForeignKey('posts.id'), primary_key=True),
    Column('created_at', DateTime, default=datetime.utcnow)
)

class User(Base):
    """Модель пользователя"""
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    login = Column(String(50), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Отношения
    posts = relationship("Post", back_populates="author", cascade="all, delete-orphan")
    liked_posts = relationship("Post", secondary=likes, back_populates="liked_by")
    favorite_posts = relationship("Post", secondary=favorites, back_populates="saved_by")
    comments = relationship("Comment", back_populates="author", cascade="all, delete-orphan")

    # Убрали методы is_admin() и is_moderator() так как нет ролевой системы

    def is_admin(self):
        return self.role == RoleType.ADMIN.value

    def is_moderator(self):
        return self.role in [RoleType.MODERATOR.value, RoleType.ADMIN.value]

class Post(Base):
    """Модель поста"""
    __tablename__ = "posts"

    id = Column(Integer, primary_key=True, index=True)
    author_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    title = Column(String(200), nullable=False)
    content = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Отношения
    author = relationship("User", back_populates="posts")
    liked_by = relationship("User", secondary=likes, back_populates="liked_posts")
    saved_by = relationship("User", secondary=favorites, back_populates="favorite_posts")
    comments = relationship("Comment", back_populates="post", cascade="all, delete-orphan")

    @property
    def likes_count(self):
        return len(self.liked_by) if self.liked_by else 0

    @property
    def comments_count(self):
        return len(self.comments) if self.comments else 0

class Comment(Base):
    """Модель комментария"""
    __tablename__ = "comments"

    id = Column(Integer, primary_key=True, index=True)
    post_id = Column(Integer, ForeignKey("posts.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    content = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Отношения
    post = relationship("Post", back_populates="comments")
    author = relationship("User", back_populates="comments")