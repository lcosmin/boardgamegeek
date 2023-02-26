from typing import List, Optional
from enum import Enum

from pydantic import BaseModel

from .artists import BoardGameArtist
from .versions import BoardGameVersion
from .stats import CollectionItemStats, BoardGameStats
from .comments import BoardGameComment
from .expansions import BoardGameExpansion, BoardGameExpandee
from .families import BoardGameFamily
from .categories import BoardGameCategory
from .implementations import BoardGameImplementation
from .mechanics import BoardGameMechanic
from .designers import BoardGameDesigner
from .publishers import BoardGamePublisher
from .polls import SuggestedNumplayersPoll, SuggestedPlayerAgePoll, LanguageDependencePoll
from .polls import NumplayersPollResult, PollResult, LanguageDependencePollResult
from .videos import BoardGameVideo




class ItemType(Enum):
    BOARD_GAME = "boardgame"
    BOARD_GAME_EXPANSION = "boardgameexpansion"
    BOARD_GAME_ACCESSORY = "boardgameaccessory"
    RPG = "rpgitem"
    RPG_ISSUE = "rpgissue"
    VIDEO_GAME = "videogame"



class BaseGame(BaseModel):

    id: int
    name: str

    thumbnail: Optional[str] = None
    image: Optional[str] = None
    versions: List[BoardGameVersion] = []
    yearpublished: int

    minplayers: Optional[int] = None
    maxplayers: Optional[int] = None
    minplaytime: Optional[int] = None
    maxplaytime: Optional[int] = None
    playingtime: Optional[int] = None

    # TODO: stats should be in derived classes

    # def __init__(self, data):



    #     self._versions = []
    #     self._versions_set = set()

    #     try:
    #         self._year_published = fix_unsigned_negative(data["yearpublished"])
    #     except:
    #         self._year_published = None

    #     for version in data.get("versions", []):
    #         try:
    #             if version["id"] not in self._versions_set:
    #                 self._versions.append(BoardGameVersion(version))
    #                 self._versions_set.add(version["id"])
    #         except KeyError:
    #             raise BGGError("invalid version data")

    #     super(BaseGame, self).__init__(data)


class CollectionBoardGame(BaseGame):
    """
    A boardgame retrieved from the collection information, which has less information than the one retrieved
    via the /thing api and which also contains some user-specific information.
    """

    stats: CollectionItemStats

    # TODO: does this need to have a type ?

    lastmodified: str   # TODO: datetime.datetime ?
    versions: List[BoardGameVersion] = []
    numplays: int = 0
    own: bool = False
    preordered: bool = False
    prevowned: bool = False
    want: bool = False
    wanttobuy: bool = False
    fortrade: bool = False
    wishlist: bool = False
    wishlistpriority: Optional[int] = None
    comment: str = ""

    # def __init__(self, data):
    #     if "stats" not in data:
    #         raise BGGError("invalid data")

    #     super(CollectionBoardGame, self).__init__(data)


    #     print(f"YOYOY: {data['stats']}")

    #     self._stats = data["stats"]

    @property
    def version(self):
        if self.versions:
            return self.versions[0]
        else:
            return None


class BoardGame(BaseGame):
    """
    Object containing information about a board game
    """
    stats: BoardGameStats
    description: str = ""
    comments: List[BoardGameComment] = []
    alternative_names: List[str]
    families: List[BoardGameFamily]
    expansions: List[BoardGameExpansion]
    expands: List[BoardGameExpandee]
    implementations: List[BoardGameImplementation]
    versions: List[BoardGameVersion] = []
    categories: List[BoardGameCategory]
    mechanics: List[BoardGameMechanic]
    designers: List[BoardGameDesigner]
    publishers: List[BoardGamePublisher]
    artists: List[BoardGameArtist]
    videos: List[BoardGameVideo] = []
    accessory: bool
    expansion: bool
    minage: Optional[int] = None

    suggested_numplayers: Optional[SuggestedNumplayersPoll] = None
    suggested_playerage: Optional[SuggestedPlayerAgePoll] = None
    language_dependence: Optional[LanguageDependencePoll] = None


    @property
    def bgg_rank(self) -> Optional[int]:
        return self.stats.bgg_rank


    # def __init__(self, data):


    #     self._stats = data["stats"]

    #     self._expansions = []                      # list of Thing for the expansions
    #     self._expansions_set = set()               # set for making sure things are unique
    #     for exp in data.get("expansions", []):
    #         try:
    #             if exp["id"] not in self._expansions_set:
    #                 self._expansions_set.add(exp["id"])
    #                 self._expansions.append(Thing(exp))
    #         except KeyError:
    #             raise BGGError("invalid expansion data")

    #     self._expands = []                         # list of Thing which this item expands
    #     self._expands_set = set()                  # set for keeping things unique
    #     for exp in data.get("expands", []):        # for all the items this game expands, create a Thing
    #         try:
    #             if exp["id"] not in self._expands_set:
    #                 self._expands_set.add(exp["id"])
    #                 self._expands.append(Thing(exp))
    #         except KeyError:
    #             raise BGGError("invalid expanded game data")

    #     self._videos = []
    #     self._videos_ids = set()
    #     for video in data.get("videos", []):
    #         try:
    #             if video["id"] not in self._videos_ids:
    #                 self._videos.append(BoardGameVideo(video))
    #                 self._videos_ids.add(video["id"])
    #         except KeyError:
    #             raise BGGError("invalid video data")

    #     self._comments = []
    #     for comment in data.get("comments", []):
    #         self.add_comment(comment)

    #     self._player_suggestion = []
    #     if "suggested_players" in data and "results" in data["suggested_players"]:
    #         for count, result in data["suggested_players"]["results"].items():
    #             suggestion_data = {"player_count": count,
    #                                "best": result["best_rating"],
    #                                "recommended": result["recommended_rating"],
    #                                "not_recommended": result["not_recommended_rating"]}
    #             self._player_suggestion.append(PlayerSuggestion(suggestion_data))

    #     super(BoardGame, self).__init__(data)


    # def add_comment(self, data):
    #     self._comments.append(BoardGameComment(data))

    # def add_expanded_game(self, data):
    #     """
    #     Add a game expanded by this one

    #     :param dict data: expanded game's data
    #     :raises: :py:exc:`boardgamegeek.exceptions.BoardGameGeekError` if data is invalid
    #     """
    #     try:
    #         if data["id"] not in self._expands_set:
    #             self._data["expands"].append(data)
    #             self._expands_set.add(data["id"])
    #             self._expands.append(Thing(data))
    #     except KeyError:
    #         raise BGGError("invalid expanded game data")

