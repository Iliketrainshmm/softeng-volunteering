from pydantic import AwareDatetime

from src.db import CreateDbModel, DbModel


class User(DbModel):
    id: int
    username: str
    password: str
    created_at: AwareDatetime
    updated_at: AwareDatetime


class CreateUser(CreateDbModel):
    username: str
    password: str
