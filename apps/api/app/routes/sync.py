from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from uuid import UUID

from app.db.session import get_db
from app.models.connection import Connection
from app.tasks.gmail_sync import sync_gmail_for_user
from app.models.audit_log import AuditLog

router = APIRouter(prefix="/sync", tags=["sync"])


def get_current_user_id() -> UUID:
    """Get current user ID (replace with actual auth)"""
    return UUID("00000000-0000-0000-0000-000000000001")


@router.post("/gmail")
async def trigger_gmail_sync(
    db: Session = Depends(get_db)
):
    """
    Trigger Gmail sync for current user
    Queues a background job via Celery
    """
    user_id = get_current_user_id()
    
    # Find Gmail connection
    connection = db.query(Connection).filter(
        Connection.user_id == user_id,
        Connection.provider == "google_gmail",
        Connection.status == "active"
    ).first()
    
    if not connection:
        raise HTTPException(
            status_code=404,
            detail="No active Gmail connection found. Please connect Gmail first."
        )
    
    # Log sync trigger
    audit_log = AuditLog(
        user_id=user_id,
        action="gmail_sync_triggered",
        target_type="connection",
        target_id=connection.id,
        diff={"manual": True}
    )
    db.add(audit_log)
    db.commit()
    
    # Queue sync job
    task = sync_gmail_for_user.delay(str(user_id), str(connection.id))
    
    return {
        "status": "queued",
        "message": "Gmail sync job queued",
        "taskId": task.id,
        "connectionId": str(connection.id)
    }


@router.get("/gmail/status")
async def get_gmail_sync_status(
    db: Session = Depends(get_db)
):
    """Get Gmail sync status for current user"""
    user_id = get_current_user_id()
    
    connection = db.query(Connection).filter(
        Connection.user_id == user_id,
        Connection.provider == "google_gmail",
        Connection.status == "active"
    ).first()
    
    if not connection:
        return {
            "connected": False,
            "lastSyncAt": None
        }
    
    return {
        "connected": True,
        "lastSyncAt": connection.last_sync_at.isoformat() if connection.last_sync_at else None,
        "providerUserId": connection.provider_user_id
    }

