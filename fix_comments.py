from database_new import get_db
from models_new import Comment, User

db = next(get_db())

print("=== ПРОВЕРКА ДАННЫХ ===")

# Все пользователи
users = db.query(User).all()
print("Пользователи в базе:")
for user in users:
    print(f"  ID: {user.id}, Логин: {user.login}, Email: {user.email}")

# Все комментарии
comments = db.query(Comment).all()
print("\nКомментарии в базе:")
for comment in comments:
    print(f"  Комментарий {comment.id}: user_id={comment.user_id}, post_id={comment.post_id}")
    print(f"  Текст: {comment.content}")

# Найдем правильный user_id
current_user = users[0] if users else None
if current_user:
    print(f"\nПервый пользователь: ID={current_user.id}")
    
    # Обновим все комментарии на правильный user_id
    for comment in comments:
        if comment.user_id != current_user.id:
            print(f"Исправляю комментарий {comment.id}: user_id {comment.user_id} -> {current_user.id}")
            comment.user_id = current_user.id
    
    db.commit()
    print("Комментарии исправлены!")