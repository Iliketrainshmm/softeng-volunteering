from functools import lru_cache
from pathlib import Path
from typing import Annotated

from fastapi import Depends
from pydantic_settings import BaseSettings, SettingsConfigDict

type DependsConfig = Annotated[ServerConfig, Depends(get_config)]


class ServerConfig(BaseSettings):
    model_config = SettingsConfigDict(
        extra="forbid", frozen=True, env_file=Path(__file__).parents[1] / ".env"
    )

    database_url: str
    jwt_secret_key: str


@lru_cache
def get_config() -> ServerConfig:
    return ServerConfig()
