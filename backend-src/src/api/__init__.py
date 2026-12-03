__all__ = ["router"]

from fastapi import APIRouter

from src.api.auth import router as auth_router

router = APIRouter(
    prefix="/api",
    tags=["api"],
)

router.include_router(auth_router, prefix="/auth", tags=["auth"])
