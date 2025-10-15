# users_router.py
from fastapi import APIRouter, Response, HTTPException, Depends, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from .schemas import UsersAdd, UsersGet
from .models import Users
from sqlalchemy import select
from database import async_session_factory
import bcrypt
from JWT.router import check_access_token, verify_token
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates


templates = Jinja2Templates(directory="templates")

router = APIRouter()

router_people = APIRouter()


http_bearer = HTTPBearer()


@router_people.get('/me', response_class=HTMLResponse)
async def me_page(request: Request):
    return templates.TemplateResponse("me.html", {"request": request})

@router_people.get('/register', response_class=HTMLResponse)
async def register_page(request: Request):
    return templates.TemplateResponse("register.html", {"request": request})

@router_people.get('/login', response_class=HTMLResponse)
async def login_page(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})


async def get_user(username: str):
    async with async_session_factory() as session:
        stmt = select(Users).where(Users.username == username)
        result = await session.execute(stmt)
        return result.scalars().first()


async def hash_password(password: str) -> str:
    salt = bcrypt.gensalt()
    hashed_password = bcrypt.hashpw(password.encode('utf-8'), salt)
    return hashed_password.decode('utf-8')


@router.post("/register", summary='Регистрация пользователя')
async def register_user(user: UsersAdd, response: Response):
    async with async_session_factory() as session:
        result = await session.execute(select(Users).filter(Users.username == user.username))
        db_user = result.scalar_one_or_none()

    if db_user:
        raise HTTPException(status_code=400, detail="Пользователь с таким именем уже существует")

    hashed_password = await hash_password(user.password)

    new_user = Users(username=user.username, hashed_password=hashed_password)

    async with async_session_factory() as session:
        session.add(new_user)
        await session.commit()
        await session.refresh(new_user)

    pydant_return = UsersGet.model_validate(new_user, from_attributes=True)

    return pydant_return


@router.get('/me/', summary='посмотреть на себя')
async def check_me(request: Request, ):
    access_token = request.cookies.get("access_token")
    payload = await verify_token(access_token)
    await check_access_token(access_token)

    async with async_session_factory() as session:
        query = select(Users).where(Users.id==payload['id'])
        result = await session.execute(query)
        users = result.scalars().all()
        pydant_return = [UsersGet.model_validate(row, from_attributes=True) for row in users]

    return pydant_return
