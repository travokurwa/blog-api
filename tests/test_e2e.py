import pytest
from fastapi.testclient import TestClient
import json

class TestEndToEnd:
    """End-to-end тесты пользовательских сценариев"""
    
    def test_full_user_registration_flow(self, client):
        """Полный сценарий регистрации и первого использования"""
        # 1. Переходим на главную (неавторизованными)
        response = client.get("/")
        assert response.status_code == 200
        assert "Войти" in response.text  # Кнопка входа видна
        
        # 2. Регистрируемся
        response = client.post("/register", data={
            "email": "e2euser@example.com",
            "login": "e2euser",
            "password": "e2epassword"
        }, follow_redirects=True)
        
        assert response.status_code == 200
        assert "e2euser" in response.text  # Логин отображается
        
        # 3. Создаем пост
        response = client.post("/posts/create", data={
            "title": "Мой первый пост через E2E",
            "content": "Этот пост создан в ходе E2E тестирования"
        }, follow_redirects=True)
        
        assert response.status_code == 200
        assert "Мой первый пост через E2E" in response.text
        
        # 4. Лайкаем свой же пост
        # Находим ID поста из URL
        post_url = response.url.path
        post_id = post_url.split("/")[-1]
        
        response = client.post(f"/posts/{post_id}/like", follow_redirects=True)
        assert response.status_code == 200
        assert "Убрать лайк" in response.text
        
        # 5. Добавляем в избранное
        response = client.post(f"/posts/{post_id}/favorite", follow_redirects=True)
        assert response.status_code == 200
        
        # 6. Переходим в избранное
        response = client.get("/favorites")
        assert response.status_code == 200
        assert "Мой первый пост через E2E" in response.text
        
        # 7. Выходим
        response = client.get("/logout", follow_redirects=True)
        assert response.status_code == 200
        assert "Войти" in response.text  # Снова видна кнопка входа
    
    def test_post_lifecycle(self, authenticated_client, sample_user):
        """Полный жизненный цикл поста"""
        # 1. Создаем пост
        response = authenticated_client.post("/posts/create", data={
            "title": "Тестовый пост для жизненного цикла",
            "content": "Исходное содержание"
        }, follow_redirects=True)
        
        assert response.status_code == 200
        post_url = response.url.path
        
        # 2. Редактируем пост
        response = authenticated_client.post(f"{post_url}/edit", data={
            "title": "Обновленный заголовок",
            "content": "Обновленное содержание"
        }, follow_redirects=True)
        
        assert response.status_code == 200
        assert "Обновленный заголовок" in response.text
        
        # 3. Удаляем пост (находим форму удаления)
        response = authenticated_client.post(f"{post_url}/delete", follow_redirects=True)
        
        # После удаления должны быть на главной
        assert response.status_code == 200
        assert "Главная" in response.text or "Посты" in response.text
    
    def test_comment_flow(self, authenticated_client, sample_post):
        """Тестирование комментирования"""
        # 1. Переходим на страницу поста
        response = authenticated_client.get(f"/posts/{sample_post.id}")
        assert response.status_code == 200
        
        # 2. Оставляем комментарий
        response = authenticated_client.post(f"/posts/{sample_post.id}/comments", data={
            "content": "Тестовый комментарий от E2E теста"
        }, follow_redirects=True)
        
        assert response.status_code == 200
        assert "Тестовый комментарий от E2E теста" in response.text
        
        # 3. Оставляем второй комментарий
        response = authenticated_client.post(f"/posts/{sample_post.id}/comments", data={
            "content": "Второй тестовый комментарий"
        }, follow_redirects=True)
        
        assert response.status_code == 200
        assert "Второй тестовый комментарий" in response.text