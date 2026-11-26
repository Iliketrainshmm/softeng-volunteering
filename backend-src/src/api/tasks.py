from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import Optional
from datetime import datetime

from psycopg2.extras import RealDictCursor

from db import get_db

router = APIRouter(prefix="/tasks")

class TaskGet(BaseModel):
    id: int
    user_id: int
    title: str
    description: Optional[str] = None
    created_at: datetime
    due_date: Optional[datetime] = None
    status: Optional[str] = None

class TaskCreate(BaseModel):
    title: str
    description: Optional[str] = None
    due_date: Optional[datetime] = None

class TaskUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    due_date: Optional[datetime] = None
    status: Optional[str] = None

@router.get("/")
def get_tasks(
    user_id: int, # For when authentication is implemented
    status: Optional[str] = None,
    due_before: Optional[datetime] = None,
    due_after: Optional[datetime] = None,
    conn = Depends(get_db)
):
    cursor = conn.cursor(cursor_factory=RealDictCursor)
    query = """
        SELECT
            task.id,
            task.user_id,
            task.task_name,
            task.task_description,
            task.created_at,
            task.due_at,
            statuses.status_name AS status
        FROM tasks
        LEFT JOIN statuses
            ON task.current_status = statuses.id
        WHERE task.user_id = %s
    """
    params = [user_id]

    if status:
        query += " AND status = %s"
        params.append(status)

    if due_before:
        query += " AND due_date < %s"
        params.append(due_before)

    if due_after:
        query += " AND due_date > %s"
        params.append(due_after)

    cursor.execute(query, tuple(params))
    tasks = cursor.fetchall()
    cursor.close()
    return tasks

@router.get("/{task_id}")
def get_task(
    user_id: int, # For when authentication is implemented
    task_id: int, 
    conn = Depends(get_db)
):
    cursor = conn.cursor(cursor_factory=RealDictCursor)
    cursor.execute(
        """
        SELECT
            task.id,
            task.user_id,
            task.task_name,
            task.task_description,
            task.created_at,
            task.due_at,
            statuses.status_name AS status
        FROM tasks
        LEFT JOIN statuses
            ON task.current_status = statuses.id
        WHERE task.user_id = %s AND task.id = %s
        """,
        (user_id, task_id)
    )
    task = cursor.fetchone()
    cursor.close()

    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    return task

@router.post("/")
def create_task(
    user_id: int, # For when authentication is implemented
    task: TaskCreate,
    conn = Depends(get_db)
):
    cursor = conn.cursor(cursor_factory=RealDictCursor)
    cursor.execute(
        """
        INSERT INTO tasks (user_id, task_name, task_description, due_at, current_status)
        VALUES (
            %s, %s, %s,
            COALESCE(%s, NOW()),
            (SELECT id FROM statuses WHERE status_name = 'in_progress' LIMIT 1)
        )
        RETURNING *
        """,
        (user_id, task.title, task.description, task.due_date)
    )

    new_task = cursor.fetchone()
    conn.commit()
    cursor.close()

    return new_task

@router.put("/{task_id}")
def update_task(
    task_id: int,
    task: TaskUpdate,
    user_id: int,
    conn=Depends(get_db)
):
    query = """
        UPDATE task
        SET
            task_name = COALESCE(%s, task_name),
            task_description = COALESCE(%s, task_description),
            due_at = COALESCE(%s, due_at),
            current_status = COALESCE(
                (SELECT id FROM statuses WHERE status_name = %s),
                current_status
            )
        WHERE id = %s AND user_id = %s
        RETURNING *
    """

    with conn.cursor(cursor_factory=RealDictCursor) as cur:
        cur.execute(query, (
            task.title,
            task.description,
            task.due_date,
            task.status,
            task_id,
            user_id
        ))

        updated_task = cur.fetchone()

    if updated_task is None:
        conn.rollback()
        raise HTTPException(status_code=404, detail="Task not found")

    conn.commit()

    return updated_task