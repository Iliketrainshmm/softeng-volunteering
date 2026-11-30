from datetime import datetime
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from src.db import StatusModel, TaskModel, get_db

router = APIRouter(prefix="/tasks")  # todo put one layer higher


# todo! separate out models
class TaskCreate(BaseModel):
    task_name: str
    task_description: str | None = None  # todo Optional -> | None
    due_date: datetime | None = None


class TaskUpdate(BaseModel):
    task_name: str | None = None
    task_description: str | None = None
    due_date: datetime | None = None
    current_status: Literal["PENDING", "IN_PROGRESS", "COMPLETED"] | None = (
        None  # todo! prefer enum over literals
    )


class TaskResponse(BaseModel):
    id: int
    user_id: int | None
    task_name: str | None
    task_description: str | None
    created_at: datetime
    due_at: datetime
    current_status: str | None


# todo! this should be a model method
def _task_to_response(task: TaskModel) -> TaskResponse:
    return TaskResponse(
        id=task.id,
        user_id=task.user_id,
        task_name=task.task_name,
        task_description=task.task_description,
        created_at=task.created_at,
        due_at=task.due_at,
        current_status=task.status.status_name if task.status else None,
    )


async def _get_status_id(db: AsyncSession, status_name: str) -> int:
    result = await db.execute(
        select(StatusModel.id).where(StatusModel.status_name == status_name)
    )
    status_id = result.scalar_one_or_none()
    if status_id is None:
        raise HTTPException(status_code=400, detail=f"Unknown status: {status_name}")
    return status_id


# todo! separate out db operations
@router.get("/")
async def get_tasks(
    user_id: int,  # todo! connect auth
    db: Annotated[AsyncSession, Depends(get_db)],
    current_status: Literal["PENDING", "IN_PROGRESS", "COMPLETED"] | None = None,
    due_before: datetime | None = None,
    due_after: datetime | None = None,
) -> list[TaskResponse]:
    stmt = (
        select(TaskModel)
        .options(selectinload(TaskModel.status))
        .where(TaskModel.user_id == user_id)
    )

    if current_status is not None:
        stmt = stmt.join(TaskModel.status).where(
            StatusModel.status_name == current_status
        )

    if due_before is not None:
        stmt = stmt.where(TaskModel.due_at < due_before)

    if due_after is not None:
        stmt = stmt.where(TaskModel.due_at > due_after)

    stmt = stmt.order_by(TaskModel.created_at.desc())

    result = await db.execute(stmt)
    tasks = result.scalars().all()
    return [_task_to_response(t) for t in tasks]


@router.post("/")
async def create_task(
    task: TaskCreate,
    user_id: int,  # todo! connect auth
    db: Annotated[AsyncSession, Depends(get_db)],
) -> TaskResponse:
    status_id = await _get_status_id(db, "PENDING")

    db_task = TaskModel(
        user_id=user_id,
        task_name=task.task_name,
        task_description=task.task_description or "",
        due_at=task.due_date,
        current_status=status_id,
    )
    db.add(db_task)
    await db.flush()
    await db.refresh(db_task, attribute_names=["status"])
    return _task_to_response(db_task)


@router.patch("/{task_id}")
async def update_task(
    task_id: int,
    task: TaskUpdate,
    user_id: int,  # todo! connect auth
    db: Annotated[AsyncSession, Depends(get_db)],
) -> TaskResponse:
    result = await db.execute(
        select(TaskModel)
        .options(selectinload(TaskModel.status))
        .where(TaskModel.id == task_id, TaskModel.user_id == user_id)
    )
    db_task = result.scalars().first()
    if db_task is None:
        raise HTTPException(
            status_code=404, detail="Task not found"
        )  # todo! http enums over raw codes

    if task.task_name is not None:
        db_task.task_name = task.task_name
    if task.task_description is not None:
        db_task.task_description = task.task_description
    if task.due_date is not None:
        db_task.due_at = task.due_date
    if task.current_status is not None:
        db_task.current_status = await _get_status_id(db, task.current_status)

    await db.flush()
    await db.refresh(db_task, attribute_names=["status"])
    return _task_to_response(db_task)
