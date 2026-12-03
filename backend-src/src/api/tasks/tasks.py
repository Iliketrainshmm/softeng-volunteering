from pydantic import AwareDatetime
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from src.db import (
    StatusID,
    StatusModel,
    StatusName,
    TaskModel,
    TaskUUID,
    UserID,
    except_db_err,
)


@except_db_err
async def get_status_id(db: AsyncSession, status_name: StatusName) -> StatusID | None:
    result = await db.execute(
        select(StatusModel.id).where(StatusModel.status_name == status_name)
    )
    return result.scalar_one_or_none()


@except_db_err
async def get_user_tasks(
    db: AsyncSession,
    user_id: UserID,
    current_status: StatusName | None = None,
    due_before: AwareDatetime | None = None,
    due_after: AwareDatetime | None = None,
) -> list[TaskModel]:
    stmt = (
        select(TaskModel)
        .options(selectinload(TaskModel.status), selectinload(TaskModel.user))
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

    stmt = stmt.order_by(TaskModel.created_at.desc(), TaskModel.id.desc())

    result = await db.execute(stmt)
    return list(result.scalars().all())


@except_db_err
async def create_task(
    db: AsyncSession,
    user_id: UserID,
    task_name: str,
    task_description: str,
    due_at: AwareDatetime | None,
    status_id: StatusID,
) -> TaskModel:
    db_task = TaskModel(
        user_id=user_id,
        task_name=task_name,
        task_description=task_description,
        due_at=due_at,
        current_status=status_id,
    )
    db.add(db_task)
    await db.flush()
    await db.refresh(db_task, attribute_names=["status", "user"])
    return db_task


@except_db_err
async def get_task(
    db: AsyncSession, task_uuid: TaskUUID, user_id: UserID
) -> TaskModel | None:
    result = await db.execute(
        select(TaskModel)
        .options(selectinload(TaskModel.status), selectinload(TaskModel.user))
        .where(TaskModel.uuid == task_uuid, TaskModel.user_id == user_id)
    )
    return result.scalars().first()


@except_db_err
async def update_task(
    db: AsyncSession,
    db_task: TaskModel,
    task_name: str | None = None,
    task_description: str | None = None,
    due_at: AwareDatetime | None = None,
    status_id: StatusID | None = None,
) -> TaskModel:
    if task_name is not None:
        db_task.task_name = task_name
    if task_description is not None:
        db_task.task_description = task_description
    if due_at is not None:
        db_task.due_at = due_at
    if status_id is not None:
        db_task.current_status = status_id

    await db.flush()
    await db.refresh(db_task, attribute_names=["status", "user"])
    return db_task
