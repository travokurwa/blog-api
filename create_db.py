from database_new import engine
from models_new import Base

print("Создаю таблицы...")
Base.metadata.create_all(bind=engine)
print("Таблицы созданы!")