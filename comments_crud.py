from sqlalchemy.orm import Session
from models_new import Comment
from typing import List, Optional

class CommentCRUD:
    @staticmethod
    def create_comment(db: Session, post_id: int, user_id: int, content: str) -> Comment:
        """Создать комментарий"""
        comment = Comment(
            post_id=post_id,
            user_id=user_id,
            content=content
        )
        
        db.add(comment)
        db.commit()
        db.refresh(comment)
        return comment
    
    @staticmethod
    def get_comments_by_post(db: Session, post_id: int) -> List[Comment]:
        """Получить все комментарии поста"""
        return db.query(Comment).filter(Comment.post_id == post_id).order_by(Comment.created_at.desc()).all()

# Глобальный экземпляр
comment_crud = CommentCRUD()