from typing import Optional, List

from pydantic import BaseModel


from .games import CollectionBoardGame


class Collection(BaseModel):
    """
    A dictionary-like object represeting a ``Collection``

    :param dict data: a dictionary containing the collection data
    :raises: :py:class:`boardgamegeek.exceptions.BoardGameGeekError` in case of invalid data
    """

    items: List[CollectionBoardGame] = []
    # owner: str  <-- where is this set

    # def __init__(self, data: Dict[str, Any]):
    #     kw = copy(data)

    #     self._items: List[CollectionBoardGame] = []
    #     self.__game_ids: Set[int] = set()

    #     for game in kw.get("items", []):
    #         self.add_game(game)

    #     super(Collection, self).__init__(kw)

    # def add_game(self, game: Dict[str, Any]):
    #     """
    #     Add a game to the ``Collection``

    #     :param dict game: game data
    #     :raises: :py:class:`boardgamegeek.exceptions.BoardGameGeekError` in case of invalid data
    #     """
    #     try:
    #         # Collections can have duplicate elements (different collection ids), so don't add the same thing
    #         # multiple times
    #         if game["id"] not in self.__game_ids:
    #             self.__game_ids.add(game["id"])
    #             self._items.append(CollectionBoardGame(game))
    #     except KeyError:
    #         raise BGGError("invalid game data")

    # def __getitem__(self, item):
    #     return self._items.__getitem__(item)

    # def __str__(self):
    #     return "{}'s collection, {} items".format(self.owner, len(self))

    # def __repr__(self):
    #     return "Collection: (owner: {}, items: {})".format(self.owner, len(self))

    # def __len__(self):
    #     return len(self._items)

    # @property
    # def owner(self):
    #     """
    #     Return the collection's owner

    #     :returns: the collection's owner
    #     :rtype: str
    #     """
    #     return self._data.get("owner")

    # @property
    # def items(self):
    #     """
    #     Returns the items in the collection

    #     :returns: the items in the collection
    #     :rtype: list of :py:class:`boardgamegeek.games.CollectionBoardGame`
    #     """
    #     return self._items

    # def __iter__(self):
    #     for item in self._items:
    #         yield item

    # @property
    # def totalitems(self) -> int:
    #     return len(self.items)

    def __len__(self) -> int:
        return len(self.items)


    def __iter__(self):
        return iter(self.items)