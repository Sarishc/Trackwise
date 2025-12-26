# Google OAuth Setup Guide

Complete guide to setting up Google OAuth for Gmail and Calendar integration.

## Step 1: Create Google Cloud Project

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select an existing one
3. Name it "Trackwise" or similar

## Step 2: Enable APIs

1. Go to **APIs & Services** > **Library**
2. Search for and enable:
   - **Gmail API**
   - **Google Calendar API**
   - **Google People API** (for user info)

## Step 3: Configure OAuth Consent Screen

1. Go to **APIs & Services** > **OAuth consent screen**
2. Choose **External** user type (or Internal if you have Google Workspace)
3. Fill in application details:
   - **App name:** Trackwise
   - **User support email:** your-email@example.com
   - **Developer contact:** your-email@example.com
4. Add scopes:
   - `https://www.googleapis.com/auth/gmail.readonly`
   - `https://www.googleapis.com/auth/calendar.readonly`
   - `https://www.googleapis.com/auth/userinfo.email`
5. Add test users (your email) if in testing mode
6. Save and continue

## Step 4: Create OAuth 2.0 Credentials

1. Go to **APIs & Services** > **Credentials**
2. Click **Create Credentials** > **OAuth 2.0 Client ID**
3. Application type: **Web application**
4. Name: **Trackwise OAuth**
5. **Authorized redirect URIs:**
   - For local development: `http://localhost:8000/oauth/google/callback`
   - For production: `https://your-domain.com/oauth/google/callback`
6. Click **Create**
7. **Copy the Client ID and Client Secret** - you'll need these!

## Step 5: Configure Environment Variables

Create/update `apps/api/.env`:

```env
# Google OAuth
GOOGLE_CLIENT_ID=your-client-id-here.apps.googleusercontent.com
GOOGLE_CLIENT_SECRET=your-client-secret-here
GOOGLE_REDIRECT_URI=http://localhost:8000/oauth/google/callback

# Encryption Key (generate a new one!)
# Generate with: python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
ENCRYPTION_KEY=your-generated-encryption-key-here

# Gmail Sync Settings
GMAIL_SYNC_DAYS_INITIAL=7
GMAIL_SYNC_INTERVAL_MINUTES=15

# Redis (for Celery)
REDIS_URL=redis://localhost:6379/0
CELERY_BROKER_URL=redis://localhost:6379/0
CELERY_RESULT_BACKEND=redis://localhost:6379/0
```

### Generate Encryption Key

```bash
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
```

Copy the output and set it as `ENCRYPTION_KEY` in your `.env` file.

## Step 6: Update Frontend Environment

Create/update `apps/web/.env.local`:

```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

No changes needed for OAuth - it all happens server-side!

## Step 7: Test the OAuth Flow

1. Start all services (see below)
2. Go to http://localhost:3000/dashboard/connections
3. Click "Connect Gmail"
4. You should be redirected to Google's OAuth consent screen
5. Grant permissions
6. You'll be redirected back to Trackwise with a success message

## Production Deployment

### Update Redirect URI

1. In Google Cloud Console, add your production redirect URI:
   ```
   https://api.your-domain.com/oauth/google/callback
   ```

2. Update environment variables:
   ```env
   GOOGLE_REDIRECT_URI=https://api.your-domain.com/oauth/google/callback
   ```

### Security Considerations

1. **Encryption Key:**
   - Use a strong, randomly generated key
   - Store it securely (AWS Secrets Manager, Google Secret Manager, etc.)
   - **Never commit it to git**

2. **OAuth Secrets:**
   - Keep Client Secret secure
   - Rotate credentials periodically
   - Use different credentials for staging/production

3. **Scopes:**
   - Only request scopes you actually need
   - Explain to users why you need each permission

4. **Token Storage:**
   - Tokens are encrypted at rest
   - Consider moving to KMS (AWS KMS, Google Cloud KMS) for production

## Troubleshooting

### "redirect_uri_mismatch" Error

**Problem:** OAuth callback fails with redirect URI mismatch

**Solution:**
1. Check that `GOOGLE_REDIRECT_URI` in `.env` matches exactly what's in Google Cloud Console
2. Include protocol (`http://` or `https://`)
3. Port numbers must match (`:8000` vs `:3000`)

### "Access blocked: This app's request is invalid"

**Problem:** OAuth consent screen not configured

**Solution:**
1. Complete OAuth consent screen configuration
2. Add your email as a test user
3. Publish the app (or keep in testing mode with test users)

### "Invalid grant" or "Token expired"

**Problem:** Refresh token not working

**Solution:**
1. Ensure `access_type="offline"` is set in OAuth flow (already done in code)
2. Include `prompt="consent"` to force refresh token generation
3. Revoke and reconnect if tokens are corrupted

### Tokens Not Decrypting

**Problem:** "Failed to decrypt token" error

**Solution:**
1. Verify `ENCRYPTION_KEY` is set correctly
2. Generate a new key if needed
3. Note: Changing the key invalidates all existing tokens
4. Users will need to reconnect after key change

## Testing Checklist

- [ ] OAuth consent screen configured
- [ ] Gmail API enabled
- [ ] Calendar API enabled
- [ ] OAuth credentials created
- [ ] Redirect URI added to Google Cloud
- [ ] Environment variables set
- [ ] Encryption key generated
- [ ] Can click "Connect Gmail"
- [ ] Redirected to Google consent screen
- [ ] Can grant permissions
- [ ] Redirected back to Trackwise
- [ ] Connection shows as "Connected"
- [ ] Can trigger manual sync
- [ ] Emails appear in inbox

## API Endpoints

Test these endpoints after connecting:

```bash
# List connections
curl http://localhost:8000/oauth/connections

# Trigger Gmail sync
curl -X POST http://localhost:8000/api/v1/sync/gmail

# Check sync status
curl http://localhost:8000/api/v1/sync/gmail/status

# List artifacts (emails)
curl http://localhost:8000/api/v1/artifacts?kind=EMAIL
```

## Rate Limits

Google API rate limits:
- **Gmail API:** 1 billion quota units per day (roughly 1000 requests/second)
- **Calendar API:** Similar limits

For production:
- Implement exponential backoff
- Cache responses when possible
- Use batch requests for multiple operations
- Monitor quota usage in Google Cloud Console

## Privacy & Compliance

- **Disclose data usage** in your privacy policy
- **Store only necessary data** from emails
- **Allow users to disconnect** and delete their data
- **Comply with GDPR/CCPA** if applicable
- **Use HTTPS** in production
- **Audit access** to OAuth tokens

---

**Your Google OAuth integration is ready!** 🎉

Next steps:
1. Connect Gmail on /dashboard/connections
2. Check inbox on /dashboard/inbox
3. Create cases from emails

