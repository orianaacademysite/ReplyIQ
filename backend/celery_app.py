"""
Celery application factory for ReplyIQ async task processing.
Broker: Redis (Docker).
"""
import os
from celery import Celery
from dotenv import load_dotenv

load_dotenv()

REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")

celery = Celery(
    "replyiq",
    broker=REDIS_URL,
    backend=REDIS_URL,
    include=["queue_worker.tasks"],
)

# Celery configuration
celery.conf.update(
    # Serialization
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,

    # Reliability
    task_acks_late=True,                    # Ack after task completes (not on receive)
    worker_prefetch_multiplier=1,           # One task at a time per worker
    task_reject_on_worker_lost=True,        # Re-queue if worker crashes

    # Retry policy (default for all tasks)
    task_default_retry_delay=10,            # 10 seconds initial backoff
    task_max_retries=3,

    # Result expiry
    result_expires=3600,                    # Results expire after 1 hour

    # Dead Letter Queue: failed tasks after max retries go here
    task_routes={
        "queue_worker.tasks.process_email_task": {"queue": "emails"},
        "queue_worker.tasks.generate_embedding_task": {"queue": "embeddings"},
        "queue_worker.tasks.cleanup_dead_letters_task": {"queue": "maintenance"},
    },

    # Beat schedule (periodic tasks)
    beat_schedule={
        "cleanup-dead-letters-every-hour": {
            "task": "queue_worker.tasks.cleanup_dead_letters_task",
            "schedule": 3600.0,
        },
        "probe-ai-providers-every-5min": {
            "task": "queue_worker.tasks.probe_ai_providers",
            "schedule": 300.0,
        },
    },
)
