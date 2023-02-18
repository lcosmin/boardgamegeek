from typing import Optional, List

from pydantic import BaseModel


class BoardGameRank(BaseModel):
    """BGGRank contains the rank information of a BGG item.

    Args:
        BaseModel (_type_): _description_

    Returns:
        _type_: _description_
    """
    id: int
    name: str
    type: Optional[str] = None
    friendlyname: str
    value: Optional[int] = None
    bayesaverage: Optional[float] = None

    # @property
    # def friendly_name(self) -> str:
    #     return self.friendlyname


class BoardGameBaseStat(BaseModel):

    ranks: List[BoardGameRank]
    usersrated: int
    average: float
    bayesaverage: float
    median: int
    stddev: float

    @property
    def rating_average(self):
        return self.average

    @property
    def rating_bayes_average(self):
        return self.bayesaverage

    @property
    def rating_stddev(self):
        return self.stddev

    @property
    def rating_median(self):
        return self.median


class CollectionItemStats(BoardGameBaseStat):

    value: Optional[int] = None

    @property
    def rating_value(self) -> Optional[int]:
        return self.value



class BoardGameStats(BoardGameBaseStat):
    """
    Statistics about a board game
    """
    owned: int
    trading: int
    wanting: int
    wishing: int
    numcomments: int
    numweights: int
    averageweight: float
    bgg_rank: Optional[int] = None


    # @property
    # def bgg_rank(self) -> Optional[int]:
    #     if self._bgg_rank == -1:
    #         # look for the board game rank
    #         for rank in self.ranks:
    #             if rank.type == "subtype" and rank.id == 1:
    #                 self._bgg_rank = rank.value
    #                 break
    #         else:
    #             self._bgg_rank = None
    #     return self._bgg_rank



    # def __init__(self, **data):
    #     bgg_rank = None
    #     for r in data.get("ranks", []):
    #         if r.name == "boardgame":
    #             try:
    #                 bgg_rank = int(r.value)
    #                 break
    #             except (KeyError, TypeError):
    #                 pass

    #     super(BoardGameStats, self).__init__(bgg_rank=bgg_rank, **data)


