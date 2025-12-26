from pydantic import BaseModel
from typing import Union
from app.schemas.event import EventResponse
from app.schemas.task import TaskResponse
from app.schemas.case_state import CaseStateResponse


class TimelineItem(BaseModel):
    type: str  # "event", "task", "state"
    data: Union[EventResponse, TaskResponse, CaseStateResponse]
    timestamp: str  # ISO 8601 timestamp for sorting


class TimelineResponse(BaseModel):
    items: list[TimelineItem]
    total: int

