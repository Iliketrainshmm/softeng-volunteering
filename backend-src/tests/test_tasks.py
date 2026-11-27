import datetime


def test_get_tasks(real_client):
    response = real_client.post(
        "/api/tasks/",
        params={"user_id": 1},
        json={"task_name": "Test task", "task_description": "Testing task creation"},
    )

    assert response.status_code == 200

    response = real_client.get("/api/tasks/", params={"user_id": 1})

    assert response.status_code == 200

    tasks = response.json()
    assert len(tasks) == 1
    assert tasks[0]["task_name"] == "Test task"
    assert tasks[0]["task_description"] == "Testing task creation"


def test_get_tasks_with_filters(real_client):
    real_client.post(
        "/api/tasks/",
        params={"user_id": 1},
        json={
            "task_name": "Pending task",
            "task_description": "This task is pending",
            "due_date": (
                datetime.datetime.now() + datetime.timedelta(days=1)
            ).isoformat(),
        },
    )
    real_client.post(
        "/api/tasks/",
        params={"user_id": 1},
        json={
            "task_name": "Pending task 2",
            "task_description": "This task is pending",
            "due_date": (
                datetime.datetime.now() + datetime.timedelta(days=3)
            ).isoformat(),
        },
    )

    response = real_client.get(
        "/api/tasks/",
        params={
            "user_id": 1,
            "due_after": (
                datetime.datetime.now() + datetime.timedelta(days=2)
            ).isoformat(),
        },
    )

    assert response.status_code == 200

    tasks = response.json()
    print(tasks)
    assert len(tasks) == 1
    assert tasks[0]["task_name"] == "Pending task 2"


def test_get_tasks_empty(real_client):
    response = real_client.get("/api/tasks/", params={"user_id": 1})

    assert response.status_code == 200
    assert response.json() == []


def test_create_task(real_client):
    response = real_client.post(
        "/api/tasks/",
        params={"user_id": 1},
        json={"task_name": "New Task", "task_description": "This is a new task"},
    )

    assert response.status_code == 200
    task = response.json()
    print(task)
    assert task["task_name"] == "New Task"
    assert task["task_description"] == "This is a new task"
    assert task["current_status"] == "PENDING"


def test_patch_task(real_client):
    response = real_client.post(
        "/api/tasks/",
        params={"user_id": 1},
        json={
            "task_name": "Task to Update",
            "task_description": "This task will be updated",
        },
    )
    assert response.status_code == 200
    task_id = response.json()["id"]

    response = real_client.patch(
        f"/api/tasks/{task_id}",
        params={"user_id": 1},
        json={
            "task_name": "Updated Task Title",
            "task_description": "Updated description",
        },
    )

    assert response.status_code == 200
    updated_task = response.json()
    assert updated_task["task_name"] == "Updated Task Title"
    assert updated_task["task_description"] == "Updated description"
