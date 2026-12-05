import uuid as _uuid
from datetime import datetime
from typing import NewType

from sqlalchemy import BigInteger, DateTime, ForeignKey, String, Uuid, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

UserID = NewType("UserID", int)
TaskID = NewType("TaskID", int)

Password = NewType("Password", str)
HashedPassword = NewType("HashedPassword", str)

StatusID = NewType("StatusID", int)
StatusName = NewType("StatusName", str)

UserUUID = NewType("UserUUID", _uuid.UUID)

TaskUUID = NewType("TaskUUID", _uuid.UUID)


class Base(DeclarativeBase):
    pass


class UserModel(Base):
    __tablename__ = "users"

    id: Mapped[UserID] = mapped_column(BigInteger, primary_key=True)
    uuid: Mapped[UserUUID] = mapped_column(
        Uuid, unique=True, nullable=False, default=_uuid.uuid4
    )
    username: Mapped[str] = mapped_column(String, unique=True, nullable=False)
    password: Mapped[HashedPassword] = mapped_column(String, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

    tasks: Mapped[list["TaskModel"]] = relationship(back_populates="user")


class StatusModel(Base):
    __tablename__ = "statuses"

    id: Mapped[StatusID] = mapped_column(BigInteger, primary_key=True)
    status_name: Mapped[StatusName] = mapped_column(String, unique=True, nullable=False)

    tasks: Mapped[list["TaskModel"]] = relationship(back_populates="status")


class TaskModel(Base):
    __tablename__ = "tasks"

    id: Mapped[TaskID] = mapped_column(BigInteger, primary_key=True)
    uuid: Mapped[TaskUUID] = mapped_column(
        Uuid, unique=True, nullable=False, default=_uuid.uuid4
    )
    user_id: Mapped[UserID | None] = mapped_column(
        BigInteger, ForeignKey("users.id", ondelete="SET NULL")
    )
    task_name: Mapped[str] = mapped_column(String, nullable=False)
    task_description: Mapped[str | None] = mapped_column(String)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
    due_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    current_status: Mapped[StatusID] = mapped_column(
        BigInteger, ForeignKey("statuses.id", ondelete="RESTRICT")
    )

    user: Mapped[UserModel | None] = relationship(back_populates="tasks")
    status: Mapped[StatusModel] = relationship(back_populates="tasks")
