import pytest
from datetime import datetime
from crud import UserCRUD, PostCRUD, FavoriteCRUD
from schemas import UserCreate, UserUpdate, PostCreate, PostUpdate

class TestUserCRUD:
    """Тесты для UserCRUD"""
    
    def test_create_user_success(self, test_db):
        """Успешное создание пользователя"""
        user_data = UserCreate(
            email="test@example.com",
            login="testuser",
            password="password123"
        )
        
        user = UserCRUD.create_user(user_data)
        
        assert user.id == 1
        assert user.email == "test@example.com"
        assert user.login == "testuser"
        assert len(test_db.users) == 1
        assert test_db.next_user_id == 2
    
    def test_create_user_duplicate_email(self, test_db):
        """Создание пользователя с существующим email"""
        # Создаем первого пользователя
        user_data1 = UserCreate(
            email="test@example.com",
            login="user1",
            password="pass1"
        )
        UserCRUD.create_user(user_data1)
        
        # Пытаемся создать второго с тем же email
        user_data2 = UserCreate(
            email="test@example.com",
            login="user2",
            password="pass2"
        )
        
        with pytest.raises(ValueError, match="Email already exists"):
            UserCRUD.create_user(user_data2)
    
    def test_create_user_duplicate_login(self, test_db):
        """Создание пользователя с существующим логином"""
        user_data1 = UserCreate(
            email="user1@example.com",
            login="testuser",
            password="pass1"
        )
        UserCRUD.create_user(user_data1)
        
        user_data2 = UserCreate(
            email="user2@example.com",
            login="testuser",
            password="pass2"
        )
        
        with pytest.raises(ValueError, match="Login already exists"):
            UserCRUD.create_user(user_data2)
    
    def test_get_user_by_id(self, test_db, sample_user):
        """Получение пользователя по ID"""
        user = UserCRUD.get_user_by_id(sample_user.id)
        
        assert user is not None
        assert user.id == sample_user.id
        assert user.email == sample_user.email
        assert user.login == sample_user.login
    
    def test_get_user_by_id_not_found(self, test_db):
        """Попытка получить несуществующего пользователя"""
        user = UserCRUD.get_user_by_id(999)
        assert user is None
    
    def test_get_user_by_email(self, test_db, sample_user):
        """Получение пользователя по email"""
        user = UserCRUD.get_user_by_email("test@example.com")
        
        assert user is not None
        assert user.id == sample_user.id
        assert user.email == sample_user.email
    
    def test_get_user_by_email_not_found(self, test_db):
        """Попытка получить пользователя по несуществующему email"""
        user = UserCRUD.get_user_by_email("nonexistent@example.com")
        assert user is None
    
    def test_get_user_by_login(self, test_db, sample_user):
        """Получение пользователя по логину"""
        user = UserCRUD.get_user_by_login("testuser")
        
        assert user is not None
        assert user.id == sample_user.id
        assert user.login == sample_user.login
    
    def test_update_user_success(self, test_db, sample_user):
        """Успешное обновление пользователя"""
        update_data = UserUpdate(
            email="new@example.com",
            login="newlogin"
        )
        
        updated_user = UserCRUD.update_user(sample_user.id, update_data)
        
        assert updated_user is not None
        assert updated_user.email == "new@example.com"
        assert updated_user.login == "newlogin"
        assert updated_user.updatedAt > sample_user.updatedAt
    
    def test_update_user_not_found(self, test_db):
        """Попытка обновить несуществующего пользователя"""
        update_data = UserUpdate(email="new@example.com")
        user = UserCRUD.update_user(999, update_data)
        assert user is None
    
    def test_delete_user_success(self, test_db, sample_user, sample_post):
        """Успешное удаление пользователя и его постов"""
        success = UserCRUD.delete_user(sample_user.id)
        
        assert success is True
        assert sample_user.id not in test_db.users
        assert sample_post.id not in test_db.posts
    
    def test_delete_user_not_found(self, test_db):
        """Попытка удалить несуществующего пользователя"""
        success = UserCRUD.delete_user(999)
        assert success is False

class TestPostCRUD:
    """Тесты для PostCRUD"""
    
    def test_create_post_success(self, test_db, sample_user):
        """Успешное создание поста"""
        post_data = PostCreate(
            title="Test Post",
            content="Test content"
        )
        
        post = PostCRUD.create_post(sample_user.id, post_data)
        
        assert post.id == 2  # 1 уже занят фикстурой sample_post
        assert post.title == "Test Post"
        assert post.content == "Test content"
        assert post.authorId == sample_user.id
        assert len(test_db.posts) == 2
    
    def test_create_post_author_not_found(self, test_db):
        """Создание поста несуществующим автором"""
        post_data = PostCreate(
            title="Test Post",
            content="Test content"
        )
        
        with pytest.raises(ValueError, match="Author not found"):
            PostCRUD.create_post(999, post_data)
    
    def test_get_post_by_id(self, test_db, sample_post):
        """Получение поста по ID"""
        post = PostCRUD.get_post_by_id(sample_post.id)
        
        assert post is not None
        assert post.id == sample_post.id
        assert post.title == sample_post.title
    
    def test_get_posts_by_author(self, test_db, sample_user, sample_post):
        """Получение постов автора"""
        # Создаем еще один пост этого же автора
        post_data = PostCreate(
            title="Another Post",
            content="Another content"
        )
        PostCRUD.create_post(sample_user.id, post_data)
        
        author_posts = PostCRUD.get_posts_by_author(sample_user.id)
        
        assert len(author_posts) == 2
        assert all(post.authorId == sample_user.id for post in author_posts)
    
    def test_update_post_success(self, test_db, sample_post, sample_user):
        """Успешное обновление поста"""
        update_data = PostUpdate(
            title="Updated Title",
            content="Updated content"
        )
        
        updated_post = PostCRUD.update_post(sample_post.id, update_data, sample_user.id)
        
        assert updated_post is not None
        assert updated_post.title == "Updated Title"
        assert updated_post.content == "Updated content"
        assert updated_post.updatedAt > sample_post.updatedAt
    
    def test_update_post_not_author(self, test_db, sample_post):
        """Попытка обновить чужой пост"""
        update_data = PostUpdate(title="Hacked Title")
        
        with pytest.raises(ValueError, match="Вы можете редактировать только свои посты"):
            PostCRUD.update_post(sample_post.id, update_data, 999)  # Чужой ID
    
    def test_delete_post_success(self, test_db, sample_post, sample_user):
        """Успешное удаление поста"""
        success = PostCRUD.delete_post(sample_post.id, sample_user.id)
        
        assert success is True
        assert sample_post.id not in test_db.posts
    
    def test_like_post(self, test_db, sample_post, sample_user):
        """Лайк поста"""
        post = PostCRUD.like_post(sample_post.id, sample_user.id)
        
        assert post is not None
        assert post.likes == 1
        assert sample_user.id in post.liked_by
    
    def test_unlike_post(self, test_db, sample_post, sample_user):
        """Снятие лайка с поста"""
        # Сначала ставим лайк
        PostCRUD.like_post(sample_post.id, sample_user.id)
        
        # Затем снимаем
        post = PostCRUD.unlike_post(sample_post.id, sample_user.id)
        
        assert post is not None
        assert post.likes == 0
        assert sample_user.id not in post.liked_by

class TestFavoriteCRUD:
    """Тесты для FavoriteCRUD"""
    
    def test_add_to_favorites(self, test_db, sample_user, sample_post):
        """Добавление в избранное"""
        success = FavoriteCRUD.add_to_favorites(sample_user.id, sample_post.id)
        
        assert success is True
        assert sample_post.id in sample_user.favorites
    
    def test_add_to_favorites_twice(self, test_db, sample_user, sample_post):
        """Двойное добавление в избранное"""
        FavoriteCRUD.add_to_favorites(sample_user.id, sample_post.id)
        success = FavoriteCRUD.add_to_favorites(sample_user.id, sample_post.id)
        
        assert success is False  # Уже в избранном
    
    def test_remove_from_favorites(self, test_db, sample_user, sample_post):
        """Удаление из избранного"""
        # Добавляем
        FavoriteCRUD.add_to_favorites(sample_user.id, sample_post.id)
        
        # Удаляем
        success = FavoriteCRUD.remove_from_favorites(sample_user.id, sample_post.id)
        
        assert success is True
        assert sample_post.id not in sample_user.favorites
    
    def test_get_favorites(self, test_db, sample_user, sample_post):
        """Получение избранных постов"""
        # Добавляем пост в избранное
        FavoriteCRUD.add_to_favorites(sample_user.id, sample_post.id)
        
        favorites = FavoriteCRUD.get_favorites(sample_user.id)
        
        assert len(favorites) == 1
        assert favorites[0].id == sample_post.id
    
    def test_is_favorite(self, test_db, sample_user, sample_post):
        """Проверка, находится ли пост в избранном"""
        # Сначала не в избранном
        assert FavoriteCRUD.is_favorite(sample_user.id, sample_post.id) is False
        
        # Добавляем
        FavoriteCRUD.add_to_favorites(sample_user.id, sample_post.id)
        
        # Теперь в избранном
        assert FavoriteCRUD.is_favorite(sample_user.id, sample_post.id) is True