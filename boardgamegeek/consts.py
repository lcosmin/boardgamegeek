from enum import Enum



class BGGChoose(Enum):
    """
    Constants indicating how a game should be chosen when performing a search by name
    """

    FIRST = "first"
    RECENT = "recent"
    BEST_RANK = "best-rank"


class BGGRestrictDomainTo(Enum):
    """
    Constants used in BoardGameGeek.user() calls, for specifying what hot/top items should be restricted to
    """

    BOARD_GAME = "boardgame"
    RPG = "rpg"
    VIDEO_GAME = "videogame"




class BGGRestrictSearchResultsTo(Enum):
    """
    Item types that should be included in search results
    """

    RPG = "rpgitem"
    VIDEO_GAME = "videogame"
    BOARD_GAME = "boardgame"
    BOARD_GAME_EXPANSION = "boardgameexpansion"



class BGGRestrictPlaysTo(Enum):
    BOARD_GAME = "boardgame"
    BOARD_GAME_EXTENSION = "boardgameexpansion"
    BOARD_GAME_ACCESSORY = "boardgameaccessory"
    RPG = "rpgitem"
    VIDEO_GAME = "videogame"


class BGGRestrictCollectionTo(Enum):
    BOARD_GAME = "boardgame"
    BOARD_GAME_EXTENSION = "boardgameexpansion"
    BOARD_GAME_ACCESSORY = "boardgameaccessory"
    RPG = "rpgitem"
    RPG_ISSUE = "rpgissue"
    VIDEO_GAME = "videogame"


class BGGHotItemChoices(Enum):
    BOARD_GAME = "boardgame"
    RPG = "rpg"
    VIDEO_GAME = "videogame"
    BOARD_GAME_PERSON = "boardgameperson"
    RPG_PERSON = "rpgperson"
    BOARD_GAME_COMPANY = "boardgamecompany"
    RPG_COMPANY = "rpgcompany"
    VIDEO_GAME_COMPANY = "videogamecompany"
