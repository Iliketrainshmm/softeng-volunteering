from http import HTTPStatus

from fastapi import APIRouter, HTTPException
from pydantic import AwareDatetime

from src.api.auth import DependsUser
from src.api.tasks.schemas import TaskCreate, TaskResponse, TaskUpdate
from src.api.tasks.tasks import (
    create_task,
    get_status_id,
    get_task,
    get_user_tasks,
    update_task,
)
from src.db import DependsDB, StatusName, TaskUUID

router = APIRouter()


@router.get("/")
async def get_tasks(
    user: DependsUser,
    db: DependsDB,
    current_status: StatusName | None = None,
    due_before: AwareDatetime | None = None,
    due_after: AwareDatetime | None = None,
) -> list[TaskResponse]:
    return [
        TaskResponse.from_model(t)
        for t in await get_user_tasks(
            db, user.id, current_status, due_before, due_after
        )
    ]


@router.post("/")
async def create_task_route(
    task: TaskCreate,
    user: DependsUser,
    db: DependsDB,
) -> TaskResponse:
    status_id = await get_status_id(db, StatusName("PENDING"))
    if status_id is None:
        raise HTTPException(
            status_code=HTTPStatus.BAD_REQUEST, detail="Unknown status: PENDING"
        )

    db_task = await create_task(
        db,
        user_id=user.id,
        task_name=task.task_name,
        task_description=task.task_description or "",
        due_at=task.due_date,
        status_id=status_id,
    )
    return TaskResponse.from_model(db_task)


@router.patch("/{task_uuid}")
async def update_task_route(
    task_uuid: TaskUUID,
    task: TaskUpdate,
    user: DependsUser,
    db: DependsDB,
) -> TaskResponse:
    db_task = await get_task(db, task_uuid, user.id)
    if db_task is None:
        raise HTTPException(status_code=HTTPStatus.NOT_FOUND, detail="Task not found")

    status_id = None
    if task.current_status is not None:
        status_id = await get_status_id(db, task.current_status)
        if status_id is None:
            raise HTTPException(
                status_code=HTTPStatus.BAD_REQUEST,
                detail=f"Unknown status: {task.current_status}",
            )

    db_task = await update_task(
        db,
        db_task,
        task_name=task.task_name,
        task_description=task.task_description,
        due_at=task.due_date,
        status_id=status_id,
    )
    return TaskResponse.from_model(db_task)
