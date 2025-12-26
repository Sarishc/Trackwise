from pydantic import BaseModel, ConfigDict
from typing import Optional, Any
from datetime import datetime
from uuid import UUID
from app.models.enums import EventKind


class EventResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id: UUID
    case_id: UUID
    kind: EventKind
    message: str
    data: Optional[dict[str, Any]] = None
    created_at: datetime

