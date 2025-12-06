# models.py
from datetime import datetime
from typing import Set

class User:
    def __init__(self, id: int, email: str, login: str, password: str):
        self.id = id
        self.email = email
        self.login = login
        self.password = password
        self.createdAt = datetime.now()
        self.updatedAt = datetime.now()
        self.favorites: Set[int] = set()
    
    def to_dict(self):
        return {
            "id": self.id,
            "email": self.email,
            "login": self.login,
            "password": self.password,
            "createdAt": self.createdAt.isoformat(),
            "updatedAt": self.updatedAt.isoformat(),
            "favorites": list(self.favorites)
        }
    
    @classmethod
    def from_dict(cls, data: dict):
        user = cls(
            id=data["id"],
            email=data["email"],
            login=data["login"],
            password=data["password"]
        )
        user.createdAt = datetime.fromisoformat(data["createdAt"])
        user.updatedAt = datetime.fromisoformat(data["updatedAt"])
        user.favorites = set(data.get("favorites", []))
        return user


class Post:
    def __init__(self, id: int, authorId: int, title: str, content: str):
        self.id = id
        self.authorId = authorId
        self.title = title
        self.content = content
        self.createdAt = datetime.now()
        self.updatedAt = datetime.now()
        self.likes = 0
        self.liked_by: Set[int] = set()
    
    def to_dict(self):
        return {
            "id": self.id,
            "authorId": self.authorId,
            "title": self.title,
            "content": self.content,
            "createdAt": self.createdAt.isoformat(),
            "updatedAt": self.updatedAt.isoformat(),
            "likes": self.likes,
            "liked_by": list(self.liked_by)
        }
    
    @classmethod
    def from_dict(cls, data: dict):
        post = cls(
            id=data["id"],
            authorId=data["authorId"],
            title=data["title"],
            content=data["content"]
        )
        post.createdAt = datetime.fromisoformat(data["createdAt"])
        post.updatedAt = datetime.fromisoformat(data["updatedAt"])
        post.likes = data.get("likes", 0)
        post.liked_by = set(data.get("liked_by", []))
        return post
    
    def has_liked(self, user_id: int) -> bool:
        return user_id in self.liked_by