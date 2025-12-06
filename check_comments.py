from database_new import get_db
from models_new import Comment

db = next(get_db())
comments = db.query(Comment).all()
print(f"Всего комментариев в базе: {len(comments)}")
for comment in comments:
    print(f"Комментарий {comment.id}: {comment.content[:50]}... от пользователя {comment.user_id} к посту {comment.post_id}")