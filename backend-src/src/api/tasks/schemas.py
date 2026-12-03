from typing import Self

from pydantic import AwareDatetime, BaseModel, ConfigDict

from src.db import StatusName, TaskModel, TaskUUID, UserUUID


class TaskCreate(BaseModel):
    task_name: str
    task_description: str | None = None
    due_date: AwareDatetime | None = None


class TaskUpdate(BaseModel):
    task_name: str | None = None
    task_description: str | None = None
    due_date: AwareDatetime | None = None
    current_status: StatusName | None = None


class TaskResponse(BaseModel):
    model_config = ConfigDict(
        extra="ignore", frozen=True, from_attributes=True, populate_by_name=True
    )

    uuid: TaskUUID
    user_uuid: UserUUID | None
    task_name: str
    task_description: str | None
    created_at: AwareDatetime
    due_at: AwareDatetime | None
    current_status: StatusName

    @classmethod
    def from_model(cls, task: TaskModel) -> Self:
        return cls(
            uuid=task.uuid,
            user_uuid=task.user.uuid if task.user else None,
            task_name=task.task_name,
            task_description=task.task_description,
            created_at=task.created_at,
            due_at=task.due_at,
            current_status=task.status.status_name,
        )
