from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from uuid import UUID
from pydantic import BaseModel

from app.db.session import get_db
from app.models.artifact import Artifact
from app.models.artifact_link import ArtifactLink
from app.models.case import Case
from app.models.event import Event
from app.models.enums import EventKind, CaseType, CaseStatus, Priority

router = APIRouter(tags=["cases"])


def get_current_user_id() -> UUID:
    """Get current user ID (replace with actual auth)"""
    return UUID("00000000-0000-0000-0000-000000000001")


class CreateCaseFromArtifactRequest(BaseModel):
    title: Optional[str] = None
    type: CaseType = CaseType.OTHER
    priority: Priority = Priority.MEDIUM


@router.post("/cases/{case_id}/link-artifact/{artifact_id}")
async def link_artifact_to_case(
    case_id: UUID,
    artifact_id: UUID,
    reason: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Link an artifact to a case"""
    user_id = get_current_user_id()
    
    # Verify case exists and belongs to user
    case = db.query(Case).filter(
        Case.id == case_id,
        Case.user_id == user_id
    ).first()
    
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")
    
    # Verify artifact exists and belongs to user
    artifact = db.query(Artifact).filter(
        Artifact.id == artifact_id,
        Artifact.user_id == user_id
    ).first()
    
    if not artifact:
        raise HTTPException(status_code=404, detail="Artifact not found")
    
    # Check if already linked
    existing_link = db.query(ArtifactLink).filter(
        ArtifactLink.case_id == case_id,
        ArtifactLink.artifact_id == artifact_id
    ).first()
    
    if existing_link:
        return {
            "id": str(existing_link.id),
            "caseId": str(existing_link.case_id),
            "artifactId": str(existing_link.artifact_id),
            "reason": existing_link.reason,
            "createdAt": existing_link.created_at.isoformat(),
            "message": "Artifact already linked to case"
        }
    
    # Create link
    link = ArtifactLink(
        case_id=case_id,
        artifact_id=artifact_id,
        reason=reason
    )
    
    db.add(link)
    db.flush()
    
    # Create event
    event = Event(
        case_id=case_id,
        kind=EventKind.EMAIL_IMPORTED if artifact.kind == "EMAIL" else EventKind.DOC_IMPORTED,
        message=f"Linked {artifact.kind.lower()}: {artifact.title}",
        data={
            "artifact_id": str(artifact.id),
            "artifact_kind": artifact.kind,
            "artifact_title": artifact.title
        }
    )
    db.add(event)
    
    db.commit()
    db.refresh(link)
    
    return {
        "id": str(link.id),
        "caseId": str(link.case_id),
        "artifactId": str(link.artifact_id),
        "reason": link.reason,
        "createdAt": link.created_at.isoformat()
    }


@router.post("/artifacts/{artifact_id}/create-case")
async def create_case_from_artifact(
    artifact_id: UUID,
    request: CreateCaseFromArtifactRequest,
    db: Session = Depends(get_db)
):
    """Create a new case from an artifact (e.g., email)"""
    user_id = get_current_user_id()
    
    # Verify artifact exists and belongs to user
    artifact = db.query(Artifact).filter(
        Artifact.id == artifact_id,
        Artifact.user_id == user_id
    ).first()
    
    if not artifact:
        raise HTTPException(status_code=404, detail="Artifact not found")
    
    # Create case
    case_title = request.title or artifact.title
    
    # Try to extract merchant name from email
    merchant_name = None
    if artifact.kind == "EMAIL" and artifact.content_json:
        merchant_name = artifact.content_json.get("from", "").split("@")[0]
    
    case = Case(
        user_id=user_id,
        title=case_title,
        type=request.type,
        status=CaseStatus.OPEN,
        priority=request.priority,
        merchant_name=merchant_name,
        external_refs={"artifact_id": str(artifact.id)},
        metadata={}
    )
    
    db.add(case)
    db.flush()
    
    # Create case creation event
    event = Event(
        case_id=case.id,
        kind=EventKind.CREATED,
        message=f"Case created from {artifact.kind.lower()}: {artifact.title}",
        data={"artifact_id": str(artifact.id)}
    )
    db.add(event)
    
    # Link artifact to case
    link = ArtifactLink(
        case_id=case.id,
        artifact_id=artifact.id,
        reason="Case created from this artifact"
    )
    db.add(link)
    
    # Create import event
    import_event = Event(
        case_id=case.id,
        kind=EventKind.EMAIL_IMPORTED if artifact.kind == "EMAIL" else EventKind.DOC_IMPORTED,
        message=f"Linked {artifact.kind.lower()}: {artifact.title}",
        data={"artifact_id": str(artifact.id)}
    )
    db.add(import_event)
    
    db.commit()
    db.refresh(case)
    
    return {
        "id": str(case.id),
        "userId": str(case.user_id),
        "title": case.title,
        "type": case.type,
        "status": case.status,
        "priority": case.priority,
        "merchantName": case.merchant_name,
        "externalRefs": case.external_refs,
        "metadata": case.metadata,
        "createdAt": case.created_at.isoformat(),
        "updatedAt": case.updated_at.isoformat()
    }


@router.get("/cases/{case_id}/artifacts")
async def get_case_artifacts(
    case_id: UUID,
    db: Session = Depends(get_db)
):
    """Get all artifacts linked to a case"""
    user_id = get_current_user_id()
    
    # Verify case exists and belongs to user
    case = db.query(Case).filter(
        Case.id == case_id,
        Case.user_id == user_id
    ).first()
    
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")
    
    # Get linked artifacts
    links = db.query(ArtifactLink).filter(
        ArtifactLink.case_id == case_id
    ).all()
    
    artifacts = []
    for link in links:
        artifact = link.artifact
        artifacts.append({
            "id": str(artifact.id),
            "provider": artifact.provider,
            "kind": artifact.kind,
            "title": artifact.title,
            "contentText": artifact.content_text[:200] + "..." if len(artifact.content_text or "") > 200 else artifact.content_text,
            "occurredAt": artifact.occurred_at.isoformat(),
            "linkReason": link.reason,
            "linkedAt": link.created_at.isoformat()
        })
    
    return {"artifacts": artifacts}

