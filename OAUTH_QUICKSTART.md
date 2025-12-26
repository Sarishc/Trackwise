# Gmail OAuth - Quick Start Guide

Get Gmail integration running in 10 minutes!

## 📋 Prerequisites

- ✅ Trackwise backend and frontend already set up
- ✅ Redis running (for Celery)
- ✅ Google account

## 🚀 Quick Setup

### Step 1: Google Cloud Setup (5 minutes)

1. **Go to [Google Cloud Console](https://console.cloud.google.com/)**

2. **Enable APIs:**
   - Gmail API
   - Google People API

3. **Create OAuth Credentials:**
   - APIs & Services → Credentials
   - Create OAuth 2.0 Client ID
   - Web application
   - Authorized redirect URI: `http://localhost:8000/oauth/google/callback`
   - **Copy Client ID and Secret!**

### Step 2: Configure Environment (2 minutes)

```bash
cd apps/api

# Generate encryption key
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"

# Add to .env
cat >> .env << EOF

# Google OAuth
GOOGLE_CLIENT_ID=your-client-id.apps.googleusercontent.com
GOOGLE_CLIENT_SECRET=your-client-secret
GOOGLE_REDIRECT_URI=http://localhost:8000/oauth/google/callback

# Encryption Key (paste generated key)
ENCRYPTION_KEY=your-generated-key-here

# Celery
REDIS_URL=redis://localhost:6379/0
CELERY_BROKER_URL=redis://localhost:6379/0
CELERY_RESULT_BACKEND=redis://localhost:6379/0

# Gmail Sync
GMAIL_SYNC_DAYS_INITIAL=7
GMAIL_SYNC_INTERVAL_MINUTES=15
EOF
```

### Step 3: Install Dependencies (1 minute)

```bash
cd apps/api
source .venv/bin/activate
pip install -r requirements.txt
```

### Step 4: Run Migration (30 seconds)

```bash
alembic upgrade head
```

Expected output:
```
INFO  [alembic.runtime.migration] Running upgrade 001 -> 002, add oauth and artifacts
```

### Step 5: Start All Services (1 minute)

**Terminal 1 - API:**
```bash
cd apps/api && source .venv/bin/activate
uvicorn app.main:app --reload
```

**Terminal 2 - Celery Worker:**
```bash
cd apps/api && source .venv/bin/activate
chmod +x scripts/start-celery.sh
./scripts/start-celery.sh
```

**Terminal 3 - Celery Beat:**
```bash
cd apps/api && source .venv/bin/activate
chmod +x scripts/start-beat.sh
./scripts/start-beat.sh
```

**Terminal 4 - Web:**
```bash
cd apps/web
npm run dev
```

## ✅ Test It Out

### 1. Connect Gmail (30 seconds)

1. Go to http://localhost:3000/dashboard/connections
2. Click "Connect Gmail"
3. Authorize with Google
4. Return to Trackwise

✅ Should show "Connected" with your email

### 2. Sync Emails (1 minute)

Click "Sync Now" on the Connections page.

Wait ~30 seconds, then:

### 3. View Inbox

Go to http://localhost:3000/dashboard/inbox

✅ Should see your recent emails!

### 4. Create a Case

Click "Create Case" on any email.

✅ Redirects to new case with email linked!

## 🎯 Quick API Tests

```bash
# Check connections
curl http://localhost:8000/oauth/connections

# Trigger sync
curl -X POST http://localhost:8000/api/v1/sync/gmail

# List emails
curl http://localhost:8000/api/v1/artifacts?kind=EMAIL

# Check sync status
curl http://localhost:8000/api/v1/sync/gmail/status
```

## 🔧 Troubleshooting

### "redirect_uri_mismatch"
- Check `GOOGLE_REDIRECT_URI` matches Google Cloud Console exactly
- Include `http://` protocol

### No emails appearing
```bash
# Check Celery worker is running
ps aux | grep celery

# Check Redis
redis-cli ping

# Manually trigger sync
curl -X POST http://localhost:8000/api/v1/sync/gmail
```

### "OAuth not configured"
- Check `GOOGLE_CLIENT_ID` and `GOOGLE_CLIENT_SECRET` are set in `.env`
- Restart API server after changing `.env`

## 📁 What Was Created

### Backend
- ✅ OAuth flow endpoints (`/oauth/google/*`)
- ✅ Token encryption (Fernet)
- ✅ Gmail sync job (Celery)
- ✅ Artifacts storage (emails in database)
- ✅ Case creation from emails

### Frontend
- ✅ Connections page with OAuth buttons
- ✅ Inbox page showing emails
- ✅ Create case button
- ✅ Sidebar links

### Database
- ✅ `connections` table
- ✅ `connection_tokens` table (encrypted)
- ✅ `artifacts` table
- ✅ `artifact_links` table

## 🎓 Next Steps

1. **Customize Sync Interval:**
   - Edit `GMAIL_SYNC_INTERVAL_MINUTES` in `.env`
   - Restart Celery Beat

2. **Add More Features:**
   - Implement smart merchant detection
   - Add email threading
   - Download attachments
   - Add Calendar sync

3. **Production Deployment:**
   - Move to KMS for encryption
   - Add error monitoring
   - Scale Celery workers
   - Implement rate limiting

## 📚 Documentation

- **Full Setup:** `OAUTH_SETUP.md`
- **Implementation Details:** `OAUTH_IMPLEMENTATION.md`
- **API Docs:** http://localhost:8000/docs

---

**Your Gmail integration is ready!** 🎉

Visit http://localhost:3000/dashboard/connections to get started!

