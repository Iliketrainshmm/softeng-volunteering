from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import Optional
from datetime import datetime

import psycopg2
from psycopg2.extras import RealDictCursor

from db import get_db

router = APIRouter(prefix="/tasks")

class TaskCreate(BaseModel):
    title: str
    description: Optional[str] = None
    due_date: Optional[datetime] = None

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
        FROM task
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
        FROM task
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
        INSERT INTO task (user_id, task_name, task_description, due_at, current_status)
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