import uuid
from datetime import UTC, datetime, timedelta

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.auth.auth import (
    create_user,
    get_user_from_username,
    get_user_from_uuid,
    hash_password,
)
from src.api.tasks.tasks import (
    create_task,
    get_status_id,
    get_task,
    get_user_tasks,
    update_task,
)
from src.db import DBIntegrityError, Password, StatusID, StatusName, TaskUUID, UserUUID

TEST_USERNAME: str = "rem"
TEST_PASSWORD: Password = Password("password123")


async def test_create_user(db: AsyncSession):
    hashed = hash_password(TEST_PASSWORD)
    user = await create_user(db, TEST_USERNAME, hashed)

    assert user.id is not None
    assert user.username == TEST_USERNAME
    assert user.uuid is not None


async def test_create_user_duplicate_username(db: AsyncSession):
    hashed = hash_password(TEST_PASSWORD)
    await create_user(db, TEST_USERNAME, hashed)

    with pytest.raises(DBIntegrityError):
        await create_user(db, TEST_USERNAME, hashed)


async def test_get_user_from_username_found(db: AsyncSession):
    hashed = hash_password(TEST_PASSWORD)
    await create_user(db, TEST_USERNAME, hashed)

    result = await get_user_from_username(db, TEST_USERNAME)
    assert result is not None
    assert result.username == TEST_USERNAME


async def test_get_user_from_username_not_found(db: AsyncSession):
    result = await get_user_from_username(db, "nonexistent")
    assert result is None


async def test_get_user_from_uuid_found(db: AsyncSession):
    hashed = hash_password(TEST_PASSWORD)
    user = await create_user(db, TEST_USERNAME, hashed)

    result = await get_user_from_uuid(db, user.uuid)
    assert result is not None
    assert result.username == TEST_USERNAME
    assert result.id == user.id


async def test_get_user_from_uuid_not_found(db: AsyncSession):
    result = await get_user_from_uuid(db, UserUUID(uuid.uuid4()))
    assert result is None


async def test_get_status_id_found(db: AsyncSession):
    status_id = await get_status_id(db, StatusName("PENDING"))
    assert status_id is not None


async def test_get_status_id_not_found(db: AsyncSession):
    status_id = await get_status_id(db, StatusName("NONEXISTENT"))
    assert status_id is None


async def _make_user(db: AsyncSession, username: str = TEST_USERNAME):
    hashed = hash_password(TEST_PASSWORD)
    return await create_user(db, username, hashed)


async def _get_status(db: AsyncSession, name: str = "PENDING") -> StatusID:
    status_id = await get_status_id(db, StatusName(name))
    assert status_id is not None
    return status_id


async def test_create_task(db: AsyncSession):
    user = await _make_user(db)
    status_id = await _get_status(db)

    task = await create_task(
        db,
        user_id=user.id,
        task_name="My task",
        task_description="A description",
        due_at=None,
        status_id=status_id,
    )

    assert task.id is not None
    assert task.task_name == "My task"
    assert task.task_description == "A description"
    assert task.user_id == user.id
    assert task.current_status == status_id
    assert task.status.status_name == "PENDING"


async def test_create_task_with_due_date(db: AsyncSession):
    user = await _make_user(db)
    status_id = await _get_status(db)
    due = datetime.now(UTC) + timedelta(days=7)

    task = await create_task(
        db,
        user_id=user.id,
        task_name="Due task",
        task_description="Has a deadline",
        due_at=due,
        status_id=status_id,
    )

    assert task.due_at is not None


async def test_get_task_found(db: AsyncSession):
    user = await _make_user(db)
    status_id = await _get_status(db)
    created = await create_task(
        db,
        user_id=user.id,
        task_name="Findable",
        task_description="desc",
        due_at=None,
        status_id=status_id,
    )

    result = await get_task(db, created.uuid, user.id)
    assert result is not None
    assert result.id == created.id
    assert result.task_name == "Findable"


async def test_get_task_not_found(db: AsyncSession):
    user = await _make_user(db)
    result = await get_task(db, TaskUUID(uuid.uuid4()), user.id)
    assert result is None


async def test_get_task_wrong_user(db: AsyncSession):
    user1 = await _make_user(db, "owner1")
    user2 = await _make_user(db, "owner2")
    status_id = await _get_status(db)

    task = await create_task(
        db,
        user_id=user1.id,
        task_name="Private",
        task_description="desc",
        due_at=None,
        status_id=status_id,
    )

    result = await get_task(db, task.uuid, user2.id)
    assert result is None


async def test_get_user_tasks(db: AsyncSession):
    user = await _make_user(db)
    status_id = await _get_status(db)

    await create_task(db, user.id, "Task 1", "desc1", None, status_id)
    await create_task(db, user.id, "Task 2", "desc2", None, status_id)

    tasks = await get_user_tasks(db, user_id=user.id)
    assert len(tasks) == 2
    assert tasks[0].task_name == "Task 2"
    assert tasks[1].task_name == "Task 1"


async def test_get_user_tasks_empty(db: AsyncSession):
    user = await _make_user(db)
    tasks = await get_user_tasks(db, user_id=user.id)
    assert tasks == []


async def test_get_user_tasks_filter_by_status(db: AsyncSession):
    user = await _make_user(db)
    pending_id = await _get_status(db)
    completed_id = await _get_status(db, "COMPLETED")

    await create_task(db, user.id, "Pending task", "desc", None, pending_id)
    await create_task(db, user.id, "Done task", "desc", None, completed_id)

    pending = await get_user_tasks(db, user.id, current_status=StatusName("PENDING"))
    assert len(pending) == 1
    assert pending[0].task_name == "Pending task"

    completed = await get_user_tasks(
        db, user.id, current_status=StatusName("COMPLETED")
    )
    assert len(completed) == 1
    assert completed[0].task_name == "Done task"


async def test_get_user_tasks_filter_by_due_date(db: AsyncSession):
    user = await _make_user(db)
    status_id = await _get_status(db)
    now = datetime.now(UTC)

    await create_task(db, user.id, "Soon", "desc", now + timedelta(days=1), status_id)
    await create_task(db, user.id, "Later", "desc", now + timedelta(days=5), status_id)

    before = await get_user_tasks(db, user.id, due_before=now + timedelta(days=3))
    assert len(before) == 1
    assert before[0].task_name == "Soon"

    after = await get_user_tasks(db, user.id, due_after=now + timedelta(days=3))
    assert len(after) == 1
    assert after[0].task_name == "Later"


async def test_get_user_tasks_does_not_return_other_users(db: AsyncSession):
    user1 = await _make_user(db, "user_a")
    user2 = await _make_user(db, "user_b")
    status_id = await _get_status(db)

    await create_task(db, user1.id, "User1 task", "desc", None, status_id)
    await create_task(db, user2.id, "User2 task", "desc", None, status_id)

    tasks = await get_user_tasks(db, user_id=user1.id)
    assert len(tasks) == 1
    assert tasks[0].task_name == "User1 task"


async def test_update_task_name(db: AsyncSession):
    user = await _make_user(db)
    status_id = await _get_status(db)
    task = await create_task(db, user.id, "Original", "desc", None, status_id)

    updated = await update_task(db, task, task_name="Renamed")
    assert updated.task_name == "Renamed"
    assert updated.task_description == "desc"  # unchanged


async def test_update_task_description(db: AsyncSession):
    user = await _make_user(db)
    status_id = await _get_status(db)
    task = await create_task(db, user.id, "Task", "old desc", None, status_id)

    updated = await update_task(db, task, task_description="new desc")
    assert updated.task_description == "new desc"
    assert updated.task_name == "Task"  # unchanged


async def test_update_task_status(db: AsyncSession):
    user = await _make_user(db)
    pending_id = await _get_status(db)
    completed_id = await _get_status(db, "COMPLETED")
    task = await create_task(db, user.id, "Task", "desc", None, pending_id)

    updated = await update_task(db, task, status_id=completed_id)
    assert updated.current_status == completed_id
    assert updated.status.status_name == "COMPLETED"


async def test_update_task_due_date(db: AsyncSession):
    user = await _make_user(db)
    status_id = await _get_status(db)
    task = await create_task(db, user.id, "Task", "desc", None, status_id)
    new_due = datetime.now(UTC) + timedelta(days=14)

    updated = await update_task(db, task, due_at=new_due)
    assert updated.due_at is not None


async def test_update_task_no_changes(db: AsyncSession):
    user = await _make_user(db)
    status_id = await _get_status(db)
    task = await create_task(db, user.id, "Task", "desc", None, status_id)

    updated = await update_task(db, task)
    assert updated.task_name == "Task"
    assert updated.task_description == "desc"
