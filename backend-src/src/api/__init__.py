__all__ = ["router"]

from fastapi import APIRouter

from src.api.auth import router as auth_router
from src.api.tasks import router as tasks_router

router = APIRouter(
    prefix="/api",
    tags=["api"],
)

router.include_router(tasks_router, prefix="/tasks", tags=["tasks"])
router.include_router(auth_router, prefix="/auth", tags=["auth"])
