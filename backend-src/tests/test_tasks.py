from unittest.mock import MagicMock
import pytest
from starlette.testclient import TestClient

from src.main import app
from src.db import get_db

client = TestClient(app)

@pytest.fixture
def db():
    conn = MagicMock()
    cursor = conn.cursor.return_value.__enter__.return_value
    app.dependency_overrides[get_db] = lambda: conn
    yield conn, cursor
    app.dependency_overrides.clear()

def test_get_tasks_with_filters_builds_params(db):
    conn, cursor = db
    cursor.fetchall.return_value = []

    client.get("/api/tasks/", params={"user_id": 1, "status": "pending"})

    sql, params = cursor.execute.call_args[0]
    assert "AND" in sql
    assert params == (1, "pending")

def test_create_task_success(db):
    conn, cursor = db
    cursor.fetchone.return_value = {"id": 1, "task_name": "x", "status": "pending"}

    r = client.post("/api/tasks/?user_id=1", json={"title": "x"})

    assert r.status_code == 200
    assert r.json()["id"] == 1
    conn.commit.assert_called_once()


def test_create_task_db_error_rolls_back(db):
    conn, cursor = db
    cursor.execute.side_effect = Exception("boom")

    with pytest.raises(Exception):
        client.post("/api/tasks/?user_id=1", json={"title": "x"})
    conn.rollback.assert_called()