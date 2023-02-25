# coding: utf-8

"""
:mod:`boardgamegeek.hotitems` - BoardGameGeek "Hot Items"
=========================================================

.. module:: boardgamegeek.hotitems
   :platform: Unix, Windows
   :synopsis: classes for handling hot items information

.. moduleauthor:: Cosmin Luță <q4break@gmail.com>
"""
from typing import List, Optional
from pydantic import BaseModel

from ..new_objects.things import Thing
from ..exceptions import BGGError
from ..utils import fix_url


class HotItem(Thing):
    """
    A hot item from a list. Can refer to either an item (``boardgame``, ``videogame``, etc.), a person (``rpgperson``,
    ``boardgameperson``) or even a company (``boardgamecompany``, ``videogamecompany``), depending on the type of hot
    list retrieved.
    """
    rank: int
    yearpublished: Optional[int] = None
    thumbnail: str


class HotItems(BaseModel):
    """
    A collection of :py:class:`boardgamegeek.hotitems.HotItem`
    """
    items: List[HotItem] = []

    def __len__(self) -> int:
        return len(self.items)

    def __iter__(self):
        for item in self.items:
            yield item
