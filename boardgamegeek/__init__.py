# coding: utf-8
"""
.. module:: boardgamegeek
   :platform: Unix, Windows
   :synopsis: interface to boardgamegeek.com

.. moduleauthor:: Cosmin Luță <q4break@gmail.com>
"""

from .api import BGGClient, BGGRestrictPlaysTo, BGGRestrictSearchResultsTo, BGGRestrictCollectionTo
from .legacy_api import BGGClientLegacy
from .exceptions import BGGError, BGGApiError, BGGApiTimeoutError, BGGValueError, BGGItemNotFoundError

from .client import LimiterSession, MemoryCachedLimiterSession, SQLiteCachedLimiterSession

from .consts import BGGRestrictDomainTo, BGGChoose

from importlib.metadata import version

__version__ = version("boardgamegeek")


__all__ = ["BGGClient", "BGGChoose", "BGGRestrictSearchResultsTo", "BGGRestrictPlaysTo", "BGGRestrictDomainTo",
           "BGGRestrictCollectionTo", "BGGError", "BGGValueError", "BGGApiError",
           "BGGApiTimeoutError", "BGGItemNotFoundError",
           "LimiterSession", "MemoryCachedLimiterSession", "SQLiteCachedLimiterSession"]
__all__.extend(["BGGClientLegacy"])



