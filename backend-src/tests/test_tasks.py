import datetime
import uuid
from http import HTTPStatus

from httpx import AsyncClient


async def _auth_headers(client: AsyncClient) -> dict[str, str]:
    username = f"taskuser_{uuid.uuid4().hex[:8]}"
    password = "testpass123"
    await client.post(
        "/api/auth/register", json={"username": username, "password": password}
    )
    login = await client.post(
        "/api/auth/login", json={"username": username, "password": password}
    )
    return {"Authorization": f"Bearer {login.json()['access_token']}"}


async def test_get_tasks(client: AsyncClient):
    headers = await _auth_headers(client)

    response = await client.post(
        "/api/tasks/",
        headers=headers,
        json={"task_name": "Test task", "task_description": "Testing task creation"},
    )
    assert response.status_code == HTTPStatus.OK

    response = await client.get("/api/tasks/", headers=headers)
    assert response.status_code == HTTPStatus.OK

    tasks = response.json()
    assert len(tasks) == 1
    assert tasks[0]["task_name"] == "Test task"
    assert tasks[0]["task_description"] == "Testing task creation"


async def test_get_tasks_with_filters(client: AsyncClient):
    headers = await _auth_headers(client)

    await client.post(
        "/api/tasks/",
        headers=headers,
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
        headers=headers,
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
        headers=headers,
        params={
            "due_after": (
                datetime.datetime.now(datetime.UTC) + datetime.timedelta(days=2)
            ).isoformat(),
        },
    )

    assert response.status_code == HTTPStatus.OK

    tasks = response.json()
    assert len(tasks) == 1
    assert tasks[0]["task_name"] == "Pending task 2"


async def test_get_tasks_empty(client: AsyncClient):
    headers = await _auth_headers(client)
    response = await client.get("/api/tasks/", headers=headers)

    assert response.status_code == HTTPStatus.OK
    assert response.json() == []


async def test_create_task(client: AsyncClient):
    headers = await _auth_headers(client)

    response = await client.post(
        "/api/tasks/",
        headers=headers,
        json={"task_name": "New Task", "task_description": "This is a new task"},
    )

    assert response.status_code == HTTPStatus.OK
    task = response.json()
    assert task["task_name"] == "New Task"
    assert task["task_description"] == "This is a new task"
    assert task["current_status"] == "PENDING"


async def test_patch_task(client: AsyncClient):
    headers = await _auth_headers(client)

    response = await client.post(
        "/api/tasks/",
        headers=headers,
        json={
            "task_name": "Task to Update",
            "task_description": "This task will be updated",
        },
    )
    assert response.status_code == HTTPStatus.OK
    task_uuid = response.json()["uuid"]

    response = await client.patch(
        f"/api/tasks/{task_uuid}",
        headers=headers,
        json={
            "task_name": "Updated Task Title",
            "task_description": "Updated description",
        },
    )

    assert response.status_code == HTTPStatus.OK
    updated_task = response.json()
    assert updated_task["task_name"] == "Updated Task Title"
    assert updated_task["task_description"] == "Updated description"
