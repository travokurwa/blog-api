import os

files = [
    "main.py",
    "crud.py", 
    "templates/profile.html",
    "templates/search.html"
]

print("Проверка файлов:")
for file in files:
    if os.path.exists(file):
        print(f"✅ {file} существует")
    else:
        print(f"❌ {file} НЕ существует")

# Проверим методы в crud
import crud
print("\nПроверка методов CRUD:")
print(f"UserCRUD.get_all_users(): {hasattr(crud.UserCRUD, 'get_all_users')}")
print(f"PostCRUD.get_posts_by_author(): {hasattr(crud.PostCRUD, 'get_posts_by_author')}")