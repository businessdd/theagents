import os
import redis
from django.conf import settings

redis_url = (
    os.getenv("REDIS_URL")
    if settings.CELERY_BROKER_ENABLED
    else "redis://127.0.0.1:6379/0"
)

redis_client = redis.Redis.from_url(
    redis_url,
    decode_responses=True
)
