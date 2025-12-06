from fastapi import FastAPI, HTTPException, Request, Form, Response
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
import crud
from schemas import UserCreate, PostCreate, PostUpdate
from sqlalchemy.orm import Session
from database_new import get_db
from models_new import User, Post, Comment
import secrets
from datetime import datetime
import traceback
import re
import time  # Добавьте эту строку!

print(f"=== STARTING APP at {datetime.now()} ===")
print("1. Imports done")

app = FastAPI(
    title="🌸 БлогПлатформа",
    description="Элегантная платформа для ведения блога",
    version="2.0.0"
)
# ==================== ТЕСТОВЫЕ МАРШРУТЫ ====================
@app.get("/test")
async def test_route():
    return {"status": "ok", "message": "Сервер работает", "time": datetime.now().isoformat()}

@app.get("/health")
async def health_check():
    return {"healthy": True, "timestamp": datetime.now().isoformat()}

print("2. App created")

# Подключаем статические файлы
app.mount("/static", StaticFiles(directory="static"), name="static")
print("3. Static files mounted")

# ==================== ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ ====================

# Функция для форматирования даты
def format_date(date_str):
    """Форматирует дату для отображения"""
    try:
        if not date_str:
            return ""
        
        # Преобразуем в строку
        date_str = str(date_str)
        
        # Пробуем распарсить дату
        try:
            if 'T' in date_str or 'Z' in date_str:
                # ISO формат
                if 'Z' in date_str:
                    date = datetime.fromisoformat(date_str.replace('Z', '+00:00'))
                else:
                    date = datetime.fromisoformat(date_str)
            else:
                # Просто дата
                date = datetime.strptime(date_str[:10], '%Y-%m-%d')
        except:
            return date_str[:10]  # Если не удалось распарсить
        
        now = datetime.now()
        diff = now - date
        
        if diff.days == 0:
            if diff.seconds < 60:
                return "только что"
            elif diff.seconds < 3600:
                return f"{diff.seconds // 60} мин назад"
            else:
                return f"{diff.seconds // 3600} ч назад"
        elif diff.days == 1:
            return "вчера"
        elif diff.days < 7:
            return f"{diff.days} дн назад"
        else:
            return date.strftime("%d.%m.%Y")
    except Exception as e:
        print(f"Error formatting date '{date_str}': {e}")
        return ""

# Функция для подсветки текста в результатах поиска
def highlight_text(text: str, query: str) -> str:
    """Подсветка найденных слов в тексте"""
    if not text or not query:
        return text
    
    highlighted = text
    search_terms = query.split()
    
    for term in search_terms:
        if len(term) >= 2:  # Только слова длиной от 2 символов
            # Заменяем с учетом регистра
            pattern = re.compile(re.escape(term), re.IGNORECASE)
            highlighted = pattern.sub(
                f'<span class="highlight">{term}</span>', 
                highlighted
            )
    
    return highlighted

# Функция для извлечения тегов из контента
def extract_tags_from_content(content: str) -> list:
    """Извлечение тегов из контента"""
    # Находим слова с хештегами
    hashtags = re.findall(r'#(\w+)', content.lower())
    # Находим ключевые слова
    keywords = ['python', 'django', 'fastapi', 'база данных', 'sql', 
                'веб', 'разработка', 'программирование', 'алгоритм']
    
    found_tags = set(hashtags)
    content_lower = content.lower()
    
    for keyword in keywords:
        if keyword in content_lower:
            found_tags.add(keyword)
    
    return list(found_tags)[:5]  # Ограничиваем 5 тегами

# ==================== НАСТРОЙКА ШАБЛОНОВ ====================

# Настраиваем шаблоны
templates = Jinja2Templates(directory="templates")

# Регистрируем фильтры для Jinja2
templates.env.filters["format_date"] = format_date
templates.env.filters["highlight_text"] = highlight_text
templates.env.filters["extract_tags"] = extract_tags_from_content

# ==================== СИСТЕМА СЕССИЙ ====================

# Простая система сессий в памяти
user_sessions = {}

def get_current_user_id(request: Request):
    """Получает ID текущего пользователя из сессии"""
    session_id = request.cookies.get("session_id")
    if session_id and session_id in user_sessions:
        return user_sessions[session_id]
    return None

# ==================== ГЛАВНАЯ СТРАНИЦА ====================
# ==================== ГЛАВНАЯ СТРАНИЦА ====================
@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    """Главная страница со списком всех постов."""
    try:
        print("=== DEBUG: read_root started ===")
        posts = crud.PostCRUD.get_all_posts()
        print(f"Got {len(posts)} posts")
        
        posts.sort(key=lambda x: x.createdAt, reverse=True)
        users = {user.id: user for user in crud.UserCRUD.get_all_users()}
        current_user_id = get_current_user_id(request)
        current_user = users.get(current_user_id)
        
        # Преобразуем посты в словари для шаблона
        posts_data = []
        for post in posts:
            post_dict = post.to_dict()
            # Проверяем лайки пользователя
            if current_user:
                # Проверяем лайк
                if hasattr(post, 'liked_by'):
                    post_dict['has_liked'] = current_user.id in post.liked_by
                else:
                    post_dict['has_liked'] = False
                
                # Проверяем избранное пользователя
                post_dict['is_favorite'] = crud.FavoriteCRUD.is_favorite(current_user.id, post.id)
            else:
                post_dict['has_liked'] = False
                post_dict['is_favorite'] = False
            
            # Извлекаем теги из контента
            post_dict['tags'] = extract_tags_from_content(post.content)
            posts_data.append(post_dict)
        
        print(f"Processed {len(posts_data)} posts for template")
        
        return templates.TemplateResponse(
            "index.html",
            {
                "request": request,
                "posts": posts_data,
                "users": users,
                "current_user": current_user,
                "page_title": "Главная | БлогПлатформа"
            },
        )
    except Exception as e:
        print(f"ERROR in read_root: {e}")
        print(traceback.format_exc())
        
        # Возвращаем простую страницу с ошибкой
        error_html = f"""
        <!DOCTYPE html>
        <html>
        <head><title>Ошибка</title></head>
        <body style="padding: 20px;">
            <h1>Ошибка загрузки</h1>
            <p>Попробуйте обновить страницу</p>
            <p>Ошибка: {str(e)[:100]}</p>
        </body>
        </html>
        """
        return HTMLResponse(error_html)
# ==================== РЕГИСТРАЦИЯ ====================
@app.get("/register", response_class=HTMLResponse)
async def register_form(request: Request):
    """Форма регистрации."""
    return templates.TemplateResponse(
        "register.html",
        {
            "request": request,
            "page_title": "Регистрация | БлогПлатформа"
        }
    )

@app.post("/register")
async def register_user(
    request: Request,
    response: Response,
    email: str = Form(...),
    login: str = Form(...),
    password: str = Form(...),
):
    """Регистрация пользователя."""
    try:
        # Простая валидация
        if len(password) < 3:
            return templates.TemplateResponse(
                "register.html",
                {
                    "request": request,
                    "error": "Пароль должен быть не менее 3 символов",
                    "page_title": "Регистрация | БлогПлатформа"
                }
            )
        
        if '@' not in email:
            return templates.TemplateResponse(
                "register.html",
                {
                    "request": request,
                    "error": "Введите корректный email",
                    "page_title": "Регистрация | БлогПлатформа"
                }
            )
        
        user_data = UserCreate(email=email, login=login, password=password)
        user = crud.UserCRUD.create_user(user_data)
        
        # Создаем сессию
        session_id = secrets.token_urlsafe(32)
        user_sessions[session_id] = user.id
        
        response = RedirectResponse(url="/", status_code=303)
        response.set_cookie(key="session_id", value=session_id, httponly=True)
        return response
        
    except ValueError as e:
        return templates.TemplateResponse(
            "register.html",
            {
                "request": request,
                "error": str(e),
                "page_title": "Регистрация | БлогПлатформа"
            },
        )
    except Exception as e:
        print(f"Registration error: {e}")
        return templates.TemplateResponse(
            "register.html",
            {
                "request": request,
                "error": "Ошибка регистрации. Попробуйте другой логин/email",
                "page_title": "Регистрация | БлогПлатформа"
            },
        )

# ==================== ЛОГИН ====================
@app.get("/login", response_class=HTMLResponse)
async def login_form(request: Request):
    """Форма входа."""
    return templates.TemplateResponse(
        "login.html",
        {
            "request": request,
            "page_title": "Вход | БлогПлатформа"
        }
    )

@app.post("/login")
async def login_user(
    request: Request,
    response: Response,
    email: str = Form(...),
    password: str = Form(...),
):
    """Вход пользователя."""
    try:
        users = crud.UserCRUD.get_all_users()
        user = None
        
        # Находим пользователя
        for u in users:
            if u.email == email:
                user = u
                break
        
        if not user:
            return templates.TemplateResponse(
                "login.html",
                {
                    "request": request,
                    "error": "Пользователь не найден",
                    "page_title": "Вход | БлогПлатформа"
                }
            )
        
        # Проверяем пароль
        if user.password == "restored" or user.password == password:
            # Создаем сессию
            session_id = secrets.token_urlsafe(32)
            user_sessions[session_id] = user.id
            
            # Проверяем, откуда пришел запрос
            referer = request.headers.get("referer", "/")
            if "/favorites" in referer:
                target_url = "/favorites"
            else:
                target_url = "/"
                
            response = RedirectResponse(url=target_url, status_code=303)
            response.set_cookie(key="session_id", value=session_id, httponly=True)
            return response
        else:
            return templates.TemplateResponse(
                "login.html",
                {
                    "request": request,
                    "error": "Неверный пароль",
                    "page_title": "Вход | БлогПлатформа"
                }
            )
            
    except Exception as e:
        print(f"Login error: {e}")
        return templates.TemplateResponse(
            "login.html",
            {
                "request": request,
                "error": "Ошибка сервера",
                "page_title": "Вход | БлогПлатформа"
            },
        )

# ==================== ЛОГАУТ ====================
@app.get("/logout")
async def logout(response: Response):
    """Выход пользователя."""
    response = RedirectResponse(url="/", status_code=303)
    response.delete_cookie(key="session_id")
    return response

# ==================== СОЗДАНИЕ ПОСТА ====================
@app.get("/posts/create", response_class=HTMLResponse)
async def create_post_form(request: Request):
    """Форма создания поста."""
    current_user_id = get_current_user_id(request)
    if not current_user_id:
        return RedirectResponse(url="/login", status_code=303)
    
    return templates.TemplateResponse(
        "create_post.html",
        {
            "request": request,
            "page_title": "Новый пост | БлогПлатформа"
        },
    )

@app.post("/posts/create")
async def create_post(
    request: Request,
    title: str = Form(...),
    content: str = Form(...),
):
    """Создание поста через форму."""
    try:
        current_user_id = get_current_user_id(request)
        if not current_user_id:
            return RedirectResponse(url="/login", status_code=303)
            
        post_data = PostCreate(title=title, content=content)
        post = crud.PostCRUD.create_post(current_user_id, post_data)
        
        return RedirectResponse(url=f"/posts/{post.id}", status_code=303)
        
    except Exception as e:
        return templates.TemplateResponse(
            "create_post.html",
            {
                "request": request,
                "error": str(e),
                "page_title": "Новый пост | БлогПлатформа"
            },
        )

# ==================== ПРОСМОТР ПОСТА ====================
@app.get("/posts/{post_id}")
async def read_post(request: Request, post_id: int):
    """Страница просмотра поста с комментариями"""
    try:
        post = crud.PostCRUD.get_post_by_id(post_id)
        if not post:
            return templates.TemplateResponse("post.html", {
                "request": request,
                "error": "Пост не найден",
                "page_title": "Пост не найден | БлогПлатформа"
            })

        users = {user.id: user for user in crud.UserCRUD.get_all_users()}
        current_user_id = get_current_user_id(request)
        current_user = users.get(current_user_id)
        
        # Получаем комментарии
        db = next(get_db())
        comments = db.query(Comment).filter(Comment.post_id == post_id).order_by(Comment.created_at.desc()).all()
        
        # Формируем данные комментариев
        comments_data = []
        for comment in comments:
            author = users.get(comment.user_id)
            comments_data.append({
                "id": comment.id,
                "content": comment.content,
                "author_login": author.login if author else "Автор",
                "created_at": comment.created_at.strftime('%d.%m.%Y %H:%M'),
                "author_id": comment.user_id
            })
        
        # Создаем словарь поста
        post_dict = post.to_dict()
        if current_user:
            post_dict['has_liked'] = current_user.id in post.liked_by
            post_dict['is_favorite'] = crud.FavoriteCRUD.is_favorite(current_user.id, post_id)
        else:
            post_dict['has_liked'] = False
            post_dict['is_favorite'] = False
        
        # Добавляем теги и комментарии
        post_dict['tags'] = extract_tags_from_content(post.content)
        post_dict['comments_count'] = len(comments_data)
        
        return templates.TemplateResponse("post.html", {
            "request": request,
            "post": post_dict,
            "users": users,
            "current_user": current_user,
            "comments": comments_data,
            "page_title": f"{post.title} | БлогПлатформа"
        })
    except Exception as e:
        print(f"Error in read_post: {e}")
        print(traceback.format_exc())
        return templates.TemplateResponse("post.html", {
            "request": request,
            "error": str(e),
            "page_title": "Ошибка | БлогПлатформа"
        })

# ==================== ЛАЙКИ ====================
@app.post("/posts/{post_id}/like")
async def like_post(request: Request, post_id: int):
    """Поставить лайк посту"""
    try:
        current_user_id = get_current_user_id(request)
        if not current_user_id:
            return RedirectResponse(url="/login", status_code=303)
        
        post = crud.PostCRUD.like_post(post_id, current_user_id)
        if not post:
            return templates.TemplateResponse("error.html", {
                "request": request,
                "error": "Пост не найден",
                "page_title": "Ошибка | БлогПлатформа"
            })
        
        referer = request.headers.get("referer", "/")
        return RedirectResponse(url=referer, status_code=303)
        
    except Exception as e:
        print(f"Like error: {e}")
        referer = request.headers.get("referer", "/")
        return RedirectResponse(url=referer, status_code=303)

@app.post("/posts/{post_id}/unlike")
async def unlike_post(request: Request, post_id: int):
    """Убрать лайк с поста"""
    try:
        current_user_id = get_current_user_id(request)
        if not current_user_id:
            return RedirectResponse(url="/login", status_code=303)
        
        post = crud.PostCRUD.unlike_post(post_id, current_user_id)
        if not post:
            return templates.TemplateResponse("error.html", {
                "request": request,
                "error": "Пост не найден",
                "page_title": "Ошибка | БлогПлатформа"
            })
        
        referer = request.headers.get("referer", "/")
        return RedirectResponse(url=referer, status_code=303)
        
    except Exception as e:
        print(f"Unlike error: {e}")
        referer = request.headers.get("referer", "/")
        return RedirectResponse(url=referer, status_code=303)

# ==================== КОММЕНТАРИИ ====================
@app.post("/posts/{post_id}/comments")
async def create_comment(request: Request, post_id: int, content: str = Form(...)):
    """Создать комментарий к посту"""
    try:
        current_user_id = get_current_user_id(request)
        if not current_user_id:
            return RedirectResponse(url="/login", status_code=303)
        
        db = next(get_db())
        comment = Comment(
            post_id=post_id,
            user_id=current_user_id,
            content=content
        )
        db.add(comment)
        db.commit()
        
        return RedirectResponse(url=f"/posts/{post_id}", status_code=303)
    except Exception as e:
        print(f"Error creating comment: {e}")
        return RedirectResponse(url=f"/posts/{post_id}", status_code=303)

# ==================== ПРОФИЛЬ ====================
# ==================== ПРОФИЛЬ ====================
@app.get("/profile")
async def profile_page(request: Request):
    """Страница профиля пользователя"""
    try:
        current_user_id = get_current_user_id(request)
        if not current_user_id:
            return RedirectResponse(url="/login", status_code=303)
        
        # Находим пользователя
        all_users = crud.UserCRUD.get_all_users()
        current_user = None
        for user in all_users:
            if user.id == current_user_id:
                current_user = user
                break
        
        if not current_user:
            return RedirectResponse(url="/login", status_code=303)
        
        # Получаем посты пользователя
        all_posts = crud.PostCRUD.get_all_posts()
        user_posts = []
        for post in all_posts:
            if post.authorId == current_user_id:
                post_dict = post.to_dict()
                post_dict['tags'] = extract_tags_from_content(post.content)
                user_posts.append(post_dict)
        
        # Собираем словарь пользователей
        users_dict = {user.id: user for user in all_users}
        
        return templates.TemplateResponse("profile.html", {
            "request": request,
            "user": current_user,
            "posts": user_posts,
            "users": users_dict,
            "posts_count": len(user_posts),
            "page_title": f"Профиль {current_user.login} | БлогПлатформа"
        })
        
    except Exception as e:
        print(f"Profile error: {e}")
        traceback.print_exc()
        
        # Возвращаем простую HTML страницу вместо шаблона
        error_html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>Ошибка профиля | БлогПлатформа</title>
            <style>
                body {{ font-family: Arial, sans-serif; padding: 40px; text-align: center; }}
                .error {{ color: #e53e3e; font-size: 24px; margin-bottom: 20px; }}
                .message {{ color: #666; margin-bottom: 30px; }}
                .btn {{ display: inline-block; padding: 10px 20px; background: #4f46e5; color: white; 
                        text-decoration: none; border-radius: 5px; margin: 5px; }}
                .btn:hover {{ background: #4338ca; }}
            </style>
        </head>
        <body>
            <div class="error">⚠️ Ошибка загрузки профиля</div>
            <div class="message">Попробуйте обновить страницу или войти заново</div>
            <div>
                <a href="/" class="btn">На главную</a>
                <a href="/login" class="btn">Войти</a>
            </div>
        </body>
        </html>
        """
        return HTMLResponse(error_html)

# ==================== ПОИСК ====================
@app.get("/search")
async def search_page(request: Request):
    """Страница поиска"""
    try:
        # Получаем статистику
        all_posts = crud.PostCRUD.get_all_posts()
        all_users = crud.UserCRUD.get_all_users()
        
        # Собираем популярные теги
        popular_tags_set = set()
        for post in all_posts:
            tags = extract_tags_from_content(post.content)
            popular_tags_set.update(tags)
        
        popular_tags = list(popular_tags_set)[:10]
        
        return templates.TemplateResponse("search.html", {
            "request": request,
            "total_posts": len(all_posts),
            "total_users": len(all_users),
            "popular_tags": popular_tags,
            "page_title": "Поиск | БлогПлатформа"
        })
    except Exception as e:
        print(f"Search page error: {e}")
        return templates.TemplateResponse("search.html", {
            "request": request,
            "error": "Ошибка загрузки страницы поиска",
            "page_title": "Поиск | БлогПлатформа"
        })

@app.get("/search/results")
async def search_results(
    request: Request, 
    q: str = "", 
    type: str = "posts",
    page: int = 1,
    per_page: int = 10,
    order_by: str = "created_at_desc"
):
    """Результаты поиска"""
    try:
        if not q or q.strip() == "":
            return RedirectResponse(url="/search", status_code=303)
        
        # ЗАЩИТА ОТ БОЛЬШИХ ЗНАЧЕНИЙ
        per_page = min(max(per_page, 1), 100)  # от 1 до 100
        page = max(page, 1)  # минимум 1
        
        all_users = crud.UserCRUD.get_all_users()
        users_dict = {user.id: user for user in all_users}
        all_posts = crud.PostCRUD.get_all_posts()
        
        if type == "posts":
            # Поиск по постам
            results = []
            for post in all_posts:
                if q.lower() in post.title.lower() or q.lower() in post.content.lower():
                    author = users_dict.get(post.authorId)
                    
                    # Преобразуем дату в строку
                    created_at_str = ""
                    if hasattr(post, 'createdAt') and post.createdAt:
                        if hasattr(post.createdAt, 'isoformat'):
                            created_at_str = post.createdAt.isoformat()
                        elif hasattr(post.createdAt, 'strftime'):
                            created_at_str = post.createdAt.strftime('%Y-%m-%d %H:%M:%S')
                        else:
                            created_at_str = str(post.createdAt)
                    
                    results.append({
                        "id": post.id,
                        "title": post.title,
                        "content": post.content[:200] + "..." if len(post.content) > 200 else post.content,
                        "author": author.login if author else "Неизвестен",
                        "likes": post.likes,
                        "createdAt": created_at_str,
                        "tags": extract_tags_from_content(post.content),
                        "authorId": post.authorId,
                        "comments_count": 0,
                        "is_favorite": False
                    })
            
            # УПРОЩЕННАЯ СОРТИРОВКА
            if order_by == "created_at_desc":
                # Сортируем по убыванию даты (сначала новые)
                results.sort(key=lambda x: x.get('createdAt', ''), reverse=True)
            elif order_by == "created_at_asc":
                # Сортируем по возрастанию даты (сначала старые)
                results.sort(key=lambda x: x.get('createdAt', ''))
            elif order_by == "title_asc":
                results.sort(key=lambda x: x.get('title', '').lower())
            elif order_by == "title_desc":
                results.sort(key=lambda x: x.get('title', '').lower(), reverse=True)
        
        else:  # type == "users"
            # Поиск по пользователям
            results = []
            for user in all_users:
                if q.lower() in user.login.lower() or q.lower() in user.email.lower():
                    user_posts = crud.PostCRUD.get_posts_by_author(user.id)
                    results.append({
                        "id": user.id,
                        "login": user.login,
                        "email": user.email,
                        "posts_count": len(user_posts),
                        "created_at": user.createdAt.strftime('%d.%m.%Y') if hasattr(user.createdAt, 'strftime') else str(user.createdAt)[:10]
                    })
        
        # Пагинация с защитой
        total = len(results)
        total_pages = max(1, (total + per_page - 1) // per_page) if per_page > 0 else 1
        total_pages = min(total_pages, 100)  # МАКСИМУМ 100 СТРАНИЦ
        page = max(1, min(page, total_pages))
        
        start_idx = (page - 1) * per_page
        end_idx = start_idx + per_page
        paginated_results = results[start_idx:end_idx]
        
        # Добавляем данные об избранном для текущего пользователя
        current_user_id = get_current_user_id(request)
        if current_user_id and type == "posts":
            for post in paginated_results:
                post['is_favorite'] = crud.FavoriteCRUD.is_favorite(current_user_id, post['id'])
        
        # Добавляем количество комментариев для постов
        if type == "posts":
            try:
                db = next(get_db())
                for post in paginated_results:
                    comments_count = db.query(Comment).filter(Comment.post_id == post['id']).count()
                    post['comments_count'] = comments_count
            except:
                for post in paginated_results:
                    post['comments_count'] = 0
        
        # Подготовка контекста для шаблона
        context = {
            "request": request,
            "query": q,
            "type": type,
            "results": paginated_results,
            "users": users_dict,
            "page": page,
            "per_page": per_page,
            "total": total,
            "total_pages": total_pages,
            "order_by": order_by,
            "current_user": users_dict.get(get_current_user_id(request)),
            "page_title": f"Поиск: {q} | БлогПлатформа"
        }
        
        return templates.TemplateResponse("search_results.html", context)
            
    except Exception as e:
        print(f"Search error: {e}")
        traceback.print_exc()
        return templates.TemplateResponse("search.html", {
            "request": request,
            "error": "Ошибка при выполнении поиска",
            "page_title": "Поиск | БлогПлатформа"
        })
# ==================== ИЗБРАННОЕ ====================
@app.get("/favorites")
async def favorites_page(request: Request):
    """Страница избранных постов"""
    try:
        current_user_id = get_current_user_id(request)
        if not current_user_id:
            return RedirectResponse(url="/login", status_code=303)
        
        all_users = crud.UserCRUD.get_all_users()
        users_dict = {user.id: user for user in all_users}
        current_user = users_dict.get(current_user_id)
        
        if not current_user:
            return RedirectResponse(url="/login", status_code=303)
        
        # Получаем избранные посты
        favorite_posts = crud.FavoriteCRUD.get_favorites(current_user_id)
        favorite_posts.sort(key=lambda x: x.createdAt, reverse=True)
        
        # Преобразуем в словари для шаблона
        favorites_data = []
        for post in favorite_posts:
            post_dict = post.to_dict()
            post_dict['has_liked'] = current_user.id in post.liked_by
            post_dict['is_favorite'] = True
            post_dict['tags'] = extract_tags_from_content(post.content)
            
            # Подсчитываем комментарии
            try:
                db = next(get_db())
                comments_count = db.query(Comment).filter(Comment.post_id == post.id).count()
                post_dict['comments_count'] = comments_count
            except:
                post_dict['comments_count'] = 0
            
            favorites_data.append(post_dict)
        
        return templates.TemplateResponse("favorites.html", {
            "request": request,
            "user": current_user,
            "favorites": favorites_data,
            "favorites_count": len(favorite_posts),
            "users": users_dict,
            "page_title": "Избранное | БлогПлатформа"
        })
    except Exception as e:
        print(f"Favorites error: {e}")
        traceback.print_exc()
        return templates.TemplateResponse("favorites.html", {
            "request": request,
            "error": f"Ошибка: {str(e)}",
            "page_title": "Избранное | БлогПлатформа"
        })

# ==================== ДОБАВЛЕНИЕ/УДАЛЕНИЕ ИЗ ИЗБРАННОГО ====================
@app.post("/posts/{post_id}/favorite")
async def favorite_post(request: Request, post_id: int):
    """Добавить или удалить пост из избранного"""
    try:
        current_user_id = get_current_user_id(request)
        if not current_user_id:
            return RedirectResponse(url="/login", status_code=303)
        
        if crud.FavoriteCRUD.is_favorite(current_user_id, post_id):
            crud.FavoriteCRUD.remove_from_favorites(current_user_id, post_id)
        else:
            if not crud.FavoriteCRUD.add_to_favorites(current_user_id, post_id):
                raise ValueError("Не удалось добавить в избранное")
        
        referer = request.headers.get("referer", f"/posts/{post_id}")
        return RedirectResponse(url=referer, status_code=303)
    except Exception as e:
        print(f"Favorite error: {e}")
        referer = request.headers.get("referer", f"/posts/{post_id}")
        return RedirectResponse(url=referer, status_code=303)

@app.post("/posts/{post_id}/favorite/remove")
async def remove_favorite(request: Request, post_id: int):
    """Удалить пост из избранного (со страницы избранного)"""
    try:
        current_user_id = get_current_user_id(request)
        if not current_user_id:
            return RedirectResponse(url="/login", status_code=303)
        
        crud.FavoriteCRUD.remove_from_favorites(current_user_id, post_id)
        
        return RedirectResponse(url="/favorites", status_code=303)
    except Exception as e:
        print(f"Remove favorite error: {e}")
        return RedirectResponse(url="/favorites", status_code=303)

# ==================== РЕДАКТИРОВАНИЕ ПОСТА ====================
@app.get("/posts/{post_id}/edit", response_class=HTMLResponse)
async def edit_post_form(request: Request, post_id: int):
    """Форма редактирования поста."""
    try:
        current_user_id = get_current_user_id(request)
        if not current_user_id:
            return RedirectResponse(url="/login", status_code=303)

        post = crud.PostCRUD.get_post_by_id(post_id)
        if not post:
            return templates.TemplateResponse(
                "edit_post.html",
                {
                    "request": request,
                    "error": "Пост не найден",
                    "page_title": "Редактирование | БлогПлатформа"
                },
            )

        if post.authorId != current_user_id:
            return templates.TemplateResponse(
                "edit_post.html",
                {
                    "request": request,
                    "error": "Вы можете редактировать только свои посты",
                    "page_title": "Редактирование | БлогПлатформа"
                },
            )

        post_dict = post.to_dict()
        post_dict['tags'] = extract_tags_from_content(post.content)

        return templates.TemplateResponse(
            "edit_post.html",
            {
                "request": request,
                "post": post_dict,
                "page_title": f"Редактирование: {post.title} | БлогПлатформа"
            },
        )
    except Exception as e:
        return templates.TemplateResponse(
            "edit_post.html",
            {
                "request": request,
                "error": str(e),
                "page_title": "Редактирование | БлогПлатформа"
            },
        )

@app.post("/posts/{post_id}/edit")
async def edit_post(
    request: Request,
    post_id: int,
    title: str = Form(...),
    content: str = Form(...),
):
    """Редактирование поста через форму."""
    try:
        current_user_id = get_current_user_id(request)
        if not current_user_id:
            return RedirectResponse(url="/login", status_code=303)

        post_data = PostUpdate(title=title, content=content)
        post = crud.PostCRUD.update_post(post_id, post_data, current_user_id)
        
        if not post:
            return templates.TemplateResponse(
                "edit_post.html",
                {
                    "request": request,
                    "error": "Пост не найден",
                    "page_title": "Редактирование | БлогПлатформа"
                },
            )

        return RedirectResponse(url=f"/posts/{post.id}", status_code=303)
    except Exception as e:
        return templates.TemplateResponse(
            "edit_post.html",
            {
                "request": request,
                "error": str(e),
                "page_title": "Редактирование | БлогПлатформа"
            },
        )

# ==================== ОБНОВЛЕНИЕ ПРОФИЛЯ ====================
@app.post("/profile/update")
async def update_profile(
    request: Request,
    login: str = Form(None),
    email: str = Form(None)
):
    """Обновление профиля"""
    try:
        current_user_id = get_current_user_id(request)
        if not current_user_id:
            return RedirectResponse(url="/login", status_code=303)
        
        all_users = crud.UserCRUD.get_all_users()
        current_user = None
        
        for user in all_users:
            if user.id == current_user_id:
                current_user = user
                break
        
        if not current_user:
            return RedirectResponse(url="/login", status_code=303)
        
        errors = []
        
        if login and login != current_user.login:
            for user in all_users:
                if user.id != current_user_id and user.login == login:
                    errors.append("Этот логин уже занят")
                    break
        
        if email and email != current_user.email:
            for user in all_users:
                if user.id != current_user_id and user.email == email:
                    errors.append("Этот email уже используется")
                    break
        
        if errors:
            user_posts = []
            all_posts = crud.PostCRUD.get_all_posts()
            for post in all_posts:
                if post.authorId == current_user_id:
                    post_dict = post.to_dict()
                    post_dict['tags'] = extract_tags_from_content(post.content)
                    user_posts.append(post_dict)
            
            users_dict = {user.id: user for user in all_users}
            
            return templates.TemplateResponse("profile.html", {
                "request": request,
                "user": current_user,
                "posts": user_posts,
                "users": users_dict,
                "posts_count": len(user_posts),
                "error": " | ".join(errors),
                "page_title": f"Профиль {current_user.login} | БлогПлатформа"
            })
        
        updated_data = {}
        if login:
            updated_data["login"] = login
        if email:
            updated_data["email"] = email
        
        if updated_data:
            from database import db
            for user in all_users:
                if user.id == current_user_id:
                    if "login" in updated_data:
                        user.login = updated_data["login"]
                    if "email" in updated_data:
                        user.email = updated_data["email"]
                    user.updatedAt = datetime.now()
                    break
            
            db.save_to_file()
        
        return RedirectResponse(url="/profile", status_code=303)
        
    except Exception as e:
        print(f"Ошибка обновления профиля: {e}")
        return templates.TemplateResponse("profile.html", {
            "request": request,
            "error": f"Ошибка обновления: {str(e)}",
            "page_title": "Профиль | БлогПлатформа"
        })

# ==================== УДАЛЕНИЕ ПОСТА ====================
@app.post("/posts/{post_id}/delete")
async def delete_post(request: Request, post_id: int):
    """Удаление поста"""
    try:
        current_user_id = get_current_user_id(request)
        if not current_user_id:
            return RedirectResponse(url="/login", status_code=303)
        
        success = crud.PostCRUD.delete_post(post_id, current_user_id)
        if not success:
            return templates.TemplateResponse("error.html", {
                "request": request,
                "error": "Не удалось удалить пост",
                "page_title": "Ошибка | БлогПлатформа"
            })
        
        try:
            db = next(get_db())
            db.query(Comment).filter(Comment.post_id == post_id).delete()
            db.commit()
        except Exception as e:
            print(f"Error deleting comments: {e}")
        
        return RedirectResponse(url="/", status_code=303)
        
    except ValueError as e:
        return templates.TemplateResponse("error.html", {
            "request": request,
            "error": str(e),
            "page_title": "Ошибка | БлогПлатформа"
        })
    except Exception as e:
        print(f"Delete post error: {e}")
        return templates.TemplateResponse("error.html", {
            "request": request,
            "error": "Ошибка при удалении поста",
            "page_title": "Ошибка | БлогПлатформа"
        })

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)