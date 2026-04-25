from celery import Celery

from config import settings

celery = Celery("votevault", broker=settings.redis_url, backend=settings.redis_url)


@celery.task
def health_task() -> str:
    return "ok"
