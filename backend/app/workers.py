"""Celery worker tasks placeholder."""

from celery import Celery

# This will be initialized properly in future phases
celery_app = Celery('marketplace')


@celery_app.task
def sample_task():
    """Sample Celery task."""
    return "Task executed"
