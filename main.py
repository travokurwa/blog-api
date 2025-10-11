from fastapi import FastAPI, HTTPException, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
import crud
from schemas import UserCreate, PostCreate, PostUpdate

app = FastAPI(
    title="Blog API",
    description="REST API для блога",
    version="1.0.0"
)
templates = Jinja2Templates(directory="templates")


@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    """Главная страница со списком всех постов."""
    try:
        posts = crud.PostCRUD.get_all_posts()
        posts.sort(key=lambda x: x.createdAt, reverse=True)
        users = {user.id: user for user in crud.UserCRUD.get_all_users()}
        return templates.TemplateResponse(
            "index.html",
            {
                "request": request,
                "posts": [post.to_dict() for post in posts],
                "users": users,
            },
        )
    except Exception as e:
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
        return RedirectResponse(url="/", status_code=303)
    except Exception as e:
        return templates.TemplateResponse(
            "register.html",
            {
                "request": request,
                "error": str(e),
            },
        )


@app.get("/posts/create", response_class=HTMLResponse)
async def create_post_form(request: Request):
    """Форма создания поста."""
    users = {user.id: user for user in crud.UserCRUD.get_all_users()}
    return templates.TemplateResponse(
        "create_post.html",
        {
            "request": request,
            "users": users,
        },
    )


@app.post("/posts/create")
async def create_post(
    request: Request,
    authorId: int = Form(...),
    title: str = Form(...),
    content: str = Form(...),
):
    """Создание поста через форму."""
    try:
        post_data = PostCreate(title=title, content=content)
        post = crud.PostCRUD.create_post(authorId, post_data)
        return RedirectResponse(url=f"/posts/{post.id}", status_code=303)
    except Exception as e:
        users = {user.id: user for user in crud.UserCRUD.get_all_users()}
        return templates.TemplateResponse(
            "create_post.html",
            {
                "request": request,
                "error": str(e),
                "users": users,
            },
        )


@app.get("/posts/{post_id}/edit", response_class=HTMLResponse)
async def edit_post_form(request: Request, post_id: int):
    """Форма редактирования поста."""
    try:
        post = crud.PostCRUD.get_post_by_id(post_id)
        if not post:
            return templates.TemplateResponse(
                "edit_post.html",
                {
                    "request": request,
                    "error": "Пост не найден",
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
        post_data = PostUpdate(title=title, content=content)
        post = crud.PostCRUD.update_post(post_id, post_data)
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
        return templates.TemplateResponse(
            "post.html",
            {
                "request": request,
                "post": post.to_dict(),
                "users": users,
            },
        )
    except Exception as e:
        return templates.TemplateResponse(
            "post.html",
            {
                "request": request,
                "error": str(e),
            },
        )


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
async def create_post_api(post: PostCreate, authorId: int):
    """Создание поста."""
    try:
        new_post = crud.PostCRUD.create_post(authorId, post)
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
    posts.sort(key=lambda x: x.created_at, reverse=True)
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
async def like_post_api(post_id: int):
    """Лайк поста."""
    post = crud.PostCRUD.like_post(post_id, 1)
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    return RedirectResponse(url=f"/posts/{post_id}", status_code=303)


@app.post("/api/posts/{post_id}/unlike")
async def unlike_post_api(post_id: int):
    """Удаление лайка с поста."""
    post = crud.PostCRUD.unlike_post(post_id, 1)
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    return RedirectResponse(url=f"/posts/{post_id}", status_code=303)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8005)