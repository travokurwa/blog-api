import pytest
from fastapi.testclient import TestClient
import json

class TestMainAPI:
    """Тесты для API эндпоинтов"""
    
    def test_home_page(self, client):
        """Тест главной страницы"""
        response = client.get("/")
        
        assert response.status_code == 200
        assert "БлогПлатформа" in response.text
        assert "Посты" in response.text
    
    def test_register_page(self, client):
        """Тест страницы регистрации"""
        response = client.get("/register")
        
        assert response.status_code == 200
        assert "Регистрация" in response.text
        assert "email" in response.text
    
    def test_register_success(self, client):
        """Успешная регистрация"""
        response = client.post("/register", data={
            "email": "newuser@example.com",
            "login": "newuser",
            "password": "password123"
        })
        
        # Должен быть редирект на главную
        assert response.status_code == 303
        assert response.headers["location"] == "/"
    
    def test_register_short_password(self, client):
        """Регистрация с коротким паролем"""
        response = client.post("/register", data={
            "email": "user@example.com",
            "login": "user",
            "password": "12"  # Слишком короткий
        })
        
        assert response.status_code == 200
        assert "Пароль должен быть не менее 3 символов" in response.text
    
    def test_login_page(self, client):
        """Тест страницы логина"""
        response = client.get("/login")
        
        assert response.status_code == 200
        assert "Вход" in response.text
        assert "password" in response.text
    
    def test_login_success(self, client, sample_user):
        """Успешный логин"""
        response = client.post("/login", data={
            "email": "test@example.com",
            "password": "password123"
        })
        
        assert response.status_code == 303
        assert response.headers["location"] == "/"
    
    def test_login_wrong_password(self, client, sample_user):
        """Логин с неправильным паролем"""
        response = client.post("/login", data={
            "email": "test@example.com",
            "password": "wrongpassword"
        })
        
        assert response.status_code == 200
        assert "Неверный пароль" in response.text
    
    def test_create_post_page_authenticated(self, authenticated_client):
        """Страница создания поста для авторизованного пользователя"""
        response = authenticated_client.get("/posts/create")
        
        assert response.status_code == 200
        assert "Новый пост" in response.text
        assert "title" in response.text
    
    def test_create_post_page_unauthenticated(self, client):
        """Страница создания поста для неавторизованного пользователя"""
        response = client.get("/posts/create")
        
        # Должен быть редирект на логин
        assert response.status_code == 303
        assert "/login" in response.headers["location"]
    
    def test_create_post_success(self, authenticated_client, sample_user):
        """Успешное создание поста"""
        response = authenticated_client.post("/posts/create", data={
            "title": "API Test Post",
            "content": "Content from API test"
        })
        
        # Должен быть редирект на страницу поста
        assert response.status_code == 303
        assert "/posts/" in response.headers["location"]
    
    def test_view_post(self, client, sample_post):
        """Просмотр поста"""
        response = client.get(f"/posts/{sample_post.id}")
        
        assert response.status_code == 200
        assert sample_post.title in response.text
        assert sample_post.content in response.text
    
    def test_view_nonexistent_post(self, client):
        """Просмотр несуществующего поста"""
        response = client.get("/posts/999")
        
        assert response.status_code == 200
        assert "Пост не найден" in response.text
    
    def test_like_post_authenticated(self, authenticated_client, sample_post):
        """Лайк поста авторизованным пользователем"""
        response = authenticated_client.post(f"/posts/{sample_post.id}/like")
        
        assert response.status_code == 303
    
    def test_like_post_unauthenticated(self, client, sample_post):
        """Лайк поста неавторизованным пользователем"""
        response = client.post(f"/posts/{sample_post.id}/like")
        
        # Должен быть редирект на логин
        assert response.status_code == 303
        assert "/login" in response.headers["location"]
    
    def test_profile_page_authenticated(self, authenticated_client, sample_user):
        """Страница профиля для авторизованного пользователя"""
        response = authenticated_client.get("/profile")
        
        assert response.status_code == 200
        assert sample_user.login in response.text
        assert "Профиль" in response.text
    
    def test_profile_page_unauthenticated(self, client):
        """Страница профиля для неавторизованного пользователя"""
        response = client.get("/profile")
        
        assert response.status_code == 303
        assert "/login" in response.headers["location"]
    
    def test_favorites_page_authenticated(self, authenticated_client, sample_user):
        """Страница избранного для авторизованного пользователя"""
        response = authenticated_client.get("/favorites")
        
        assert response.status_code == 200
        assert "Избранное" in response.text
    
    def test_favorites_page_unauthenticated(self, client):
        """Страница избранного для неавторизованного пользователя"""
        response = client.get("/favorites")
        
        assert response.status_code == 303
        assert "/login" in response.headers["location"]
    
    def test_search_page(self, client):
        """Страница поиска"""
        response = client.get("/search")
        
        assert response.status_code == 200
        assert "Поиск" in response.text
    
    def test_search_results(self, client, sample_post):
        """Результаты поиска"""
        response = client.get(f"/search/results?q={sample_post.title}")
        
        assert response.status_code == 200
        assert sample_post.title in response.text
    
    def test_logout(self, authenticated_client):
        """Выход из системы"""
        response = authenticated_client.get("/logout")
        
        assert response.status_code == 303
        assert response.headers["location"] == "/"