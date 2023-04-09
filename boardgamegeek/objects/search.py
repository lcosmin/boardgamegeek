# coding: utf8
"""
:mod:`boardgamegeek.search` - Search results
============================================

.. module:: boardgamegeek.search
   :platform: Unix, Windows
   :synopsis: classes for handling search results

.. moduleauthor:: Cosmin Luță <q4break@gmail.com>

"""
from typing import Optional
from enum import Enum

from .things import Thing
from boardgamegeek.exceptions import BGGError
from boardgamegeek.utils import fix_unsigned_negative


class SearchItemType(Enum):
    """
    Item types that should be included in search results
    """

    RPG = "rpgitem"
    VIDEO_GAME = "videogame"
    BOARD_GAME = "boardgame"
    BOARD_GAME_ACCESSORY = "boardgameaccessory"
    BOARD_GAME_EXPANSION = "boardgameexpansion"


class SearchResult(Thing):
    """
    Result of a search
    """
    yearpublished: Optional[int] = None
    type: SearchItemType
    name_type: str

    # def __init__(self, data):
    #     self._yearpublished = None
    #     if "yearpublished" in data:
    #         if type(data["yearpublished"]) not in [int, type(None)]:
    #             raise BGGError("yearpublished is not valid")

    #         self._yearpublished = fix_unsigned_negative(data["yearpublished"])

    #     super(SearchResult, self).__init__(data)

    # @property
    # def type(self):
    #     return self._data["type"]

    # @property
    # def year(self):
    #     return self._yearpublished
