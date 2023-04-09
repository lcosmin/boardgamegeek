# coding: utf-8
"""
:mod:`boardgamegeek.guild` - Guild information
==============================================

.. module:: boardgamegeek.guild
   :platform: Unix, Windows
   :synopsis: classes for storing guild information

.. moduleauthor:: Cosmin Luță <q4break@gmail.com>

"""

from typing import Optional, List
import datetime

from pydantic import BaseModel


class GuildMember(BaseModel):
    name: str
    date: datetime.datetime


class Guild(BaseModel):
    """
    Class containing guild information
    """
    id: int
    name: str
    description: str = ""
    category: str = ""
    city: Optional[str] = None
    country: Optional[str] = None
    addr1: Optional[str] = None
    addr2: Optional[str] = None
    postalcode: Optional[str] = None
    stateorprovince: Optional[str] = None
    manager: Optional[str] = None
    website: Optional[str] = None
    members: List[GuildMember] = []
    members_count: int = 0


    # def _format(self, log):
    #     log.info("id         : {}".format(self.id))
    #     log.info("name       : {}".format(self.name))
    #     log.info("category   : {}".format(self.category))
    #     log.info("manager    : {}".format(self.manager))
    #     log.info("website    : {}".format(self.website))
    #     log.info("description: {}".format(self.description))
    #     log.info("country    : {}".format(self.country))
    #     log.info("state      : {}".format(self.state))
    #     log.info("city       : {}".format(self.city))
    #     log.info("address    : {}".format(self.address))
    #     log.info("postal code: {}".format(self.postalcode))
    #     if self.members:
    #         log.info("{} members".format(len(self.members)))
    #         for i in self.members:
    #             log.info(" - {}".format(i))

    # def __init__(self, data):

    #     kw = copy(data)

    #     if "members" in kw:
    #         self._members = set(kw.pop("members"))
    #     else:
    #         self._members = set()

    #     super(Guild, self).__init__(kw)


    @property
    def address(self) -> Optional[str]:
        """
        :return: address (both fields concatenated)
        :rtype: str
        :return: None if n/a
        """
        address = ""
        if self.addr1:
            address += self.addr1

        if self.addr2:
            if len(address):
                address += " "  # delimit the two address fields by a space
            address += self.addr2

        return address if address else None


    def __len__(self):
        return len(self.members)

    def __iter__(self):
        return iter(self.members)
