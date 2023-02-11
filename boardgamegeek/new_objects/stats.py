from typing import Optional, List

from pydantic import BaseModel


class BGGRank(BaseModel):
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

    @property
    def friendly_name(self) -> str:
        return self.friendlyname


class BGGBaseStat(BaseModel):

    ranks: List[BGGRank]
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




class CollectionItemStats(BGGBaseStat):

    value: Optional[int] = None

			# <rating value="N/A">
			# 	<usersrated value="9803" />
			# 	<average value="7.56265" />
			# 	<bayesaverage value="7.21738" />
			# 	<stddev value="1.3353" />
			# 	<median value="0" />
			# 	<ranks>
			# 		<rank type="subtype" id="1" name="boardgame" friendlyname="Board Game Rank"
			# 			value="253" bayesaverage="7.21738" />
			# 		<rank type="family" id="5497" name="strategygames"
			# 			friendlyname="Strategy Game Rank" value="166" bayesaverage="7.29923" />
			# 	</ranks>
			# </rating>

    @property
    def rating_value(self) -> Optional[int]:
        return self.value



class BoardGameStats(BGGBaseStat):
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

    @property
    def users_owned(self):
        """
        :return: number of users owning this game
        :rtype: integer
        :return: ``None`` if n/a
        """
        return self.owned

    @property
    def users_trading(self):
        """
        :return: number of users trading this game
        :rtype: integer
        :return: ``None`` if n/a
        """
        return self.trading

    @property
    def users_wanting(self):
        """
        :return: number of users wanting this game
        :rtype: integer
        :return: ``None`` if n/a
        """
        return self.wanting

    @property
    def users_wishing(self):
        """
        :return: number of users wishing for this game
        :rtype: integer
        :return: ``None`` if n/a
        """
        return self.wishing

    @property
    def users_commented(self):
        """
        :return: number of user comments
        :rtype: integer
        :return: ``None`` if n/a
        """
        return self.numcomments

    @property
    def rating_num_weights(self):
        """
        :return:
        :rtype: integer
        :return: ``None`` if n/a
        """
        return self.numweights

    @property
    def rating_average_weight(self):
        """
        :return: average weight
        :rtype: float
        :return: ``None`` if n/a
        """
        return self.averageweight
