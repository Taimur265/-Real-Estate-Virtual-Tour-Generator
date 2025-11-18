"""
Celery application configuration.
"""

from celery import Celery
from backend.config import get_settings

settings = get_settings()

celery_app = Celery(
    "virtual_tour_generator",
    broker=settings.redis_url,
    backend=settings.redis_url,
    include=["backend.tasks.tour_tasks"],
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_time_limit=1800,  # 30 minutes max per task
    worker_prefetch_multiplier=1,
    task_acks_late=True,
)

# Task routing
celery_app.conf.task_routes = {
    "backend.tasks.tour_tasks.generate_tour_task": {"queue": "tours"},
    "backend.tasks.tour_tasks.batch_generate_tours_task": {"queue": "batch"},
}
