from datetime import datetime
from typing import List, Optional
from database import db
from models import User, Post
from schemas import UserCreate, UserUpdate, PostCreate, PostUpdate

class UserCRUD:
    @staticmethod
    def get_all_users() -> List[User]:
        return list(db.users.values())
    
    @staticmethod
    def get_user_by_id(user_id: int) -> Optional[User]:
        return db.users.get(user_id)
    
    @staticmethod
    def get_user_by_email(email: str) -> Optional[User]:
        for user in db.users.values():
            if user.email == email:
                return user
        return None
    
    @staticmethod
    def get_user_by_login(login: str) -> Optional[User]:
        for user in db.users.values():
            if user.login == login:
                return user
        return None
    
    @staticmethod
    def create_user(user_data: UserCreate) -> User:
        if UserCRUD.get_user_by_email(user_data.email):
            raise ValueError("Email already exists")
        if UserCRUD.get_user_by_login(user_data.login):
            raise ValueError("Login already exists")
        
        user = User(
            id=db.next_user_id,
            email=user_data.email,
            login=user_data.login,
            password=user_data.password
        )
        db.users[db.next_user_id] = user
        db.next_user_id += 1
        db.save_to_file()
        return user
    
    @staticmethod
    def update_user(user_id: int, user_data: UserUpdate) -> Optional[User]:
        user = db.users.get(user_id)
        if not user:
            return None
        
        if user_data.email is not None:
            existing_user = UserCRUD.get_user_by_email(user_data.email)
            if existing_user and existing_user.id != user_id:
                raise ValueError("Email already exists")
            user.email = user_data.email
        
        if user_data.login is not None:
            existing_user = UserCRUD.get_user_by_login(user_data.login)
            if existing_user and existing_user.id != user_id:
                raise ValueError("Login already exists")
            user.login = user_data.login
        
        if user_data.password is not None:
            user.password = user_data.password
        
        user.updatedAt = datetime.now()
        db.save_to_file()
        return user
    
    @staticmethod
    def delete_user(user_id: int) -> bool:
        if user_id in db.users:
            posts_to_delete = [pid for pid, post in db.posts.items() if post.authorId == user_id]
            for pid in posts_to_delete:
                del db.posts[pid]
            
            del db.users[user_id]
            db.save_to_file()
            return True
        return False

class PostCRUD:
    @staticmethod
    def get_all_posts() -> List[Post]:
        return list(db.posts.values())
    
    @staticmethod
    def get_post_by_id(post_id: int) -> Optional[Post]:
        return db.posts.get(post_id)
    
    @staticmethod
    def get_posts_by_author(author_id: int) -> List[Post]:
        """Получить посты автора"""
        return [post for post in db.posts.values() if post.authorId == author_id]
    
    @staticmethod
    def create_post(author_id: int, post_data: PostCreate) -> Post:
        if not UserCRUD.get_user_by_id(author_id):
            raise ValueError("Author not found")
        
        post = Post(
            id=db.next_post_id,
            authorId=author_id,
            title=post_data.title,
            content=post_data.content
        )
        db.posts[db.next_post_id] = post
        db.next_post_id += 1
        db.save_to_file()
        return post
    
    @staticmethod
    def update_post(post_id: int, post_data: PostUpdate, current_user_id: int) -> Optional[Post]:
        post = db.posts.get(post_id)
        if not post:
            return None
        
        if post.authorId != current_user_id:
            raise ValueError("Вы можете редактировать только свои посты")
        
        if post_data.title is not None:
            post.title = post_data.title
        
        if post_data.content is not None:
            post.content = post_data.content
        
        post.updatedAt = datetime.now()
        db.save_to_file()
        return post
    
    @staticmethod
    def delete_post(post_id: int, current_user_id: int) -> bool:
        if post_id in db.posts:
            post = db.posts[post_id]
            
            if post.authorId != current_user_id:
                raise ValueError("You can only delete your own posts")
            
            # Удаляем пост из избранного всех пользователей
            for user in db.users.values():
                if post_id in user.favorites:
                    user.favorites.remove(post_id)
                    
            del db.posts[post_id]
            db.save_to_file()
            return True
        return False
    
    @staticmethod
    def like_post(post_id: int, user_id: int) -> Optional[Post]:
        post = db.posts.get(post_id)
        if not post:
            return None
        
        if user_id not in post.liked_by:
            post.likes += 1
            post.liked_by.add(user_id)
            db.save_to_file()
        
        return post
    
    @staticmethod
    def unlike_post(post_id: int, user_id: int) -> Optional[Post]:
        post = db.posts.get(post_id)
        if not post:
            return None
        
        if user_id in post.liked_by:
            post.likes -= 1
            post.liked_by.remove(user_id)
            db.save_to_file()
        
        return post

class FavoriteCRUD:
    @staticmethod
    def add_to_favorites(user_id: int, post_id: int) -> bool:
        """Добавить пост в избранное"""
        user = db.users.get(user_id)
        post = db.posts.get(post_id)
        
        if not user or not post:
            return False
        
        if post_id not in user.favorites:
            user.favorites.add(post_id)
            db.save_to_file()
            return True
        return False
    
    @staticmethod
    def remove_from_favorites(user_id: int, post_id: int) -> bool:
        """Удалить пост из избранного"""
        user = db.users.get(user_id)
        
        if not user:
            return False
        
        if post_id in user.favorites:
            user.favorites.remove(post_id)
            db.save_to_file()
            return True
        return False
    
    @staticmethod
    def get_favorites(user_id: int) -> List[Post]:
        """Получить избранные посты пользователя"""
        user = db.users.get(user_id)
        if not user:
            return []
        
        favorites = []
        for post_id in user.favorites:
            post = db.posts.get(post_id)
            if post:
                favorites.append(post)
        
        return favorites
    
    @staticmethod
    def is_favorite(user_id: int, post_id: int) -> bool:
        """Проверить, находится ли пост в избранном"""
        user = db.users.get(user_id)
        if not user:
            return False
        
        return post_id in user.favorites