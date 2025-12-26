from pydantic import BaseModel, ConfigDict
from typing import Optional, Any
from datetime import datetime
from uuid import UUID
from app.models.enums import CaseType, CaseStatus, Priority


class CaseBase(BaseModel):
    title: str
    type: CaseType
    priority: Priority = Priority.MEDIUM
    merchant_name: Optional[str] = None
    external_refs: Optional[dict[str, Any]] = None
    metadata: Optional[dict[str, Any]] = None


class CaseCreate(CaseBase):
    pass


class CaseUpdate(BaseModel):
    title: Optional[str] = None
    type: Optional[CaseType] = None
    status: Optional[CaseStatus] = None
    priority: Optional[Priority] = None
    merchant_name: Optional[str] = None
    external_refs: Optional[dict[str, Any]] = None
    metadata: Optional[dict[str, Any]] = None


class CaseResponse(CaseBase):
    model_config = ConfigDict(from_attributes=True)
    
    id: UUID
    user_id: UUID
    status: CaseStatus
    created_at: datetime
    updated_at: datetime


class CaseListResponse(BaseModel):
    items: list[CaseResponse]
    total: int
    page: int
    page_size: int
    total_pages: int

