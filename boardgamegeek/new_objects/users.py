# coding: utf-8
"""
:mod:`boardgamegeek.user` - BoardGameGeek "Users"
=================================================

.. module:: boardgamegeek.user
   :platform: Unix, Windows
   :synopsis: class handling user information

.. moduleauthor:: Cosmin Luță <q4break@gmail.com>

"""
from typing import Optional, List
from pydantic import BaseModel
import datetime

from ..new_objects.things import Thing


class UserBuddy(Thing):
    ...


class UserGuild(Thing):
    """An id and name for a Guild."""
    ...


class UserHotItem(Thing):
    ...


class UserTopItem(Thing):
    ...



class User(Thing):
    """
    Information about an user.
    """
    firstname: Optional[str] = None
    lastname: Optional[str] = None
    avatarlink: Optional[str] = None
    yearregistered: int
    lastlogin: datetime.datetime
    stateorprovince: Optional[str] = None
    webaddress: Optional[str] = None
    xboxaccount: Optional[str] = None
    wiiaccount: Optional[str] = None
    battlenetaccount: Optional[str] = None
    steamaccount: Optional[str] = None
    psnaccount: Optional[str] = None
    traderating: int
    buddies: List[UserBuddy] = []
    total_buddies: int = 0
    guilds: List[UserGuild] = []
    total_guilds: int = 0
    hot: List[UserHotItem] = []
    top: List[UserTopItem] = []

