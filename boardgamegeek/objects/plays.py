# coding: utf-8
"""
:mod:`boardgamegeek.plays` - BoardGameGeek "Plays"
==================================================

.. module:: boardgamegeek.plays
   :platform: Unix, Windows
   :synopsis: classes for handling plays/play sessions

.. moduleauthor:: Cosmin Luță <q4break@gmail.com>

"""
from typing import List, Optional
from pydantic import BaseModel
import datetime
from enum import Enum

from boardgamegeek.exceptions import BGGError


class PlayItemType(Enum):
    BOARD_GAME = "boardgame"
    BOARD_GAME_EXTENSION = "boardgameexpansion"
    BOARD_GAME_ACCESSORY = "boardgameaccessory"
    BOARD_GAME_INTEGRATION = "boardgameintegration"
    BOARD_GAME_COMPILATION = "boardgamecompilation"
    BOARD_GAME_IMPLEMENTATION = "boardgameimplementation"
    RPG = "rpg"
    RPG_ITEM = "rpgitem"
    VIDEO_GAME = "videogame"



class PlayParticipant(BaseModel):
    """A participant in a play session

    Args:
        BaseModel (_type_): _description_
    """

    username: str = ""
    user_id: int
    name: str = ""
    startposition: str = ""
    new: int = 0
    win: int = 0
    rating: int = 0
    score: str = ""
    color: str = ""


class PlayItem(BaseModel):
    """Information about the item (e.g. boardgame) played during a play session

    Args:
        BaseModel (_type_): _description_
    """
    id: int
    name: str
    subtypes: List[PlayItemType] = []



class Play(BaseModel):
    """A play session.

    Args:
        BaseModel (_type_): _description_
    """
    id: int
    date: datetime.datetime
    quantity: int = 0
    length: int = 0
    incomplete: bool = False
    nowinstats: bool = False
    location: str = ""
    item: PlayItem
    comments: str = ""
    players: List[PlayParticipant] = []
    userid: Optional[int] = None        # this is set when dealing with game plays


class Plays(BaseModel):
    """
    A list of play sessions, associated either to an user or to a game.

    :param dict data: a dictionary containing the collection data
    """
    userid: Optional[int] = None
    username: Optional[str] = None
    total: int
    # plays_count : int ??
    plays: List[Play] = []


    def __len__(self) -> int:
        return len(self.plays)
