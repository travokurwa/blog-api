from datetime import datetime
from typing import Dict, List, Optional

class User:
    def __init__(self, id: int, email: str, login: str, password: str):
        self.id = id
        self.email = email
        self.login = login
        self.password = password
        self.createdAt = datetime.now()
        self.updatedAt = datetime.now()
    
    def to_dict(self):
        return {
            "id": self.id,
            "email": self.email,
            "login": self.login,
            "createdAt": self.createdAt.isoformat(),
            "updatedAt": self.updatedAt.isoformat()
        }

class Post:
    def __init__(self, id: int, authorId: int, title: str, content: str):
        self.id = id
        self.authorId = authorId
        self.title = title
        self.content = content
        self.createdAt = datetime.now()
        self.updatedAt = datetime.now()
        self.likes = 0
        self.liked_by = set()
    
    def to_dict(self):
        return {
            "id": self.id,
            "authorId": self.authorId,
            "title": self.title,
            "content": self.content,
            "createdAt": self.createdAt.isoformat(),
            "updatedAt": self.updatedAt.isoformat(),
            "likes": self.likes
        }



