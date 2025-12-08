from fastapi import FastAPI, HTTPException, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse, JSONResponse
from fastapi.templating import Jinja2Templates
import crud
from schemas import UserCreate, PostCreate, PostUpdate
from auth import authenticate_user, create_access_token, get_password_hash, oauth2_scheme, get_current_user
from schemas_auth import UserRegister, UserLogin, Token, UserResponse
from sqlalchemy.orm import Session
from database_new import get_db
from fastapi import Depends
from models_new import User, Post, Comment
from schemas_comments import CommentCreate, CommentResponse
import traceback

app = FastAPI(
    title="Blog API",
    description="REST API для блога",
    version="1.0.0"
)
templates = Jinja2Templates(directory="templates")

# Простой способ обработки аутентификации для фронтенда
async def get_optional_user(request: Request):
    """Получает пользователя если он авторизован, иначе None"""
    try:
        # Пробуем получить токен из куки или заголовка
        token = request.cookies.get("access_token")
        if not token:
            authorization = request.headers.get("Authorization")
            if authorization and authorization.startswith("Bearer "):
                token = authorization.replace("Bearer ", "")
        
        if token:
            from auth import jwt, JWTError, SECRET_KEY, ALGORITHM
            payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
            email: str = payload.get("sub")
            if email:
                db = next(get_db())
                user = db.query(User).filter(User.email == email).first()
                return user
    except Exception:
        return None
    return None


@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    """Главная страница со списком всех постов."""
    try:
        posts = crud.PostCRUD.get_all_posts()
        posts.sort(key=lambda x: x.createdAt, reverse=True)
        users = {user.id: user for user in crud.UserCRUD.get_all_users()}
        current_user = await get_optional_user(request)
        
        return templates.TemplateResponse(
            "index.html",
            {
                "request": request,
                "posts": [post.to_dict() for post in posts],
                "users": users,
                "current_user": current_user
            },
        )
    except Exception as e:
        print(f"Error in read_root: {e}")
        print(traceback.format_exc())
        return templates.TemplateResponse(
            "index.html",
            {
                "request": request,
                "posts": [],
                "users": {},
                "error": str(e),
            },
        )


@app.get("/register", response_class=HTMLResponse)
async def register_form(request: Request):
    """Форма регистрации."""
    return templates.TemplateResponse("register.html", {"request": request})


@app.post("/register")
async def register_user(
    request: Request,
    email: str = Form(...),
    login: str = Form(...),
    password: str = Form(...),
):
    """Регистрация пользователя."""
    try:
        user_data = UserCreate(email=email, login=login, password=password)
        user = crud.UserCRUD.create_user(user_data)
        
        # Создаем токен для автоматического логина
        access_token = create_access_token(data={"sub": user.email})
        
        response = RedirectResponse(url="/", status_code=303)
        response.set_cookie(key="access_token", value=access_token, httponly=True)
        return response
        
    except Exception as e:
        print(f"Registration error: {e}")
        return templates.TemplateResponse(
            "register.html",
            {
                "request": request,
                "error": str(e),
            },
        )


@app.get("/login", response_class=HTMLResponse)
async def login_form(request: Request):
    """Форма входа."""
    return templates.TemplateResponse("login.html", {"request": request})


@app.post("/login")
async def login_user(
    request: Request,
    email: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db)
):
    """Вход пользователя."""
    try:
        user = authenticate_user(db, email, password)
        if not user:
            return templates.TemplateResponse(
                "login.html",
                {
                    "request": request,
                    "error": "Неверный email или пароль",
                },
            )
        
        access_token = create_access_token(data={"sub": user.email})
        response = RedirectResponse(url="/", status_code=303)
        response.set_cookie(key="access_token", value=access_token, httponly=True)
        return response
        
    except Exception as e:
        print(f"Login error: {e}")
        return templates.TemplateResponse(
            "login.html",
            {
                "request": request,
                "error": str(e),
            },
        )


@app.get("/logout")
async def logout():
    """Выход пользователя."""
    response = RedirectResponse(url="/", status_code=303)
    response.delete_cookie(key="access_token")
    return response


@app.get("/posts/create", response_class=HTMLResponse)
async def create_post_form(request: Request):
    """Форма создания поста."""
    try:
        current_user = await get_optional_user(request)
        if not current_user:
            return templates.TemplateResponse(
                "create_post.html",
                {
                    "request": request,
                    "error": "Для создания поста необходимо авторизоваться",
                },
            )
            
        return templates.TemplateResponse(
            "create_post.html",
            {
                "request": request,
                "current_user": current_user
            },
        )
    except Exception as e:
        print(f"Create post form error: {e}")
        return templates.TemplateResponse(
            "create_post.html",
            {
                "request": request,
                "error": str(e),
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
        current_user = await get_optional_user(request)
        if not current_user:
            return templates.TemplateResponse(
                "create_post.html",
                {
                    "request": request,
                    "error": "Для создания поста необходимо авторизоваться",
                },
            )
            
        post_data = PostCreate(title=title, content=content)
        post = crud.PostCRUD.create_post(current_user.id, post_data)
        return RedirectResponse(url=f"/posts/{post.id}", status_code=303)
        
    except Exception as e:
        print(f"Create post error: {e}")
        return templates.TemplateResponse(
            "create_post.html",
            {
                "request": request,
                "error": str(e),
            },
        )


@app.get("/posts/{post_id}/edit", response_class=HTMLResponse)
async def edit_post_form(request: Request, post_id: int):
    """Форма редактирования поста."""
    try:
        current_user = await get_optional_user(request)
        if not current_user:
            return templates.TemplateResponse(
                "edit_post.html",
                {
                    "request": request,
                    "error": "Для редактирования поста необходимо авторизоваться",
                },
            )

        post = crud.PostCRUD.get_post_by_id(post_id)
        if not post:
            return templates.TemplateResponse(
                "edit_post.html",
                {
                    "request": request,
                    "error": "Пост не найден",
                },
            )

        # Проверяем, что пользователь является автором поста
        if post.authorId != current_user.id:
            return templates.TemplateResponse(
                "edit_post.html",
                {
                    "request": request,
                    "error": "Вы можете редактировать только свои посты",
                },
            )

        return templates.TemplateResponse(
            "edit_post.html",
            {
                "request": request,
                "post": post.to_dict(),
            },
        )
    except Exception as e:
        print(f"Edit post form error: {e}")
        return templates.TemplateResponse(
            "edit_post.html",
            {
                "request": request,
                "error": str(e),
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
        current_user = await get_optional_user(request)
        if not current_user:
            return templates.TemplateResponse(
                "edit_post.html",
                {
                    "request": request,
                    "error": "Для редактирования поста необходимо авторизоваться",
                },
            )

        post_data = PostUpdate(title=title, content=content)
        post = crud.PostCRUD.update_post(post_id, post_data, current_user.id)
        
        if not post:
            return templates.TemplateResponse(
                "edit_post.html",
                {
                    "request": request,
                    "error": "Пост не найден",
                },
            )

        return RedirectResponse(url=f"/posts/{post.id}", status_code=303)
    except Exception as e:
        print(f"Edit post error: {e}")
        return templates.TemplateResponse(
            "edit_post.html",
            {
                "request": request,
                "error": str(e),
            },
        )


@app.get("/posts/{post_id}", response_class=HTMLResponse)
async def read_post(request: Request, post_id: int):
    """Страница просмотра конкретного поста."""
    try:
        post = crud.PostCRUD.get_post_by_id(post_id)
        if not post:
            return templates.TemplateResponse(
                "post.html",
                {
                    "request": request,
                    "error": "Пост не найден",
                },
            )

        users = {user.id: user for user in crud.UserCRUD.get_all_users()}
        current_user = await get_optional_user(request)
        
        return templates.TemplateResponse(
            "post.html",
            {
                "request": request,
                "post": post.to_dict(),
                "users": users,
                "current_user": current_user
            },
        )
    except Exception as e:
        print(f"Read post error: {e}")
        return templates.TemplateResponse(
            "post.html",
            {
                "request": request,
                "error": str(e),
            },
        )


# Остальные API эндпоинты остаются как были
@app.post("/api/users/")
async def create_user(user: UserCreate):
    """Создание пользователя."""
    try:
        new_user = crud.UserCRUD.create_user(user)
        return {
            "message": "User created successfully",
            "user": new_user.to_dict(),
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/api/users/")
async def get_all_users():
    """Получение всех пользователей."""
    users = crud.UserCRUD.get_all_users()
    return {
        "users": [user.to_dict() for user in users],
    }


@app.get("/api/users/{user_id}")
async def get_user(user_id: int):
    """Получение пользователя по ID."""
    user = crud.UserCRUD.get_user_by_id(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return {"user": user.to_dict()}


@app.post("/api/posts/")
async def create_post_api(post: PostCreate, current_user: User = Depends(get_current_user)):
    """Создание поста."""
    try:
        new_post = crud.PostCRUD.create_post(current_user.id, post)
        return {
            "message": "Post created successfully",
            "post": new_post.to_dict(),
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/api/posts/")
async def get_all_posts_api():
    """Получение всех постов."""
    posts = crud.PostCRUD.get_all_posts()
    posts.sort(key=lambda x: x.createdAt, reverse=True)
    return {
        "posts": [post.to_dict() for post in posts],
    }


@app.get("/api/posts/{post_id}")
async def get_post_api(post_id: int):
    """Получение поста по ID."""
    post = crud.PostCRUD.get_post_by_id(post_id)
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    return {"post": post.to_dict()}


@app.post("/api/posts/{post_id}/like")
async def like_post_api(post_id: int, current_user: User = Depends(get_current_user)):
    """Лайк поста."""
    post = crud.PostCRUD.like_post(post_id, current_user.id)
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    return {"message": "Post liked", "likes": post.likes}


@app.post("/api/posts/{post_id}/unlike")
async def unlike_post_api(post_id: int, current_user: User = Depends(get_current_user)):
    """Удаление лайка с поста."""
    post = crud.PostCRUD.unlike_post(post_id, current_user.id)
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    return {"message": "Post unliked", "likes": post.likes}

# Эндпоинты авторизации
@app.post("/api/register", response_model=Token)
async def register(user_data: UserRegister, db: Session = Depends(get_db)):
    """Регистрация нового пользователя."""
    existing_user = db.query(User).filter(User.email == user_data.email).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    existing_login = db.query(User).filter(User.login == user_data.login).first()
    if existing_login:
        raise HTTPException(status_code=400, detail="Login already taken")
    
    user = User(
        email=user_data.email,
        login=user_data.login,
    )
    user.password_hash = get_password_hash(user_data.password)
    
    db.add(user)
    db.commit()
    db.refresh(user)
    
    access_token = create_access_token(data={"sub": user.email})
    return {"access_token": access_token, "token_type": "bearer"}

@app.post("/api/login", response_model=Token)
async def login(user_data: UserLogin, db: Session = Depends(get_db)):
    """Вход пользователя."""
    user = authenticate_user(db, user_data.email, user_data.password)
    if not user:
        raise HTTPException(status_code=400, detail="Incorrect email or password")
    
    access_token = create_access_token(data={"sub": user.email})
    return {"access_token": access_token, "token_type": "bearer"}

@app.get("/api/users/me", response_model=UserResponse)
async def read_users_me(current_user: User = Depends(get_current_user)):
    """Получить данные текущего пользователя."""
    return current_user

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8005, log_level="debug")