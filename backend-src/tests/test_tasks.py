import datetime

from httpx import AsyncClient


async def _register_user(client: AsyncClient) -> int:
    """Register a unique user and return the user id."""
    import uuid

    username = f"taskuser_{uuid.uuid4().hex[:8]}"
    response = await client.post(
        "/api/auth/register",
        json={"username": username, "password": "testpass123"},
    )
    assert response.status_code == 201
    return response.json()["id"]


async def test_get_tasks(client: AsyncClient):
    user_id = await _register_user(client)

    response = await client.post(
        "/api/tasks/",
        params={"user_id": user_id},
        json={"task_name": "Test task", "task_description": "Testing task creation"},
    )
    assert response.status_code == 200

    response = await client.get("/api/tasks/", params={"user_id": user_id})
    assert response.status_code == 200

    tasks = response.json()
    assert len(tasks) == 1
    assert tasks[0]["task_name"] == "Test task"
    assert tasks[0]["task_description"] == "Testing task creation"


async def test_get_tasks_with_filters(client: AsyncClient):
    user_id = await _register_user(client)

    await client.post(
        "/api/tasks/",
        params={"user_id": user_id},
        json={
            "task_name": "Pending task",
            "task_description": "This task is pending",
            "due_date": (
                datetime.datetime.now(datetime.UTC) + datetime.timedelta(days=1)
            ).isoformat(),
        },
    )
    await client.post(
        "/api/tasks/",
        params={"user_id": user_id},
        json={
            "task_name": "Pending task 2",
            "task_description": "This task is pending",
            "due_date": (
                datetime.datetime.now(datetime.UTC) + datetime.timedelta(days=3)
            ).isoformat(),
        },
    )

    response = await client.get(
        "/api/tasks/",
        params={
            "user_id": user_id,
            "due_after": (
                datetime.datetime.now(datetime.UTC) + datetime.timedelta(days=2)
            ).isoformat(),
        },
    )

    assert response.status_code == 200

    tasks = response.json()
    assert len(tasks) == 1
    assert tasks[0]["task_name"] == "Pending task 2"


async def test_get_tasks_empty(client: AsyncClient):
    user_id = await _register_user(client)
    response = await client.get("/api/tasks/", params={"user_id": user_id})

    assert response.status_code == 200
    assert response.json() == []


async def test_create_task(client: AsyncClient):
    user_id = await _register_user(client)

    response = await client.post(
        "/api/tasks/",
        params={"user_id": user_id},
        json={"task_name": "New Task", "task_description": "This is a new task"},
    )

    assert response.status_code == 200
    task = response.json()
    assert task["task_name"] == "New Task"
    assert task["task_description"] == "This is a new task"
    assert task["current_status"] == "PENDING"


async def test_patch_task(client: AsyncClient):
    user_id = await _register_user(client)

    response = await client.post(
        "/api/tasks/",
        params={"user_id": user_id},
        json={
            "task_name": "Task to Update",
            "task_description": "This task will be updated",
        },
    )
    assert response.status_code == 200
    task_id = response.json()["id"]

    response = await client.patch(
        f"/api/tasks/{task_id}",
        params={"user_id": user_id},
        json={
            "task_name": "Updated Task Title",
            "task_description": "Updated description",
        },
    )

    assert response.status_code == 200
    updated_task = response.json()
    assert updated_task["task_name"] == "Updated Task Title"
    assert updated_task["task_description"] == "Updated description"
