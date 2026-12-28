from slowapi import Limiter
from slowapi.util import get_remote_address

from app.core.config import settings


storage_uri = settings.redis_url or "memory://"

limiter = Limiter(
    key_func=get_remote_address,
    default_limits=[],
    storage_uri=storage_uri,
)
