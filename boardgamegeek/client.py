import logging
import inspect
from typing import Optional, Union, Iterable, TYPE_CHECKING


from requests import Session
from requests_cache import CacheMixin
from requests_cache.backends.base import BaseCache
from requests_cache.backends.sqlite import SQLiteCache
from requests_ratelimiter import LimiterMixin


log = logging.getLogger("boardgamegeek2.client")

if TYPE_CHECKING:
    import xml
    from pathlib import Path
    from requests_ratelimiter import Limiter


class LimiterSession(LimiterMixin, Session):
    """A requests Session with rate limiting support."""

    def __init__(
        self,
        per_second: float = 0,
        per_minute: float = 0,
        per_hour: float = 0,
        per_day: float = 0,
        per_month: float = 0,
        burst: float = 1,
        limiter: "Limiter" = None,
        max_delay: Union[int, float] = None,
        per_host: bool = True,
        limit_statuses: Iterable[int] = (202, 429,),
        **kwargs,
    ):
        frame = inspect.currentframe()
        args, _, _, vals = inspect.getargvalues(frame)
        msg = ",".join([f"{arg}={vals[arg]}" for arg in args])
        log.debug(f"LimiterSession.__init__({msg})")

        super().__init__(
            per_second=per_second,
            per_minute=per_minute,
            per_hour=per_hour,
            per_day=per_day,
            per_month=per_month,
            burst=burst,
            limiter=limiter,
            max_delay=max_delay,
            per_host=per_host,
            limit_statuses=limit_statuses,
            **kwargs,
        )


class MemoryCachedLimiterSession(CacheMixin, LimiterSession):
    def __init__(self, expire_after_seconds: int = 3600, **kwargs):
        super().__init__(
            backend=BaseCache(),
            expire_after=expire_after_seconds,
            allowable_codes=[200],
            allowable_methods=["GET"],
            **kwargs,
        )


class SqliteCachedLimiterSession(CacheMixin, LimiterSession):
    def __init__(
        self,
        cache_path: Union["Path", str],
        expire_after_seconds: int = 24 * 60 * 60,  # 1 day
        **kwargs,
    ):
        super().__init__(
            backend=SQLiteCache(db_path=cache_path),
            expire_after=expire_after_seconds,
            allowable_codes=[200],
            allowable_methods=["GET"],
            **kwargs,
        )
