import uuid as _uuid
from datetime import datetime
from typing import NewType

from sqlalchemy import BigInteger, DateTime, String, Uuid, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

UserID = NewType("UserID", int)

Password = NewType("Password", str)
HashedPassword = NewType("HashedPassword", str)


UserUUID = NewType("UserUUID", _uuid.UUID)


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
