from sqlalchemy.orm import Session
from sqlalchemy import or_, and_, desc, asc
from typing import List, Optional
from models_new import Post, User

def fulltext_search_posts(
    db: Session, 
    search_query: str, 
    author_id: Optional[int] = None,
    page: int = 1,
    per_page: int = 10,
    order_by: str = "created_at_desc"
) -> dict:
    """Полнотекстовый поиск по постам с пагинацией"""
    query = db.query(Post)
    
    # Поиск
    if search_query:
        search_terms = search_query.split()
        search_filters = []
        
        for term in search_terms:
            term_filter = or_(
                Post.title.ilike(f"%{term}%"),
                Post.content.ilike(f"%{term}%")
            )
            search_filters.append(term_filter)
        
        query = query.filter(and_(*search_filters))
    
    # Фильтр по автору
    if author_id:
        query = query.filter(Post.author_id == author_id)
    
    # Сортировка
    if order_by == "created_at_desc":
        query = query.order_by(desc(Post.created_at))
    elif order_by == "created_at_asc":
        query = query.order_by(asc(Post.created_at))
    elif order_by == "title_asc":
        query = query.order_by(asc(Post.title))
    elif order_by == "title_desc":
        query = query.order_by(desc(Post.title))
    
    # Пагинация
    total = query.count()
    offset = (page - 1) * per_page
    posts = query.offset(offset).limit(per_page).all()
    
    return {
        "items": posts,
        "total": total,
        "page": page,
        "per_page": per_page,
        "total_pages": (total + per_page - 1) // per_page
    }

def search_users(
    db: Session, 
    search_query: str,
    page: int = 1,
    per_page: int = 20
) -> dict:
    """Поиск пользователей с пагинацией"""
    query = db.query(User)
    
    if search_query:
        search_terms = search_query.split()
        search_filters = []
        
        for term in search_terms:
            term_filter = or_(
                User.email.ilike(f"%{term}%"),
                User.login.ilike(f"%{term}%")
            )
            search_filters.append(term_filter)
        
        query = query.filter(and_(*search_filters))
    
    total = query.count()
    offset = (page - 1) * per_page
    users = query.offset(offset).limit(per_page).all()
    
    return {
        "items": users,
        "total": total,
        "page": page,
        "per_page": per_page,
        "total_pages": (total + per_page - 1) // per_page
    }

def get_popular_posts(db: Session, limit: int = 10) -> List[Post]:
    """Популярные посты (по количеству лайков)"""
    # Временная реализация - позже можно оптимизировать
    all_posts = db.query(Post).all()
    sorted_posts = sorted(all_posts, key=lambda x: len(x.liked_by), reverse=True)
    return sorted_posts[:limit]