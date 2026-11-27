from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import Optional, Literal
from datetime import datetime

from psycopg2.extras import RealDictCursor

from src.db import get_db

router = APIRouter(prefix="/tasks")

class TaskCreate(BaseModel):
    task_name: str
    task_description: Optional[str] = None
    due_date: Optional[datetime] = None

class TaskUpdate(BaseModel):
    task_name: Optional[str] = None
    task_description: Optional[str] = None
    due_date: Optional[datetime] = None
    current_status: Optional[Literal["PENDING", "IN_PROGRESS", "COMPLETED"]] = None

@router.get("/")
def get_tasks(
    user_id: int, # For when authentication is implemented
    current_status:Optional[Literal["PENDING", "IN_PROGRESS", "COMPLETED"]] = None,
    due_before: Optional[datetime] = None,
    due_after: Optional[datetime] = None,
    conn = Depends(get_db)
):
    query = """
        SELECT
            tasks.id,
            tasks.user_id,
            tasks.task_name,
            tasks.task_description,
            tasks.created_at,
            tasks.due_at,
            statuses.status_name AS current_status
        FROM tasks
        LEFT JOIN statuses
            ON tasks.current_status = statuses.id
        WHERE tasks.user_id = %s
    """
    params = [user_id]

    if current_status is not None:
        query += " AND statuses.status_name = %s"
        params.append(current_status)

    if due_before is not None:
        query += " AND tasks.due_at < %s"
        params.append(due_before)

    if due_after is not None:
        query += " AND tasks.due_at > %s"
        params.append(due_after)

    query += " ORDER BY tasks.created_at DESC"

    with conn.cursor(cursor_factory=RealDictCursor) as cursor:
        cursor.execute(query, tuple(params))
        tasks = cursor.fetchall()

    return tasks

@router.post("/")
def create_task(
    task: TaskCreate,
    user_id: int,  # Temporary until authentication
    conn=Depends(get_db)
):
    query = """
        WITH inserted AS (
            INSERT INTO tasks (
                user_id,
                task_name,
                task_description,
                due_at,
                current_status
            )
            VALUES (
                %s, 
                COALESCE(%s, ''),
                COALESCE(%s, ''),
                COALESCE(%s, NOW()),
                (SELECT id FROM statuses
                 WHERE status_name = 'PENDING' LIMIT 1)
            )
            RETURNING *
        )
        SELECT
            inserted.id,
            inserted.user_id,
            inserted.task_name,
            inserted.task_description,
            inserted.created_at,
            inserted.due_at,
            statuses.status_name AS current_status
        FROM inserted
        LEFT JOIN statuses
            ON inserted.current_status = statuses.id
    """

    try:
        with conn.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute(query, (
                user_id,
                task.task_name,
                task.task_description,
                task.due_date
            ))
            new_task = cursor.fetchone()

        if new_task is None:
            conn.rollback()
            raise HTTPException(
                status_code=400,
                detail="Failed to create task"
            )

        conn.commit()
        return new_task
    except HTTPException:
        raise
    except Exception:
        conn.rollback()
        raise

@router.patch("/{task_id}")
def update_task(
    task_id: int,
    task: TaskUpdate,
    user_id: int,  # Temporary until authentication
    conn=Depends(get_db)
):
    query = """
        WITH updated AS (
            UPDATE tasks
            SET
                task_name = COALESCE(%s, task_name),
                task_description = COALESCE(%s, task_description),
                due_at = COALESCE(%s, due_at),
                current_status = COALESCE(
                    (SELECT id FROM statuses
                     WHERE status_name = %s),
                    current_status
                )
            WHERE id = %s AND user_id = %s
            RETURNING *
        )
        SELECT
            updated.id,
            updated.user_id,
            updated.task_name,
            updated.task_description,
            updated.created_at,
            updated.due_at,
            statuses.status_name AS current_status
        FROM updated
        LEFT JOIN statuses
            ON updated.current_status = statuses.id
    """

    try:
        with conn.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute(query, (
                task.task_name,
                task.task_description,
                task.due_date,
                task.current_status,
                task_id,
                user_id
            ))

            updated_task = cursor.fetchone()

        if updated_task is None:
            conn.rollback()
            raise HTTPException(
                status_code=404,
                detail="Task not found"
            )

        conn.commit()
        return updated_task

    except HTTPException:
        raise
    except Exception:
        conn.rollback()
        raise
