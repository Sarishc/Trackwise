# Gmail OAuth Integration - Implementation Summary

Complete Google OAuth integration with Gmail ingestion for Trackwise.

## ✅ What Was Built

### 1. Database Schema ✓

**Migration:** `apps/api/alembic/versions/002_add_oauth_and_artifacts.py`

**Tables Created:**

1. **connections** - OAuth connection metadata
   - `id`, `user_id`, `provider`, `provider_user_id`
   - `status`, `last_sync_at`, `metadata`
   - Indexes on user_id and provider

2. **connection_tokens** - Encrypted OAuth tokens
   - `id`, `connection_id`
   - `access_token_encrypted`, `refresh_token_encrypted`
   - `token_expiry`, `encrypted_fields`

3. **artifacts** - Imported emails, events, documents
   - `id`, `user_id`, `provider`, `kind` (EMAIL, CAL_EVENT, DOC, TRANSACTION)
   - `external_id`, `title`, `content_text`, `content_json`
   - `occurred_at` (when email was sent)
   - Indexes on user_id, kind, occurred_at, provider

4. **artifact_links** - Links artifacts to cases
   - `id`, `case_id`, `artifact_id`, `reason`
   - Cascade deletes

### 2. OAuth Flow ✓

**File:** `apps/api/app/routes/oauth.py`

**Endpoints:**
- `GET /oauth/google/start?provider=gmail|calendar|google` - Initiates OAuth flow
- `GET /oauth/google/callback` - Handles OAuth callback, stores tokens
- `GET /oauth/connections` - Lists user's connections
- `DELETE /oauth/connections/{id}` - Disconnects OAuth connection

**Features:**
- Secure token encryption at rest (Fernet symmetric encryption)
- Refresh token support
- Error handling and audit logging
- Supports Gmail and Calendar scopes

### 3. Token Encryption ✓

**File:** `apps/api/app/core/encryption.py`

**Features:**
- Uses Fernet (symmetric encryption)
- Configurable encryption key via environment
- MVP: Local key in `.env`
- Production-ready: Designed for KMS migration
- Base64 encoding for database storage

### 4. Celery Background Jobs ✓

**Files:**
- `apps/api/app/celery_app.py` - Celery configuration
- `apps/api/app/tasks/gmail_sync.py` - Gmail sync tasks

**Tasks:**
- `sync_gmail_for_user(user_id, connection_id)` - Syncs Gmail for one user
- `sync_all_gmail_accounts()` - Periodic task to sync all users

**Features:**
- Incremental sync (fetches only new emails since last sync)
- Initial sync of last 7 days (configurable)
- Error handling and retry logic
- Audit logging for all sync operations
- Celery Beat for scheduled syncs every 15 minutes (configurable)

### 5. Gmail Ingestion ✓

**Implementation:**
- Fetches messages using Gmail API
- Parses email metadata (from, to, subject, date)
- Extracts plain text body
- Stores as artifacts with structured JSON
- Handles pagination and rate limits
- Records external_id (Gmail message ID) to prevent duplicates

**What's Stored:**
- Subject, sender, recipient
- Email body (plain text)
- Labels, thread ID
- All headers
- Timestamp when email was sent

### 6. API Endpoints ✓

**Artifacts API** (`apps/api/app/routes/artifacts.py`):
- `GET /api/v1/artifacts?kind=EMAIL&page=1` - List artifacts with filters
- `GET /api/v1/artifacts/{id}` - Get single artifact

**Sync API** (`apps/api/app/routes/sync.py`):
- `POST /api/v1/sync/gmail` - Trigger manual Gmail sync
- `GET /api/v1/sync/gmail/status` - Get sync status

**Case Artifacts API** (`apps/api/app/routes/case_artifacts.py`):
- `POST /api/v1/cases/{case_id}/link-artifact/{artifact_id}` - Link artifact to case
- `POST /api/v1/artifacts/{artifact_id}/create-case` - Create case from artifact
- `GET /api/v1/cases/{case_id}/artifacts` - Get case artifacts

### 7. Frontend UI ✓

**Connections Page** (`apps/web/src/app/dashboard/connections/page.tsx`):
- "Connect Gmail" button
- "Connect Calendar" button
- Shows connection status (Connected/Not Connected)
- Displays connected email
- Last sync timestamp
- Manual "Sync Now" button
- Disconnect functionality

**Inbox Page** (`apps/web/src/app/dashboard/inbox/page.tsx`):
- Lists all imported emails
- Shows sender, subject, snippet
- Merchant name guess (from email domain)
- "Create Case" button for each email
- Creates case and redirects to it
- Links artifact to case automatically

**Sidebar** - Added Inbox and Connections links

### 8. Environment Configuration ✓

**Required Environment Variables:**

```env
# Google OAuth
GOOGLE_CLIENT_ID=...
GOOGLE_CLIENT_SECRET=...
GOOGLE_REDIRECT_URI=http://localhost:8000/oauth/google/callback

# Encryption
ENCRYPTION_KEY=... # Generate with Fernet.generate_key()

# Celery
REDIS_URL=redis://localhost:6379/0
CELERY_BROKER_URL=redis://localhost:6379/0
CELERY_RESULT_BACKEND=redis://localhost:6379/0

# Gmail Sync
GMAIL_SYNC_DAYS_INITIAL=7
GMAIL_SYNC_INTERVAL_MINUTES=15
```

## 🚀 Running the System

### Prerequisites

1. **Redis** must be running:
   ```bash
   docker-compose -f infra/docker-compose.yml up -d redis
   ```

2. **Google OAuth credentials** set up (see `OAUTH_SETUP.md`)

3. **Environment variables** configured (see `env.example`)

### Start Services

**Terminal 1 - API:**
```bash
cd apps/api
source .venv/bin/activate
uvicorn app.main:app --reload
```

**Terminal 2 - Celery Worker:**
```bash
cd apps/api
source .venv/bin/activate
chmod +x scripts/start-celery.sh
./scripts/start-celery.sh
```

**Terminal 3 - Celery Beat (Scheduler):**
```bash
cd apps/api
source .venv/bin/activate
chmod +x scripts/start-beat.sh
./scripts/start-beat.sh
```

**Terminal 4 - Web:**
```bash
cd apps/web
npm run dev
```

## 📝 Usage Flow

### 1. Connect Gmail

1. Navigate to http://localhost:3000/dashboard/connections
2. Click "Connect Gmail"
3. Authorize with Google
4. Return to Trackwise - connection shows as "Connected"

### 2. Sync Emails

**Automatic:**
- Celery Beat runs sync every 15 minutes (configured in `GMAIL_SYNC_INTERVAL_MINUTES`)

**Manual:**
- Click "Sync Now" on Connections page
- Or call API: `curl -X POST http://localhost:8000/api/v1/sync/gmail`

### 3. View Inbox

1. Navigate to http://localhost:3000/dashboard/inbox
2. See all imported emails
3. Click "Create Case" on any email
4. Case is created and linked to email
5. Redirected to case detail page

### 4. Link Existing Case

```bash
curl -X POST http://localhost:8000/api/v1/cases/{case_id}/link-artifact/{artifact_id}
```

## 🔒 Security Features

### Token Encryption
- OAuth tokens encrypted at rest using Fernet
- Encryption key stored in environment (not in code)
- Tokens never logged or exposed in API responses

### OAuth Best Practices
- `access_type="offline"` for refresh tokens
- `prompt="consent"` to ensure refresh token generation
- Tokens refreshed automatically by Google client library
- Expired tokens handled gracefully

### Audit Trail
- All OAuth operations logged in `audit_logs`
- Sync runs tracked
- Connection/disconnection events recorded

## 📊 Database Queries

```sql
-- Check connections
SELECT * FROM connections WHERE user_id = '00000000-0000-0000-0000-000000000001';

-- Check artifacts (emails)
SELECT id, title, occurred_at FROM artifacts WHERE kind = 'EMAIL' ORDER BY occurred_at DESC LIMIT 10;

-- Check artifact links
SELECT c.title, a.title FROM artifact_links al
JOIN cases c ON c.id = al.case_id
JOIN artifacts a ON a.id = al.artifact_id;

-- Check sync history
SELECT * FROM audit_logs WHERE action LIKE 'gmail_sync%' ORDER BY created_at DESC;
```

## 🐛 Troubleshooting

### Gmail Sync Not Running

1. **Check Celery Worker is running:**
   ```bash
   ps aux | grep celery
   ```

2. **Check Redis is running:**
   ```bash
   redis-cli ping
   # Should return "PONG"
   ```

3. **Check Celery logs:**
   - Look at terminal where Celery worker is running
   - Should see task executions

4. **Manually trigger sync:**
   ```bash
   curl -X POST http://localhost:8000/api/v1/sync/gmail
   ```

### No Emails in Inbox

1. **Check connection status:**
   ```bash
   curl http://localhost:8000/oauth/connections
   ```

2. **Check if sync has run:**
   ```bash
   curl http://localhost:8000/api/v1/sync/gmail/status
   ```

3. **Check artifacts table:**
   ```sql
   SELECT COUNT(*) FROM artifacts WHERE kind = 'EMAIL';
   ```

4. **Trigger manual sync and check logs**

### OAuth Errors

See `OAUTH_SETUP.md` for detailed troubleshooting.

## 🎯 What's NOT Built (Intentionally)

As per requirements:
- ❌ **Classification** - Not implemented yet (just ingest & store)
- ❌ **Smart merchant detection** - Basic domain extraction only
- ❌ **Email threading** - Individual emails, no thread grouping
- ❌ **Attachment download** - Attachment lists stored, not downloaded
- ❌ **Calendar sync** - OAuth setup ready, sync not implemented
- ❌ **Production KMS** - Using local encryption key (MVP)

## 📈 Production Considerations

### Scaling
- **Celery workers:** Add more workers for parallel processing
- **Redis:** Use Redis Cluster for high availability
- **Rate limits:** Implement backoff for Gmail API limits
- **Batch processing:** Fetch messages in batches

### Security
- **Move to KMS:** AWS KMS, Google Cloud KMS, or HashiCorp Vault
- **Token rotation:** Implement automatic token rotation
- **Audit compliance:** Log all data access
- **Data retention:** Implement email archival/deletion policies

### Monitoring
- **Celery metrics:** Task success/failure rates
- **Sync lag:** Time between email received and ingested
- **API quota:** Monitor Gmail API usage
- **Error rates:** Track OAuth failures, sync failures

## 📁 Files Created

```
apps/api/
├── alembic/versions/002_add_oauth_and_artifacts.py
├── app/
│   ├── celery_app.py
│   ├── core/
│   │   ├── encryption.py
│   │   └── config.py (updated)
│   ├── models/
│   │   ├── artifact.py
│   │   ├── artifact_link.py
│   │   └── connection.py
│   ├── routes/
│   │   ├── oauth.py
│   │   ├── artifacts.py
│   │   ├── sync.py
│   │   └── case_artifacts.py
│   └── tasks/
│       └── gmail_sync.py
└── scripts/
    ├── start-celery.sh
    └── start-beat.sh

apps/web/src/app/dashboard/
├── connections/page.tsx
└── inbox/page.tsx
```

---

**Your Gmail integration is complete and ready to use!** 🎉

Next steps:
1. Set up Google OAuth credentials
2. Configure environment variables
3. Start all services
4. Connect Gmail and sync emails!

