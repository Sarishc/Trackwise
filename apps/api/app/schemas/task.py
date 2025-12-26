from pydantic import BaseModel, ConfigDict
from typing import Optional, Any
from datetime import datetime
from uuid import UUID
from app.models.enums import TaskStatus


class TaskBase(BaseModel):
    title: str
    due_at: Optional[datetime] = None
    payload: Optional[dict[str, Any]] = None


class TaskCreate(TaskBase):
    pass


class TaskUpdate(BaseModel):
    title: Optional[str] = None
    status: Optional[TaskStatus] = None
    due_at: Optional[datetime] = None
    payload: Optional[dict[str, Any]] = None


class TaskResponse(TaskBase):
    model_config = ConfigDict(from_attributes=True)
    
    id: UUID
    case_id: UUID
    status: TaskStatus
    created_at: datetime
    updated_at: datetime

