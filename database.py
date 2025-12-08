# database.py
import json
import os
from typing import Dict
from models import User, Post
from datetime import datetime

class Database:
    def __init__(self, storage_file: str = "blog_data.json"):
        self.storage_file = storage_file
        self.users: Dict[int, User] = {}
        self.posts: Dict[int, Post] = {}
        self.next_user_id = 1
        self.next_post_id = 1
        self.load_from_file()
    
    def save_to_file(self):
        """Сохраняет данные в JSON файл"""
        data = {
            "users": {str(uid): user.to_dict() for uid, user in self.users.items()},
            "posts": {str(pid): post.to_dict() for pid, post in self.posts.items()},
            "next_user_id": self.next_user_id,
            "next_post_id": self.next_post_id
        }
        with open(self.storage_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    
    def load_from_file(self):
        """Загружает данные из JSON файла"""
        if os.path.exists(self.storage_file):
            try:
                with open(self.storage_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                
                # Загружаем пользователей
                for uid_str, user_data in data.get("users", {}).items():
                    uid = int(uid_str)
                    user = User(
                        id=uid,
                        email=user_data["email"],
                        login=user_data["login"],
                        password="restored"
                    )
                    user.createdAt = datetime.fromisoformat(user_data["createdAt"])
                    user.updatedAt = datetime.fromisoformat(user_data["updatedAt"])
                    user.favorites = set(user_data.get("favorites", []))
                    self.users[uid] = user
                
                # Загружаем посты
                for pid_str, post_data in data.get("posts", {}).items():
                    pid = int(pid_str)
                    post = Post(
                        id=pid,
                        authorId=post_data["authorId"],
                        title=post_data["title"],
                        content=post_data["content"]
                    )
                    post.createdAt = datetime.fromisoformat(post_data["createdAt"])
                    post.updatedAt = datetime.fromisoformat(post_data["updatedAt"])
                    post.likes = post_data.get("likes", 0)
                    post.liked_by = set(post_data.get("liked_by", []))
                    self.posts[pid] = post
                
                self.next_user_id = data.get("next_user_id", 1)
                self.next_post_id = data.get("next_post_id", 1)
                print(f"Загружено {len(self.users)} пользователей и {len(self.posts)} постов")
                
            except Exception as e:
                print(f"Ошибка загрузки данных: {e}")

db = Database()