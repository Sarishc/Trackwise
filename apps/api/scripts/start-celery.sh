#!/bin/bash

# Start Celery worker
# Run this in a separate terminal window

cd "$(dirname "$0")/.."

echo "Starting Celery worker..."
celery -A app.celery_app worker --loglevel=info

