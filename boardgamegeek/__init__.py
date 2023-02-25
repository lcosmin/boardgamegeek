# coding: utf-8
"""
.. module:: boardgamegeek
   :platform: Unix, Windows
   :synopsis: interface to boardgamegeek.com

.. moduleauthor:: Cosmin Luță <q4break@gmail.com>
"""

from .api import BGGClient, BGGRestrictCollectionTo
from .new_objects.search import SearchItemType
from .legacy_api import BGGClientLegacy
from .exceptions import BGGError, BGGApiError, BGGApiTimeoutError, BGGItemNotFoundError

from .client import LimiterSession, MemoryCachedLimiterSession, SqliteCachedLimiterSession

from .consts import BGGRestrictDomainTo, SearchResultChoice

from importlib.metadata import version

__version__ = version("boardgamegeek")


__all__ = ["BGGClient", "SearchResultChoice", "SearchItemType", "BGGRestrictDomainTo",
           "BGGRestrictCollectionTo", "BGGError", "BGGApiError",
           "BGGApiTimeoutError", "BGGItemNotFoundError",
           "LimiterSession", "MemoryCachedLimiterSession", "SqliteCachedLimiterSession"]
__all__.extend(["BGGClientLegacy"])



