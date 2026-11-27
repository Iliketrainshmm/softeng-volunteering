from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

import asyncpg
from fastapi import FastAPI

from src.auth import router as auth_router
from src.config import get_config


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None]:
    config = get_config()
    app.state.pool = await asyncpg.create_pool(config.database_url)
    yield
    await app.state.pool.close()


app = FastAPI(lifespan=lifespan)
app.include_router(auth_router, prefix="/api/auth")
