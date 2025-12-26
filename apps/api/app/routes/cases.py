from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import desc, or_, func
from typing import Optional
from uuid import UUID
import math
from datetime import datetime

from app.db.session import get_db
from app.models.case import Case
from app.models.event import Event
from app.models.task import Task
from app.models.case_state import CaseState
from app.models.enums import CaseStatus, CaseType, Priority, EventKind, StateStatus
from app.schemas.case import CaseCreate, CaseUpdate, CaseResponse, CaseListResponse
from app.schemas.task import TaskCreate, TaskResponse
from app.schemas.case_state import CaseStateCreate, CaseStateResponse
from app.schemas.timeline import TimelineResponse, TimelineItem

router = APIRouter(prefix="/cases", tags=["cases"])


# Helper function to get demo user ID (replace with actual auth later)
def get_current_user_id() -> UUID:
    # For now, return a fixed UUID. In production, extract from JWT token
    return UUID("00000000-0000-0000-0000-000000000001")


@router.post("", response_model=CaseResponse, status_code=201)
def create_case(
    case_in: CaseCreate,
    db: Session = Depends(get_db)
):
    """Create a new case"""
    user_id = get_current_user_id()
    
    case = Case(
        user_id=user_id,
        title=case_in.title,
        type=case_in.type,
        priority=case_in.priority,
        merchant_name=case_in.merchant_name,
        external_refs=case_in.external_refs or {},
        metadata=case_in.metadata or {},
        status=CaseStatus.OPEN
    )
    
    db.add(case)
    db.flush()
    
    # Create initial event
    event = Event(
        case_id=case.id,
        kind=EventKind.CREATED,
        message=f"Case created: {case.title}",
        data={"case_type": case.type.value}
    )
    db.add(event)
    
    db.commit()
    db.refresh(case)
    
    return case


@router.get("", response_model=CaseListResponse)
def list_cases(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    status: Optional[CaseStatus] = None,
    type: Optional[CaseType] = None,
    priority: Optional[Priority] = None,
    search: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """List cases with pagination and filters"""
    user_id = get_current_user_id()
    
    query = db.query(Case).filter(Case.user_id == user_id)
    
    # Apply filters
    if status:
        query = query.filter(Case.status == status)
    if type:
        query = query.filter(Case.type == type)
    if priority:
        query = query.filter(Case.priority == priority)
    if search:
        query = query.filter(
            or_(
                Case.title.ilike(f"%{search}%"),
                Case.merchant_name.ilike(f"%{search}%")
            )
        )
    
    # Get total count
    total = query.count()
    
    # Apply pagination
    query = query.order_by(desc(Case.created_at))
    query = query.offset((page - 1) * page_size).limit(page_size)
    
    cases = query.all()
    
    total_pages = math.ceil(total / page_size) if total > 0 else 0
    
    return CaseListResponse(
        items=cases,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages
    )


@router.get("/{case_id}", response_model=CaseResponse)
def get_case(
    case_id: UUID,
    db: Session = Depends(get_db)
):
    """Get a single case by ID"""
    user_id = get_current_user_id()
    
    case = db.query(Case).filter(
        Case.id == case_id,
        Case.user_id == user_id
    ).first()
    
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")
    
    return case


@router.patch("/{case_id}", response_model=CaseResponse)
def update_case(
    case_id: UUID,
    case_in: CaseUpdate,
    db: Session = Depends(get_db)
):
    """Update a case"""
    user_id = get_current_user_id()
    
    case = db.query(Case).filter(
        Case.id == case_id,
        Case.user_id == user_id
    ).first()
    
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")
    
    # Track changes for audit
    changes = {}
    update_data = case_in.model_dump(exclude_unset=True)
    
    for field, value in update_data.items():
        if value is not None:
            old_value = getattr(case, field)
            if old_value != value:
                changes[field] = {"from": str(old_value), "to": str(value)}
                setattr(case, field, value)
    
    if changes:
        # Create update event
        event = Event(
            case_id=case.id,
            kind=EventKind.UPDATED,
            message=f"Case updated",
            data={"changes": changes}
        )
        db.add(event)
    
    db.commit()
    db.refresh(case)
    
    return case


@router.delete("/{case_id}", status_code=204)
def delete_case(
    case_id: UUID,
    db: Session = Depends(get_db)
):
    """Delete a case"""
    user_id = get_current_user_id()
    
    case = db.query(Case).filter(
        Case.id == case_id,
        Case.user_id == user_id
    ).first()
    
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")
    
    db.delete(case)
    db.commit()
    
    return None


@router.get("/{case_id}/timeline", response_model=TimelineResponse)
def get_case_timeline(
    case_id: UUID,
    db: Session = Depends(get_db)
):
    """Get case timeline with events, tasks, and states"""
    user_id = get_current_user_id()
    
    # Verify case exists and belongs to user
    case = db.query(Case).filter(
        Case.id == case_id,
        Case.user_id == user_id
    ).first()
    
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")
    
    # Get all events
    events = db.query(Event).filter(Event.case_id == case_id).all()
    
    # Get all tasks
    tasks = db.query(Task).filter(Task.case_id == case_id).all()
    
    # Get all states
    states = db.query(CaseState).filter(CaseState.case_id == case_id).all()
    
    # Combine into timeline items
    timeline_items = []
    
    for event in events:
        timeline_items.append(TimelineItem(
            type="event",
            data=event,
            timestamp=event.created_at.isoformat()
        ))
    
    for task in tasks:
        timeline_items.append(TimelineItem(
            type="task",
            data=task,
            timestamp=task.created_at.isoformat()
        ))
    
    for state in states:
        timeline_items.append(TimelineItem(
            type="state",
            data=state,
            timestamp=state.started_at.isoformat()
        ))
    
    # Sort by timestamp, newest first
    timeline_items.sort(key=lambda x: x.timestamp, reverse=True)
    
    return TimelineResponse(
        items=timeline_items,
        total=len(timeline_items)
    )


@router.post("/{case_id}/tasks", response_model=TaskResponse, status_code=201)
def create_task(
    case_id: UUID,
    task_in: TaskCreate,
    db: Session = Depends(get_db)
):
    """Create a new task for a case"""
    user_id = get_current_user_id()
    
    # Verify case exists and belongs to user
    case = db.query(Case).filter(
        Case.id == case_id,
        Case.user_id == user_id
    ).first()
    
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")
    
    task = Task(
        case_id=case_id,
        title=task_in.title,
        due_at=task_in.due_at,
        payload=task_in.payload or {}
    )
    
    db.add(task)
    db.flush()
    
    # Create event
    event = Event(
        case_id=case_id,
        kind=EventKind.TASK_CREATED,
        message=f"Task created: {task.title}",
        data={"task_id": str(task.id)}
    )
    db.add(event)
    
    db.commit()
    db.refresh(task)
    
    return task


@router.post("/{case_id}/states", response_model=CaseStateResponse, status_code=201)
def create_state(
    case_id: UUID,
    state_in: CaseStateCreate,
    db: Session = Depends(get_db)
):
    """Create a new state for a case (auto-completes previous active state)"""
    user_id = get_current_user_id()
    
    # Verify case exists and belongs to user
    case = db.query(Case).filter(
        Case.id == case_id,
        Case.user_id == user_id
    ).first()
    
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")
    
    # Complete any active states
    active_states = db.query(CaseState).filter(
        CaseState.case_id == case_id,
        CaseState.state_status == StateStatus.ACTIVE
    ).all()
    
    for active_state in active_states:
        active_state.state_status = StateStatus.COMPLETED
        active_state.ended_at = datetime.utcnow()
    
    # Create new state
    state = CaseState(
        case_id=case_id,
        state_key=state_in.state_key,
        notes=state_in.notes,
        state_status=StateStatus.ACTIVE
    )
    
    db.add(state)
    db.flush()
    
    # Create event
    event = Event(
        case_id=case_id,
        kind=EventKind.STATE_CHANGED,
        message=f"State changed to: {state.state_key}",
        data={"state_id": str(state.id), "state_key": state.state_key}
    )
    db.add(event)
    
    db.commit()
    db.refresh(state)
    
    return state

