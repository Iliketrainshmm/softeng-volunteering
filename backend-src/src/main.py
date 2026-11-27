import os

from fastapi import FastAPI

from src.config import ServerConfig
from src.auth import router as auth_router

config = ServerConfig(
    database_url=os.environ["DATABASE_URL"],
    jwt_secret_key=os.environ["JWT_SECRET_KEY"],
)

app = FastAPI()
app.include_router(auth_router, prefix="/auth")
