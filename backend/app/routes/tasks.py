from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List
from datetime import date
from app.core.database import get_db
from app.models.user import User
from app.models.project import Project
from app.models.project_member import ProjectMember
from app.models.task import Task
from app.schemas.task import TaskCreate, TaskUpdate, TaskOut
from app.auth.jwt import get_current_user

router = APIRouter(prefix="/api/tasks", tags=["Tasks"])


def require_project_member(project_id: int, user: User, db: Session):
    member = db.query(ProjectMember).filter(
        ProjectMember.project_id == project_id,
        ProjectMember.user_id == user.id
    ).first()
    if not member:
        raise HTTPException(status_code=403, detail="Not a member of this project")
    return member


def validate_assignee(assignee_id, project_id: int, db: Session):
    """An assignee must be a member of the task's project."""
    if assignee_id is None:
        return
    member = db.query(ProjectMember).filter(
        ProjectMember.project_id == project_id,
        ProjectMember.user_id == assignee_id,
    ).first()
    if not member:
        raise HTTPException(
            status_code=400, detail="Assignee must be a member of the project"
        )


@router.post("/", response_model=TaskOut, status_code=201)
def create_task(payload: TaskCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    require_project_member(payload.project_id, current_user, db)
    validate_assignee(payload.assignee_id, payload.project_id, db)
    task = Task(
        title=payload.title,
        description=payload.description,
        status=payload.status,
        due_date=payload.due_date,
        project_id=payload.project_id,
        assignee_id=payload.assignee_id,
        created_by=current_user.id
    )
    db.add(task)
    db.commit()
    db.refresh(task)
    return task


@router.get("/my", response_model=List[TaskOut])
def get_my_tasks(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=100),
):
    return (
        db.query(Task)
        .filter(Task.assignee_id == current_user.id)
        .offset(skip)
        .limit(limit)
        .all()
    )


@router.get("/my/overdue", response_model=List[TaskOut])
def get_overdue_tasks(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=100),
):
    return (
        db.query(Task)
        .filter(
            Task.assignee_id == current_user.id,
            Task.due_date < date.today(),
            Task.status != "done",
        )
        .offset(skip)
        .limit(limit)
        .all()
    )


@router.get("/project/{project_id}", response_model=List[TaskOut])
def get_project_tasks(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=100),
):
    require_project_member(project_id, current_user, db)
    return (
        db.query(Task)
        .filter(Task.project_id == project_id)
        .offset(skip)
        .limit(limit)
        .all()
    )


@router.get("/{task_id}", response_model=TaskOut)
def get_task(task_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    require_project_member(task.project_id, current_user, db)
    return task


@router.put("/{task_id}", response_model=TaskOut)
def update_task(task_id: int, payload: TaskUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    require_project_member(task.project_id, current_user, db)

    data = payload.model_dump(exclude_unset=True)
    if "assignee_id" in data:
        validate_assignee(data["assignee_id"], task.project_id, db)
    for field, value in data.items():
        setattr(task, field, value)

    db.commit()
    db.refresh(task)
    return task


@router.delete("/{task_id}", status_code=204)
def delete_task(task_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    member = require_project_member(task.project_id, current_user, db)
    if member.role != "admin" and task.created_by != current_user.id:
        raise HTTPException(status_code=403, detail="Only admins or task creator can delete")
    db.delete(task)
    db.commit()
