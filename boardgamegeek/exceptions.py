# coding: utf-8
"""
:mod:`boardgamegeek.exceptions` - Exceptions
============================================

.. module:: boardgamegeek.exceptions
   :platform: Unix, Windows
   :synopsis: exceptions used in the package

.. moduleauthor:: Cosmin Luță <q4break@gmail.com>
"""


class BGGValueError(ValueError):
    """ invalid parameters """
    pass


class BGGError(Exception):
    pass


class BGGMalformedResponseError(BGGError):
    """The returned XML is invalid or has an unexpected structure."""


class BGGItemNotFoundError(BGGError):
    """ Requested item was not found """
    pass


class BGGApiError(BGGError):
    """ An error related to the BGG XML2 API """
    pass


class BGGApiTemporaryError(BGGApiError):
    """A temporary API error which can be retried"""
    pass


class BGGApiTimeoutError(BGGApiTemporaryError):
    """ Network timeout """
    pass


BoardGameGeekError = BGGError
BoardGameGeekTimeoutError = BGGApiTimeoutError
BoardGameGeekAPIError = BGGApiError
