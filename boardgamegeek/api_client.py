from typing import Optional, Dict, Any, TYPE_CHECKING
import logging
import time
from xml.etree.ElementTree import ParseError as ETParseError
import xml.etree.ElementTree as ET

import requests
import requests_cache


from .exceptions import BGGValueError, BGGApiRetryError, BGGItemNotFoundError, BGGApiError, BGGApiTimeoutError


log = logging.getLogger("api_client")


class HttpClient:
    def __init__(self, timeout: float = 15, retries: int = 3, retry_delay: float = 5):
        self.timeout = timeout
        self.retries = retries
        self.retry_delay = retry_delay
        self.client = requests.Session()

    def request_and_parse_xml(
        self,
        url: str,
        params: Optional[Dict[str, Any]] = None,
        timeout: Optional[float] = None,
        retries: Optional[int] = None,
        retry_delay: Optional[float] = None,
    ):
        """
        Downloads an XML from the specified url, parses it and returns the xml ElementTree.

        :param url: the address where to get the XML from
        :param params: dictionary containing the parameters which should be sent with the request
        :param timeout: number of seconds after which the request times out
        :param retries: number of retries to perform in case of timeout
        :param retry_delay: the amount of seconds to sleep when retrying an API call that returned 202
        :return: :py:func:`xml.etree.ElementTree` corresponding to the XML
        :raises: :py:class:`BGGApiRetryError` if this request should be retried after a short delay
        :raises: :py:class:`BGGApiError` if the response was invalid or couldn't be parsed
        :raises: :py:class:`BGGApiTimeoutError` if there was a timeout
        """

        if timeout is None:
            timeout = self.timeout

        if retries is None:
            retries = self.retries

        if retry_delay is None:
            retry_delay = self.retry_delay

        retr = retries

        # retry loop
        while retr >= 0:
            retr -= 1
            try:
                r = self.client.get(url, params=params, timeout=timeout)

                if r.status_code == 202:
                    if retries == 0:
                        # no retries have been requested, therefore raise exception to signal the application that it
                        # needs to retry
                        # (BoardGameGeek API says that on status code 202 the call should be retried after a delay)
                        raise BGGApiRetryError
                    elif retr == 0:
                        # retries were requested, but we reached 0. Signal the application that it needs to retry itself.
                        raise BGGApiRetryError(
                            "failed to retrieve data after {} retries".format(retries)
                        )
                    else:
                        # sleep for the specified delay and retry
                        log.debug(
                            "API call will be retried in {} seconds ({} more retries)".format(
                                retry_delay, retr
                            )
                        )
                        if retr >= 0:
                            time.sleep(retry_delay)
                            retry_delay *= 1.5
                        continue
                elif r.status_code == 404:
                    # Legacy API returns a 404 when geeklist is not found
                    log.warning("API returned 404, aborting")
                    raise BGGItemNotFoundError("data not found")
                elif r.status_code == 503:
                    # it seems they added some sort of protection which triggers when too many requests are made, in which
                    # case we get back a 503. Try to delay and retry
                    log.warning("API returned 503, retrying")
                    if retr >= 0:
                        time.sleep(retry_delay)
                        retry_delay *= 3
                    continue

                if not r.headers.get("content-type").lower().startswith("text/xml"):
                    raise BGGApiError("non-XML reply")

                return ET.fromstring(r.text)

            except requests.exceptions.Timeout:
                if retries == 0:
                    raise BGGApiTimeoutError
                elif retr == 0:
                    # ... reached 0 retries
                    raise BGGApiTimeoutError(
                        "failed to retrieve data after {} retries".format(retries)
                    )
                else:
                    log.debug(
                        "API request timeout, retrying {} more times w/timeout {}".format(
                            retr, timeout
                        )
                    )
                    timeout *= 2.5
                    continue

            except ETParseError as e:
                raise BGGApiError("error decoding BGG API response: {}".format(e))

            except (BGGApiRetryError, BGGApiTimeoutError, BGGItemNotFoundError):
                raise

            except Exception as e:
                raise BGGApiError("error fetching BGG API response: {}".format(e))

        raise BGGApiError("couldn't fetch data within the configured number of retries")


class MemoryCachedHttpClient(HttpClient):
    """Cache HTTP requests in memory"""

    def __init__(self, ttl: int):
        self.client = requests_cache.session.CachedSession(
            backend="memory", expire_after=ttl, allowable_codes=(200,)
        )


class SqliteCachedHttpClient(HttpClient):
    def __init__(self, path: str, ttl: int, fast_save: bool = True):
        self.client = requests_cache.session.CachedSession(
            cache_name=path,
            backend="sqlite",
            expire_after=ttl,
            extension="",
            fast_save=fast_save,
            allowable_codes=(200,),
        )
