from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import desc
from typing import Optional
from uuid import UUID
import math

from app.db.session import get_db
from app.models.artifact import Artifact, ArtifactKind
from app.models.artifact_link import ArtifactLink
from app.models.case import Case
from app.models.event import Event
from app.models.enums import EventKind, CaseType, Priority
from app.tasks.gmail_sync import sync_gmail_for_user
from app.models.connection import Connection

router = APIRouter(prefix="/artifacts", tags=["artifacts"])


def get_current_user_id() -> UUID:
    """Get current user ID (replace with actual auth)"""
    return UUID("00000000-0000-0000-0000-000000000001")


@router.get("")
async def list_artifacts(
    kind: Optional[ArtifactKind] = None,
    provider: Optional[str] = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """List artifacts with pagination and filters"""
    user_id = get_current_user_id()
    
    query = db.query(Artifact).filter(Artifact.user_id == user_id)
    
    if kind:
        query = query.filter(Artifact.kind == kind)
    if provider:
        query = query.filter(Artifact.provider == provider)
    
    # Get total count
    total = query.count()
    
    # Apply pagination
    query = query.order_by(desc(Artifact.occurred_at))
    query = query.offset((page - 1) * page_size).limit(page_size)
    
    artifacts = query.all()
    
    total_pages = math.ceil(total / page_size) if total > 0 else 0
    
    return {
        "items": [
            {
                "id": str(a.id),
                "provider": a.provider,
                "kind": a.kind,
                "externalId": a.external_id,
                "title": a.title,
                "contentText": a.content_text,
                "contentJson": a.content_json,
                "occurredAt": a.occurred_at.isoformat(),
                "createdAt": a.created_at.isoformat()
            }
            for a in artifacts
        ],
        "total": total,
        "page": page,
        "pageSize": page_size,
        "totalPages": total_pages
    }


@router.get("/{artifact_id}")
async def get_artifact(
    artifact_id: UUID,
    db: Session = Depends(get_db)
):
    """Get a single artifact"""
    user_id = get_current_user_id()
    
    artifact = db.query(Artifact).filter(
        Artifact.id == artifact_id,
        Artifact.user_id == user_id
    ).first()
    
    if not artifact:
        raise HTTPException(status_code=404, detail="Artifact not found")
    
    return {
        "id": str(artifact.id),
        "provider": artifact.provider,
        "kind": artifact.kind,
        "externalId": artifact.external_id,
        "title": artifact.title,
        "contentText": artifact.content_text,
        "contentJson": artifact.content_json,
        "occurredAt": artifact.occurred_at.isoformat(),
        "createdAt": artifact.created_at.isoformat()
    }

