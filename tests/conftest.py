import pytest
import sys
import os
from unittest.mock import Mock, AsyncMock, patch
from fastapi.testclient import TestClient
import tempfile
import json
from datetime import datetime

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from main import app
from database import Database, db
from models import User, Post

@pytest.fixture
def test_db():
    """Фикстура для тестовой базы данных"""
    with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
        temp_file = f.name

    test_db_instance = Database(temp_file)
    

    original_db = db
    import crud
    crud.db = test_db_instance
    
    yield test_db_instance
    
    crud.db = original_db
   
    try:
        os.unlink(temp_file)
    except:
        pass

@pytest.fixture
def sample_user(test_db):
    """Фикстура для тестового пользователя"""
    from crud import UserCRUD
    from schemas import UserCreate
    
    user_data = UserCreate(
        email="test@example.com",
        login="testuser",
        password="password123"
    )
    return UserCRUD.create_user(user_data)

@pytest.fixture
def sample_post(test_db, sample_user):
    """Фикстура для тестового поста"""
    from crud import PostCRUD
    from schemas import PostCreate
    
    post_data = PostCreate(
        title="Test Post",
        content="This is a test post content"
    )
    return PostCRUD.create_post(sample_user.id, post_data)

@pytest.fixture
def client():
    """Фикстура для тестового клиента FastAPI"""
    return TestClient(app)

@pytest.fixture
def authenticated_client(client, sample_user):
    """Фикстура для авторизованного клиента"""

    from main import user_sessions
    import secrets
    
    session_id = secrets.token_urlsafe(32)
    user_sessions[session_id] = sample_user.id
    
    client.cookies.set("session_id", session_id)
    
    return client