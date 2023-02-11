import logging
from typing import Optional, Union, Any, Dict, TYPE_CHECKING


from requests import Session
from requests_cache import CacheMixin
from requests_cache.backends.base import BaseCache
from requests_cache.backends.sqlite import SQLiteCache
from requests_ratelimiter import LimiterMixin


from .exceptions import BGGApiError, BGGApiTimeoutError


log = logging.getLogger("boardgamegeek2.client")

if TYPE_CHECKING:
    import xml
    from pathlib import Path


"""
        if non_retriable_codes is None:
            non_retriable_codes = [200, 404]

        # Create a new retry policy. This will control how the request will be retried in case of failures
        retry_policy = self.retry_policy_factory()
        keep_retrying = True

        last_exc: Optional[Exception] = None

        while keep_retrying:
            try:
                log.debug(f"sending GET request, args: {args}, kw {kw}")
                res = self.client.get(*args, **kw)

                http_status = res.status_code
                log.debug(f"API returned status {http_status}")

                if http_status in non_retriable_codes:
                    return res

                keep_retrying = retry_policy.delay(http_status_code=http_status)

            except requests.exceptions.Timeout as e:
                last_exc = BGGApiTimeoutError()
                log.error(f"timeout while performing request: {e}")
                keep_retrying = retry_policy.delay()

            except Exception as e:
                last_exc = BGGApiError(f"unexpected error: {e}")
                log.error(f"unexpected error while performing request: {e}")
                keep_retrying = retry_policy.delay()

        if last_exc:
            raise last_exc

        # This point shouldn't be reached
        raise Exception("unable to fetch an answer from the API")


"""


class LimiterSession(LimiterMixin, Session):
    """A requests Session with rate limiting support."""

    def __init__(self, per_minute: float = 60, **kwargs):  # FIXME: define constant
        super().__init__(per_minute=per_minute, **kwargs)


class MemoryCachedLimiterSession(CacheMixin, LimiterSession):
    def __init__(self, expire_after_seconds: int = 3600, **kwargs):
        super().__init__(
            backend=BaseCache(),
            expire_after=expire_after_seconds,
            allowable_codes=[200],
            allowable_methods=["GET"],
            **kwargs,
        )


class SQLiteCachedLimiterSession(CacheMixin, LimiterSession):
    def __init__(
        self,
        cache_path: Union["Path", str],
        expire_after_seconds: int =  24 * 60 * 60,       # 1 day
        **kwargs,
    ):
        super().__init__(
            backend=SQLiteCache(db_path=cache_path),
            expire_after=expire_after_seconds,
            allowable_codes=[200],
            allowable_methods=["GET"],
            **kwargs,
        )

