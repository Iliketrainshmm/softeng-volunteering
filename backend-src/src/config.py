from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class ServerConfig(BaseSettings):
    model_config = SettingsConfigDict(
        extra="forbid",
        frozen=True,
        env_file=Path(__file__).parents[1] / ".env"
    )

    database_url: str
    jwt_secret_key: str


@lru_cache
def get_config() -> ServerConfig:
    """
    Gets server configuration from env. Value is then cached
    :return: `ServerConfig` model
    """
    return ServerConfig()
