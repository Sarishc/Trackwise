"""
Celery application configuration
"""

from celery import Celery
from celery.schedules import crontab
from app.core.config import settings

# Create Celery app
celery_app = Celery(
    "trackwise",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
    include=["app.tasks.gmail_sync"]
)

# Configure Celery
celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_time_limit=30 * 60,  # 30 minutes max
    task_soft_time_limit=25 * 60,  # 25 minutes soft limit
)

# Configure periodic tasks (Celery Beat)
celery_app.conf.beat_schedule = {
    "sync-gmail-every-15-minutes": {
        "task": "app.tasks.gmail_sync.sync_all_gmail_accounts",
        "schedule": crontab(minute=f"*/{settings.GMAIL_SYNC_INTERVAL_MINUTES}"),
    },
}

if __name__ == "__main__":
    celery_app.start()

