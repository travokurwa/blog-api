from database import db
from simple_auth import get_password_hash

print("Обновляю пароли пользователей...")

for user_id, user in db.users.items():
    if user.password and len(user.password) < 64:  # Если пароль не хэширован (SHA256 дает 64 символа)
        old_password = user.password
        user.password = get_password_hash(old_password)
        print(f"Обновлен пароль для {user.login}")

db.save_to_file()
print("Готово! Все пароли теперь хэшированы.")