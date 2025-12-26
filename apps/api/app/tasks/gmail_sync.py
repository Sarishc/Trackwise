"""
Gmail synchronization tasks
Fetches emails from Gmail and stores them as artifacts
"""

from celery import Task
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
import base64
import re

from app.celery_app import celery_app
from app.db.session import SessionLocal
from app.models.connection import Connection, ConnectionToken
from app.models.artifact import Artifact, ArtifactKind
from app.models.audit_log import AuditLog
from app.core.encryption import decrypt_token
from app.core.config import settings


class DatabaseTask(Task):
    """Base task with database session"""
    _db = None

    @property
    def db(self) -> Session:
        if self._db is None:
            self._db = SessionLocal()
        return self._db

    def after_return(self, *args, **kwargs):
        if self._db is not None:
            self._db.close()
            self._db = None


def get_gmail_credentials(connection: Connection, token: ConnectionToken) -> Credentials:
    """Build Google credentials from stored tokens"""
    access_token = decrypt_token(token.access_token_encrypted)
    refresh_token = decrypt_token(token.refresh_token_encrypted) if token.refresh_token_encrypted else None
    
    creds = Credentials(
        token=access_token,
        refresh_token=refresh_token,
        token_uri="https://oauth2.googleapis.com/token",
        client_id=settings.GOOGLE_CLIENT_ID,
        client_secret=settings.GOOGLE_CLIENT_SECRET,
        scopes=["https://www.googleapis.com/auth/gmail.readonly"]
    )
    
    return creds


def extract_email_address(email_str: str) -> str:
    """Extract email address from 'Name <email@example.com>' format"""
    match = re.search(r'<(.+?)>', email_str)
    if match:
        return match.group(1)
    return email_str.strip()


def parse_message(message: dict) -> dict:
    """Parse Gmail message into structured data"""
    headers = {h['name']: h['value'] for h in message.get('payload', {}).get('headers', [])}
    
    # Extract snippet or body
    snippet = message.get('snippet', '')
    
    # Try to get plain text body
    body = ""
    payload = message.get('payload', {})
    
    if 'parts' in payload:
        for part in payload['parts']:
            if part.get('mimeType') == 'text/plain':
                body_data = part.get('body', {}).get('data', '')
                if body_data:
                    body = base64.urlsafe_b64decode(body_data).decode('utf-8', errors='ignore')
                    break
    elif payload.get('body', {}).get('data'):
        body = base64.urlsafe_b64decode(payload['body']['data']).decode('utf-8', errors='ignore')
    
    # Parse date
    date_str = headers.get('Date', '')
    try:
        # This is a simplified parser; you might want to use email.utils.parsedate_to_datetime
        occurred_at = datetime.fromisoformat(message.get('internalDate', '0')[:-3])  # Remove milliseconds
    except:
        occurred_at = datetime.utcnow()
    
    return {
        "subject": headers.get('Subject', '(No Subject)'),
        "from": extract_email_address(headers.get('From', '')),
        "to": extract_email_address(headers.get('To', '')),
        "date": date_str,
        "snippet": snippet,
        "body": body or snippet,
        "labels": message.get('labelIds', []),
        "thread_id": message.get('threadId'),
        "headers": headers,
        "occurred_at": occurred_at
    }


@celery_app.task(base=DatabaseTask, bind=True, max_retries=3)
def sync_gmail_for_user(self, user_id: str, connection_id: str):
    """
    Sync Gmail for a specific user connection
    """
    db = self.db
    
    try:
        # Get connection and tokens
        connection = db.query(Connection).filter(Connection.id == connection_id).first()
        if not connection:
            print(f"Connection {connection_id} not found")
            return {"status": "error", "message": "Connection not found"}
        
        token = db.query(ConnectionToken).filter(
            ConnectionToken.connection_id == connection.id
        ).first()
        
        if not token:
            print(f"No token found for connection {connection_id}")
            return {"status": "error", "message": "No token found"}
        
        # Build Gmail service
        creds = get_gmail_credentials(connection, token)
        service = build('gmail', 'v1', credentials=creds)
        
        # Determine sync query
        if connection.last_sync_at:
            # Incremental sync - fetch emails since last sync
            after_date = connection.last_sync_at - timedelta(hours=1)  # 1 hour overlap
            query = f"after:{int(after_date.timestamp())}"
        else:
            # Initial sync - fetch last N days
            after_date = datetime.utcnow() - timedelta(days=settings.GMAIL_SYNC_DAYS_INITIAL)
            query = f"after:{int(after_date.timestamp())}"
        
        print(f"Syncing Gmail for user {user_id}, query: {query}")
        
        # Fetch messages
        results = service.users().messages().list(userId='me', q=query, maxResults=100).execute()
        messages = results.get('messages', [])
        
        new_artifacts = 0
        updated_artifacts = 0
        
        for msg_ref in messages:
            msg_id = msg_ref['id']
            
            # Check if we already have this message
            existing = db.query(Artifact).filter(
                Artifact.user_id == user_id,
                Artifact.provider == "gmail",
                Artifact.external_id == msg_id
            ).first()
            
            if existing:
                updated_artifacts += 1
                continue
            
            # Fetch full message
            try:
                message = service.users().messages().get(userId='me', id=msg_id, format='full').execute()
            except HttpError as e:
                print(f"Error fetching message {msg_id}: {e}")
                continue
            
            # Parse message
            parsed = parse_message(message)
            
            # Create artifact
            artifact = Artifact(
                user_id=user_id,
                provider="gmail",
                kind=ArtifactKind.EMAIL,
                external_id=msg_id,
                title=parsed["subject"],
                content_text=parsed["body"],
                content_json={
                    "from": parsed["from"],
                    "to": parsed["to"],
                    "date": parsed["date"],
                    "snippet": parsed["snippet"],
                    "labels": parsed["labels"],
                    "thread_id": parsed["thread_id"],
                    "headers": parsed["headers"]
                },
                occurred_at=parsed["occurred_at"]
            )
            
            db.add(artifact)
            new_artifacts += 1
        
        # Update connection last_sync_at
        connection.last_sync_at = datetime.utcnow()
        
        # Log sync
        audit_log = AuditLog(
            user_id=user_id,
            action="gmail_sync_completed",
            target_type="connection",
            target_id=connection.id,
            diff={
                "new_artifacts": new_artifacts,
                "updated_artifacts": updated_artifacts,
                "total_messages": len(messages)
            }
        )
        db.add(audit_log)
        
        db.commit()
        
        print(f"Gmail sync completed: {new_artifacts} new, {updated_artifacts} existing")
        
        return {
            "status": "success",
            "new_artifacts": new_artifacts,
            "updated_artifacts": updated_artifacts
        }
        
    except Exception as e:
        print(f"Error syncing Gmail: {e}")
        import traceback
        traceback.print_exc()
        
        # Log error
        try:
            audit_log = AuditLog(
                user_id=user_id,
                action="gmail_sync_failed",
                target_type="connection",
                target_id=connection_id,
                diff={"error": str(e)}
            )
            db.add(audit_log)
            db.commit()
        except:
            pass
        
        # Retry with exponential backoff
        raise self.retry(exc=e, countdown=60 * (2 ** self.request.retries))


@celery_app.task(base=DatabaseTask, bind=True)
def sync_all_gmail_accounts(self):
    """
    Periodic task to sync all active Gmail connections
    Runs via Celery Beat
    """
    db = self.db
    
    # Find all active Gmail connections
    connections = db.query(Connection).filter(
        Connection.provider == "google_gmail",
        Connection.status == "active"
    ).all()
    
    print(f"Found {len(connections)} active Gmail connections to sync")
    
    for connection in connections:
        # Trigger individual sync task
        sync_gmail_for_user.delay(str(connection.user_id), str(connection.id))
    
    return {
        "status": "success",
        "connections_queued": len(connections)
    }

