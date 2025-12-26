from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from uuid import UUID

from app.db.session import get_db
from app.models.task import Task
from app.models.case import Case
from app.models.event import Event
from app.models.enums import EventKind
from app.schemas.task import TaskUpdate, TaskResponse

router = APIRouter(prefix="/tasks", tags=["tasks"])


# Helper function to get demo user ID (replace with actual auth later)
def get_current_user_id() -> UUID:
    return UUID("00000000-0000-0000-0000-000000000001")


@router.patch("/{task_id}", response_model=TaskResponse)
def update_task(
    task_id: UUID,
    task_in: TaskUpdate,
    db: Session = Depends(get_db)
):
    """Update a task"""
    user_id = get_current_user_id()
    
    # Get task and verify ownership through case
    task = db.query(Task).filter(Task.id == task_id).first()
    
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    # Verify user owns the case
    case = db.query(Case).filter(
        Case.id == task.case_id,
        Case.user_id == user_id
    ).first()
    
    if not case:
        raise HTTPException(status_code=404, detail="Task not found")
    
    # Track changes
    changes = {}
    update_data = task_in.model_dump(exclude_unset=True)
    
    for field, value in update_data.items():
        if value is not None:
            old_value = getattr(task, field)
            if old_value != value:
                changes[field] = {"from": str(old_value), "to": str(value)}
                setattr(task, field, value)
    
    if changes:
        # Create event for task update
        event = Event(
            case_id=task.case_id,
            kind=EventKind.UPDATED,
            message=f"Task updated: {task.title}",
            data={"task_id": str(task.id), "changes": changes}
        )
        db.add(event)
    
    db.commit()
    db.refresh(task)
    
    return task


@router.delete("/{task_id}", status_code=204)
def delete_task(
    task_id: UUID,
    db: Session = Depends(get_db)
):
    """Delete a task"""
    user_id = get_current_user_id()
    
    # Get task and verify ownership through case
    task = db.query(Task).filter(Task.id == task_id).first()
    
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    # Verify user owns the case
    case = db.query(Case).filter(
        Case.id == task.case_id,
        Case.user_id == user_id
    ).first()
    
    if not case:
        raise HTTPException(status_code=404, detail="Task not found")
    
    db.delete(task)
    db.commit()
    
    return None

