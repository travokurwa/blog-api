from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Используем SQLite без .env файла
DATABASE_URL = "sqlite:///blog.db"

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()