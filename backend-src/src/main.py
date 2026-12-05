from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.responses import JSONResponse
from starlette import status
from starlette.requests import Request

from src.api import router
from src.config import get_config
from src.db import DBIntegrityError, create_engine, create_session_factory


@asynccontextmanager
async def lifespan(application: FastAPI) -> AsyncGenerator[None]:
    config = get_config()
    engine = create_engine(config.database_url)
    application.state.engine = engine
    application.state.session_factory = create_session_factory(engine)
    yield
    await engine.dispose()


app = FastAPI(lifespan=lifespan)
app.include_router(router)


@app.exception_handler(DBIntegrityError)
async def db_integrity_error_handler(
    _request: Request, _exc: DBIntegrityError
) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_409_CONFLICT,
        content={"detail": "Conflict"},
    )
