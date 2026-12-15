"""FastAPI route: task CRUD."""

from __future__ import annotations
from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ...storage.database import get_db
from ...storage.repositories.session_repo import TaskRepository
from ...api.schemas.schemas import TaskCreate, TaskResponse

router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.post("", response_model=TaskResponse, status_code=201)
def create_task(payload: TaskCreate, db: Session = Depends(get_db)):
    task = TaskRepository.create(
        db=db,
        name=payload.name,
        category=payload.category,
        description=payload.description,
        project_name=payload.project_name,
    )
    return task


@router.get("", response_model=List[TaskResponse])
def list_tasks(skip: int = 0, limit: int = 50, db: Session = Depends(get_db)):
    return TaskRepository.list_all(db, skip=skip, limit=limit)


@router.get("/{task_id}", response_model=TaskResponse)
def get_task(task_id: str, db: Session = Depends(get_db)):
    task = TaskRepository.get_by_id(db, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found.")
    return task
