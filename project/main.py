# main.py
from fastapi import FastAPI
import uvicorn
from Users.router import router as users_router
from Users.router import router_people
from JWT.router import router as jwt_router

app = FastAPI()

app.include_router(users_router, prefix="/api/users", tags=["Пользователи"])
app.include_router(jwt_router, prefix="/api/JWT", tags=["JWT"])
app.include_router(router_people, prefix="/users", tags=["Для пользователей"])


if __name__ == "__main__":
    uvicorn.run('main:app', reload=True)
