from pydantic import BaseModel, Field
from datetime import datetime, date
from typing import Optional
from app.schemas.user import UserOut
from app.schemas.enums import TaskStatus


class TaskCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    description: Optional[str] = Field(default=None, max_length=5000)
    status: TaskStatus = TaskStatus.todo
    due_date: Optional[date] = None
    assignee_id: Optional[int] = None
    project_id: int

    model_config = {"use_enum_values": True}


class TaskUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=1, max_length=200)
    description: Optional[str] = Field(default=None, max_length=5000)
    status: Optional[TaskStatus] = None
    due_date: Optional[date] = None
    assignee_id: Optional[int] = None

    model_config = {"use_enum_values": True}


class TaskOut(BaseModel):
    id: int
    title: str
    description: Optional[str]
    status: str
    due_date: Optional[date]
    project_id: int
    assignee_id: Optional[int]
    created_by: int
    created_at: datetime
    assignee: Optional[UserOut] = None

    model_config = {"from_attributes": True}
