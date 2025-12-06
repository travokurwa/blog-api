import pytest
from datetime import datetime
from models import User, Post

class TestUserModel:
    """Тесты для модели User"""
    
    def test_user_creation(self):
        """Тест создания пользователя"""
        user = User(
            id=1,
            email="test@example.com",
            login="testuser",
            password="hashed_password"
        )
        
        assert user.id == 1
        assert user.email == "test@example.com"
        assert user.login == "testuser"
        assert user.password == "hashed_password"
        assert isinstance(user.createdAt, datetime)
        assert isinstance(user.updatedAt, datetime)
        assert user.favorites == set()
    
    def test_user_to_dict(self):
        """Тест конвертации пользователя в словарь"""
        user = User(
            id=1,
            email="test@example.com",
            login="testuser",
            password="hashed_password"
        )
        
        user_dict = user.to_dict()
        
        assert user_dict["id"] == 1
        assert user_dict["email"] == "test@example.com"
        assert user_dict["login"] == "testuser"
        assert user_dict["password"] == "hashed_password"
        assert "createdAt" in user_dict
        assert "updatedAt" in user_dict
        assert user_dict["favorites"] == []
    
    def test_user_from_dict(self):
        """Тест создания пользователя из словаря"""
        user_data = {
            "id": 1,
            "email": "test@example.com",
            "login": "testuser",
            "password": "hashed_password",
            "createdAt": "2024-01-01T00:00:00",
            "updatedAt": "2024-01-01T00:00:00",
            "favorites": [1, 2, 3]
        }
        
        user = User.from_dict(user_data)
        
        assert user.id == 1
        assert user.email == "test@example.com"
        assert user.login == "testuser"
        assert user.password == "hashed_password"
        assert isinstance(user.createdAt, datetime)
        assert isinstance(user.updatedAt, datetime)
        assert user.favorites == {1, 2, 3}

class TestPostModel:
    """Тесты для модели Post"""
    
    def test_post_creation(self):
        """Тест создания поста"""
        post = Post(
            id=1,
            authorId=1,
            title="Test Post",
            content="Test content"
        )
        
        assert post.id == 1
        assert post.authorId == 1
        assert post.title == "Test Post"
        assert post.content == "Test content"
        assert post.likes == 0
        assert post.liked_by == set()
        assert isinstance(post.createdAt, datetime)
        assert isinstance(post.updatedAt, datetime)
    
    def test_post_to_dict(self):
        """Тест конвертации поста в словарь"""
        post = Post(
            id=1,
            authorId=1,
            title="Test Post",
            content="Test content"
        )
        
        post_dict = post.to_dict()
        
        assert post_dict["id"] == 1
        assert post_dict["authorId"] == 1
        assert post_dict["title"] == "Test Post"
        assert post_dict["content"] == "Test content"
        assert post_dict["likes"] == 0
        assert post_dict["liked_by"] == []
        assert "createdAt" in post_dict
        assert "updatedAt" in post_dict
    
    def test_has_liked(self):
        """Тест проверки лайка"""
        post = Post(
            id=1,
            authorId=1,
            title="Test Post",
            content="Test content"
        )
        
        post.liked_by.add(1)
        post.liked_by.add(2)
        
        assert post.has_liked(1) is True
        assert post.has_liked(2) is True
        assert post.has_liked(3) is False
    
    def test_post_from_dict(self):
        """Тест создания поста из словаря"""
        post_data = {
            "id": 1,
            "authorId": 1,
            "title": "Test Post",
            "content": "Test content",
            "createdAt": "2024-01-01T00:00:00",
            "updatedAt": "2024-01-01T00:00:00",
            "likes": 5,
            "liked_by": [1, 2, 3]
        }
        
        post = Post.from_dict(post_data)
        
        assert post.id == 1
        assert post.authorId == 1
        assert post.title == "Test Post"
        assert post.content == "Test content"
        assert post.likes == 5
        assert post.liked_by == {1, 2, 3}
        assert isinstance(post.createdAt, datetime)
        assert isinstance(post.updatedAt, datetime)