#!/bin/bash

# Start Celery Beat (scheduler for periodic tasks)
# Run this in a separate terminal window

cd "$(dirname "$0")/.."

echo "Starting Celery Beat scheduler..."
celery -A app.celery_app beat --loglevel=info

