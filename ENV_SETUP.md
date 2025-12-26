# Environment Variables Setup

This document describes the environment variables needed for Trackwise.

## apps/web/.env.local

Create this file with the following content:

```env
# API Configuration
NEXT_PUBLIC_API_URL=http://localhost:8000
```

## apps/api/.env

Create this file with the following content:

```env
# API Configuration
API_V1_STR=/api/v1
PROJECT_NAME=Trackwise API

# CORS Origins (comma-separated)
CORS_ORIGINS=http://localhost:3000,http://localhost:3001

# Database
DATABASE_URL=postgresql://trackwise:trackwise123@localhost:5432/trackwise

# Redis
REDIS_URL=redis://localhost:6379/0

# MinIO / S3
MINIO_ENDPOINT=localhost:9000
MINIO_ACCESS_KEY=minioadmin
MINIO_SECRET_KEY=miniopass123
MINIO_SECURE=False
```

## Quick Setup

Run the setup script to automatically create these files:

```bash
chmod +x scripts/setup.sh
./scripts/setup.sh
```

Or manually copy the example files:

```bash
# Web app
cp apps/web/.env.local.example apps/web/.env.local

# API
cp apps/api/.env.example apps/api/.env
```

## Environment Variables Explanation

### Web App (Next.js)

- `NEXT_PUBLIC_API_URL`: The URL of the FastAPI backend. Must be prefixed with `NEXT_PUBLIC_` to be accessible in the browser.

### API (FastAPI)

- `API_V1_STR`: The prefix for API v1 routes (e.g., `/api/v1`)
- `PROJECT_NAME`: Name of the project, shown in API docs
- `CORS_ORIGINS`: Comma-separated list of allowed origins for CORS
- `DATABASE_URL`: PostgreSQL connection string
- `REDIS_URL`: Redis connection string
- `MINIO_ENDPOINT`: MinIO server endpoint
- `MINIO_ACCESS_KEY`: MinIO access key
- `MINIO_SECRET_KEY`: MinIO secret key
- `MINIO_SECURE`: Whether to use HTTPS for MinIO (False for local development)

## Production Considerations

For production deployments, ensure:

1. Change all default passwords and secrets
2. Use strong, randomly generated passwords
3. Enable HTTPS/TLS for all connections
4. Restrict CORS origins to only your production domains
5. Use environment-specific database URLs
6. Store secrets in a secure secrets manager (e.g., AWS Secrets Manager, HashiCorp Vault)

