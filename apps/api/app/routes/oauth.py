from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import Flow
from googleapiclient.discovery import build
from datetime import datetime, timedelta
from uuid import UUID

from app.db.session import get_db
from app.core.config import settings
from app.core.encryption import encrypt_token, decrypt_token
from app.models.connection import Connection, ConnectionToken
from app.models.audit_log import AuditLog

router = APIRouter(prefix="/oauth", tags=["oauth"])


# Google OAuth scopes
GMAIL_SCOPES = [
    "https://www.googleapis.com/auth/gmail.readonly",
    "https://www.googleapis.com/auth/userinfo.email",
]

CALENDAR_SCOPES = [
    "https://www.googleapis.com/auth/calendar.readonly",
    "https://www.googleapis.com/auth/userinfo.email",
]


def get_current_user_id() -> UUID:
    """Get current user ID (replace with actual auth)"""
    return UUID("00000000-0000-0000-0000-000000000001")


def create_oauth_flow(provider: str):
    """Create Google OAuth flow"""
    if provider == "gmail":
        scopes = GMAIL_SCOPES
    elif provider == "calendar":
        scopes = CALENDAR_SCOPES
    else:
        scopes = GMAIL_SCOPES + CALENDAR_SCOPES
    
    flow = Flow.from_client_config(
        {
            "web": {
                "client_id": settings.GOOGLE_CLIENT_ID,
                "client_secret": settings.GOOGLE_CLIENT_SECRET,
                "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                "token_uri": "https://oauth2.googleapis.com/token",
                "redirect_uris": [settings.GOOGLE_REDIRECT_URI],
            }
        },
        scopes=scopes,
    )
    
    flow.redirect_uri = settings.GOOGLE_REDIRECT_URI
    return flow


@router.get("/google/start")
async def start_google_oauth(
    provider: str = Query("gmail", regex="^(gmail|calendar|google)$"),
    db: Session = Depends(get_db)
):
    """
    Start Google OAuth flow
    
    provider: gmail | calendar | google (both)
    Returns: Authorization URL to redirect user to
    """
    if not settings.GOOGLE_CLIENT_ID or not settings.GOOGLE_CLIENT_SECRET:
        raise HTTPException(
            status_code=500,
            detail="Google OAuth not configured. Set GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET"
        )
    
    user_id = get_current_user_id()
    
    try:
        flow = create_oauth_flow(provider)
        
        authorization_url, state = flow.authorization_url(
            access_type="offline",
            include_granted_scopes="true",
            prompt="consent",  # Force consent to get refresh token
            state=f"{user_id}:{provider}"  # Store user_id and provider in state
        )
        
        # Log OAuth initiation
        audit_log = AuditLog(
            user_id=user_id,
            action="oauth_started",
            target_type="connection",
            target_id=None,
            diff={"provider": f"google_{provider}"}
        )
        db.add(audit_log)
        db.commit()
        
        return {
            "authorization_url": authorization_url,
            "provider": provider
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to start OAuth flow: {str(e)}")


@router.get("/google/callback")
async def google_oauth_callback(
    code: str = Query(...),
    state: str = Query(...),
    db: Session = Depends(get_db)
):
    """
    Handle Google OAuth callback
    Exchanges code for tokens and stores them encrypted
    """
    try:
        # Parse state to get user_id and provider
        user_id_str, provider = state.split(":")
        user_id = UUID(user_id_str)
        
        # Exchange code for tokens
        flow = create_oauth_flow(provider)
        flow.fetch_token(code=code)
        
        credentials = flow.credentials
        
        # Get user info from Google
        service = build("oauth2", "v2", credentials=credentials)
        user_info = service.userinfo().get().execute()
        email = user_info.get("email")
        
        # Check if connection already exists
        connection = db.query(Connection).filter(
            Connection.user_id == user_id,
            Connection.provider == f"google_{provider}"
        ).first()
        
        if connection:
            # Update existing connection
            connection.provider_user_id = email
            connection.status = "active"
            connection.updated_at = datetime.utcnow()
        else:
            # Create new connection
            connection = Connection(
                user_id=user_id,
                provider=f"google_{provider}",
                provider_user_id=email,
                status="active",
                metadata={"email": email, "scopes": GMAIL_SCOPES if provider == "gmail" else CALENDAR_SCOPES}
            )
            db.add(connection)
            db.flush()
        
        # Encrypt tokens
        access_token_encrypted = encrypt_token(credentials.token)
        refresh_token_encrypted = encrypt_token(credentials.refresh_token) if credentials.refresh_token else None
        
        # Store or update tokens
        token = db.query(ConnectionToken).filter(
            ConnectionToken.connection_id == connection.id
        ).first()
        
        if token:
            token.access_token_encrypted = access_token_encrypted
            if refresh_token_encrypted:
                token.refresh_token_encrypted = refresh_token_encrypted
            token.token_expiry = credentials.expiry
            token.updated_at = datetime.utcnow()
        else:
            token = ConnectionToken(
                connection_id=connection.id,
                access_token_encrypted=access_token_encrypted,
                refresh_token_encrypted=refresh_token_encrypted,
                token_expiry=credentials.expiry
            )
            db.add(token)
        
        # Log successful OAuth
        audit_log = AuditLog(
            user_id=user_id,
            action="oauth_completed",
            target_type="connection",
            target_id=connection.id,
            diff={"provider": f"google_{provider}", "email": email}
        )
        db.add(audit_log)
        
        db.commit()
        
        # Redirect to frontend connections page
        frontend_url = settings.CORS_ORIGINS[0] if settings.CORS_ORIGINS else "http://localhost:3000"
        return RedirectResponse(url=f"{frontend_url}/dashboard/connections?success=true&provider={provider}")
        
    except Exception as e:
        print(f"OAuth callback error: {e}")
        import traceback
        traceback.print_exc()
        
        # Log failed OAuth
        try:
            audit_log = AuditLog(
                user_id=user_id if 'user_id' in locals() else None,
                action="oauth_failed",
                target_type="connection",
                target_id=None,
                diff={"error": str(e)}
            )
            db.add(audit_log)
            db.commit()
        except:
            pass
        
        frontend_url = settings.CORS_ORIGINS[0] if settings.CORS_ORIGINS else "http://localhost:3000"
        return RedirectResponse(url=f"{frontend_url}/dashboard/connections?error=oauth_failed")


@router.get("/connections")
async def list_connections(
    db: Session = Depends(get_db)
):
    """List user's OAuth connections"""
    user_id = get_current_user_id()
    
    connections = db.query(Connection).filter(
        Connection.user_id == user_id
    ).all()
    
    return {
        "connections": [
            {
                "id": str(conn.id),
                "provider": conn.provider,
                "providerUserId": conn.provider_user_id,
                "status": conn.status,
                "lastSyncAt": conn.last_sync_at.isoformat() if conn.last_sync_at else None,
                "createdAt": conn.created_at.isoformat()
            }
            for conn in connections
        ]
    }


@router.delete("/connections/{connection_id}")
async def disconnect(
    connection_id: UUID,
    db: Session = Depends(get_db)
):
    """Disconnect an OAuth connection"""
    user_id = get_current_user_id()
    
    connection = db.query(Connection).filter(
        Connection.id == connection_id,
        Connection.user_id == user_id
    ).first()
    
    if not connection:
        raise HTTPException(status_code=404, detail="Connection not found")
    
    # Log disconnection
    audit_log = AuditLog(
        user_id=user_id,
        action="oauth_disconnected",
        target_type="connection",
        target_id=connection.id,
        diff={"provider": connection.provider}
    )
    db.add(audit_log)
    
    db.delete(connection)
    db.commit()
    
    return {"message": "Connection disconnected"}

