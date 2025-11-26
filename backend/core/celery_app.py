"""
Celery application configuration.
Handles background task processing for blog generation.
"""
from celery import Celery
from celery.signals import task_prerun, task_postrun, task_failure
from kombu import Exchange, Queue

from core.config import load_settings
from core.logging import get_logger
import tasks

settings = load_settings()
logger = get_logger(__name__)

# Celery app instance
celery_app = Celery(
    "seo_writer",
    broker=f"redis://{settings.REDIS_HOST}:{settings.REDIS_PORT}/{settings.REDIS_DB}",
    backend=f"redis://{settings.REDIS_HOST}:{settings.REDIS_PORT}/{settings.REDIS_DB}",
)

# Celery configuration
celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    
    # Task execution settings
    task_acks_late=True,
    task_reject_on_worker_lost=True,
    task_track_started=True,
    
    # Result backend settings
    result_expires=86400,  # 24 hours
    result_extended=True,
    
    # Retry settings
    task_autoretry_for=(Exception,),
    task_retry_kwargs={"max_retries": 3, "countdown": 60},
    
    # Worker settings
    worker_prefetch_multiplier=1,
    worker_max_tasks_per_child=100,
    
    # Queue configuration
    task_default_queue="default",
    task_queues=(
        Queue("default", Exchange("default"), routing_key="default"),
        Queue("blog_generation", Exchange("blog_generation"), routing_key="blog_generate"),
    ),
    task_routes={
        "tasks.blog_tasks.generate_blog_task": {"queue": "blog_generation"},
        "tasks.blog_tasks.retry_blog_task": {"queue": "blog_generation"},
    },
)

celery_app.conf.imports = (
    "tasks.blog_tasks", 
)
celery_app.autodiscover_tasks(["tasks.blog_tasks"])

# Celery signals for logging
@task_prerun.connect
def task_prerun_handler(task_id, task, *args, **kwargs):
    """Log when task starts."""
    logger.info(
        f"Task started: {task.name}",
        context={"task_id": task_id, "task_name": task.name}
    )


@task_postrun.connect
def task_postrun_handler(task_id, task, *args, **kwargs):
    """Log when task completes."""
    logger.info(
        f"Task completed: {task.name}",
        context={"task_id": task_id, "task_name": task.name}
    )


@task_failure.connect
def task_failure_handler(task_id, exception, *args, **kwargs):
    """Log when task fails."""
    logger.error(
        f"Task failed: {exception}",
        context={"task_id": task_id, "error": str(exception)},
        exc_info=True
    )
