from pydantic import BaseModel, ConfigDict
from typing import Optional
from datetime import datetime
from uuid import UUID
from app.models.enums import StateStatus


class CaseStateBase(BaseModel):
    state_key: str
    notes: Optional[str] = None


class CaseStateCreate(CaseStateBase):
    pass


class CaseStateResponse(CaseStateBase):
    model_config = ConfigDict(from_attributes=True)
    
    id: UUID
    case_id: UUID
    state_status: StateStatus
    started_at: datetime
    ended_at: Optional[datetime] = None

