# coding: utf-8
import datetime
import pydantic
import requests
import pytest
import sys
import time

from _common import *
from boardgamegeek import BGGApiError, BGGItemNotFoundError, SearchResultChoice
from boardgamegeek.new_objects.games import BoardGameVideo, BoardGameVersion, BoardGame
from boardgamegeek.new_objects.stats import BoardGameRank


def test_get_unknown_game_info(mocked_bgg: BGGClient):
    with pytest.raises(BGGItemNotFoundError):
        game = mocked_bgg.game(TEST_INVALID_GAME_NAME)


def test_get_game_with_invalid_parameters(mocked_bgg: BGGClient):
    with pytest.raises(ValueError):
        mocked_bgg.game(name=None, game_id=None)


    with pytest.raises(ValueError):
        mocked_bgg.game(name=None)

    for invalid in ["", "asd"]:
        with pytest.raises(pydantic.ValidationError):
            mocked_bgg.game(name=None, game_id=invalid)

    with pytest.raises(ValueError):
        mocked_bgg.game(name=None, game_id=None)


def check_game(game: BoardGame):
    assert game is not None
    assert game.name == TEST_GAME_NAME
    assert game.id == TEST_GAME_ID
    assert game.yearpublished == 2007

    assert [m.name for m in game.mechanics] == [
        "Automatic Resource Growth",
        "Closed Drafting",
        "Enclosure",
        "Hand Management",
        "Increase Value of Unchosen Resources",
        "Solo / Solitaire Game",
        "Turn Order: Claim Action",
        "Variable Player Powers",
        "Worker Placement",
    ]

    assert game.minplayers == 1
    assert game.maxplayers == 5
    assert (
        game.thumbnail
        == "https://cf.geekdo-images.com/dDDo2Hexl80ucK1IlqTk-g__thumb/img/GHGdnCfeysoP_34gLnofJcNivW8=/fit-in/200x150/filters:strip_icc()/pic831744.jpg"
    )
    assert (
        game.image
        == "https://cf.geekdo-images.com/dDDo2Hexl80ucK1IlqTk-g__original/img/toobKoejPiHpfpHk4SYd1UAJafw=/0x0/filters:format(jpeg)/pic831744.jpg"
    )
    assert game.playingtime is not None and game.playingtime > 100
    assert game.minage == 12

    assert [(c.id, c.name) for c in game.categories] == [
        (1089, "Animals"),
        (1021, "Economic"),
        (1013, "Farming"),
    ]

    assert [(f.id, f.name) for f in game.families] == [
        (7530, "Animals: Cattle / Cows"),
        (7523, "Animals: Horses"),
        (7379, "Animals: Pigs"),
        (7481, "Animals: Sheep"),
        (64990, "Components: Meeples (Animal) / Animeeples"),
        (68769, "Components: Wooden pieces & boards"),
        (70361, "Digital Implementations: Boiteajeux"),
        (3865, "Game: Agricola"),
        (27646, "Mechanism: Tableau Building"),
        (69363, "Occupation: Farmer"),
        (5666, "Players: Games with Solitaire Rules"),
        (3866, "Series: Harvest (Uwe Rosenberg)"),
        (5841, "Theme: Food / Cooking"),
    ]

    assert [(i.id, i.name) for i in game.implementations] == [
        (200680, "Agricola (Revised Edition)"),
		(119890, "Agricola: All Creatures Big and Small"),
        (255262, "Agricola: All Creatures Big and Small – The Big Box"),
        (210625, "Agricola: Expansion for 5 and 6 Players"),
		(205418, "Agricola: Family Edition"),
		(102794, "Caverna: The Cave Farmers"),
    ]

    assert [(g.id, g.name) for g in game.designers] == [(10, "Uwe Rosenberg")]
    assert [(a.id, a.name) for a in game.artists] == [(11507, "Klemens Franz")]

    assert [(p.id, p.name) for p in game.publishers] == [
        (234, "Lookout Games"),
        (267, "999 Games"),
        (7162, "Brain Games"),
        (14813, "Compaya.hu: Gamer Café Kft."),
        (2366, "Devir"),
        (5657, "Filosofia Éditions"),
        (8832, "Funforge"),
        (1391, "Hobby Japan"),
        (18852, "Hobby World"),
        (6275, "HomoLudicus"),
        (8291, "Korea Boardgames Co., Ltd."),
        (5812, "Lacerta"),
        (7992, "MINDOK"),
        (8313, "Smart Ltd"),
        (3888, "Stratelibri"),
        (9234, "Swan Panasia Co., Ltd."),
        (2861, "Ystari Games"),
        (538, "Z-Man Games"),
    ]

    assert "Агрикола" in game.alternative_names
    assert "아그리콜라" in game.alternative_names

    assert game.description

    assert game.stats.usersrated == 69307
    assert game.stats.average == 7.90112
    assert game.stats.bayesaverage == 7.77867
    assert game.stats.stddev == 1.54887
    assert game.stats.median == 0.0
    assert game.stats.numweights == 6218
    assert game.stats.averageweight == 3.637
    #assert game.stats.bgg_rank == 15        # FIXME: bgg_rank is not set
    assert game.stats.owned == 82000
    assert game.stats.trading == 1350
    assert game.stats.wanting == 1142
    assert game.stats.wishing == 11591
    assert game.stats.numcomments == 13340

    assert [(e.id, e.name) for e in game.expansions] == [
		(59158, "Agricola CZ-Deck"),
		(113413, "Agricola Ereigniskarten"),
		(38733, "Agricola X-Deck"),
		(37235, "Agricola Z-Deck"),
		(292850, "Agricola: Agricola Meets Newdale"),
		(242392, "Agricola: Animal trainer"),
		(131403, "Agricola: Belgium Deck"),
		(150732, "Agricola: Bielefeld Deck"),
		(132592, "Agricola: Brakelhühner Promo Card"),
		(247720, "Agricola: Bubulcus Deck"),
		(263965, "Agricola: Changelings"),
		(242391, "Agricola: Clay deposit"),
		(109012, "Agricola: De Lage Landen"),
		(43018, "Agricola: Farmers of the Moor"),
		(242390, "Agricola: Feed pellets"),
		(166463, "Agricola: France Deck"),
		(85704, "Agricola: Gamers' Deck"),
		(183316, "Agricola: Glon­na­cker"),
		(242388, "Agricola: Guildmaster"),
		(39090, "Agricola: L-Deck"),
		(103182, "Agricola: NL-Deck"),
		(39256, "Agricola: Ö-Deck"),
		(242389, "Agricola: Pelts"),
		(130847, "Agricola: Pi-Deck"),
		(242350, "Agricola: Rancher"),
		(240737, "Agricola: Rozšíření"),
		(73833, "Agricola: The Goodies Expansion"),
		(83697, "Agricola: The Legen*dairy Forest-Deck"),
		(38641, "Agricola: Through the Seasons"),
		(279703, "Agricola: Times they are a-changing"),
		(103183, "Agricola: World Championship Deck – 2011"),
		(114557, "Improved Farming & Disasters (fan expansion for Agricola)"),
		(73500, "The MY Deck (fan expansion for Agricola)"),
    ]

    # check for videos
    assert type(game.videos) == list
    assert len(game.videos) > 0
    for vid in game.videos:
        assert type(vid) == BoardGameVideo
        assert type(vid.id) == int
        assert type(vid.name) in STR_TYPES_OR_NONE
        assert type(vid.category) in STR_TYPES_OR_NONE
        assert type(vid.language) in STR_TYPES_OR_NONE
        assert type(vid.username) in STR_TYPES_OR_NONE
        assert vid.link is not None and vid.link.startswith("http")
        assert type(vid.userid) == int
        assert type(vid.postdate) == datetime.datetime

    # check for versions
    assert type(game.versions) == list
    assert len(game.versions) > 0
    for ver in game.versions:
        assert type(ver) == BoardGameVersion
        assert type(ver.id) == int
        assert type(ver.name) in STR_TYPES_OR_NONE
        assert type(ver.language) in STR_TYPES_OR_NONE
        assert type(ver.publisher) in STR_TYPES_OR_NONE
        assert type(ver.artist) in STR_TYPES_OR_NONE
        assert type(ver.productcode) in STR_TYPES_OR_NONE
        assert type(ver.yearpublished) == int
        assert type(ver.width) == float
        assert type(ver.length) == float
        assert type(ver.depth) == float
        assert type(ver.weight) == float

    # check stats -> ranks
    assert type(game.stats.ranks) == list
    assert [(r.type, r.id, r.name, r.friendlyname, r.bayesaverage, r.value) for r in game.stats.ranks] == [
        ("subtype", 1, "boardgame", "Board Game Rank", 7.77867, 44),
        ("family", 5497, "strategygames", "Strategy Game Rank", 7.76492, 45)
    ]


    # check player number suggestions were retrieved

    # assert type(game.suggested_numplayers) == list
    # suggestions_not_found = set(range(game.min_players, game.max_players + 1))

    assert game.suggested_numplayers is not None
    assert [ (sg.numplayers, sg.best, sg.recommended, sg.not_recommended) for sg in game.suggested_numplayers.results] == [
        ("1", 77, 797, 409),
        ("2", 352, 1056, 181),
        ("3", 976, 644, 31),
        ("4", 1083, 538, 39),
        ("5", 317, 793, 319),
        ("5+", 9, 22, 731)
    ]


def test_get_known_game_info(mocked_bgg: BGGClient, null_logger):
    # use an older game that's not so likely to change
    game = mocked_bgg.game(TEST_GAME_NAME, videos=True, versions=True)

    check_game(game)

    # for coverage's sake
    # game._format(null_logger)

    #assert type(game.data()) == dict


def test_get_known_game_info_by_id(mocked_bgg: BGGClient):
    game = mocked_bgg.game(None, game_id=TEST_GAME_ID, videos=True, versions=True)
    check_game(game)


def test_get_known_game_info_by_id_list(mocked_bgg: BGGClient):
    game_list = mocked_bgg.game_list(
        game_id_list=[TEST_GAME_ID, TEST_GAME_ID_2], videos=True, versions=True
    )
    check_game(game_list[0])


def test_game_id_with_invalid_params(mocked_bgg: BGGClient):
    with pytest.raises(ValueError):
        mocked_bgg.get_game_id("")


def test_get_game_id_by_name(mocked_bgg: BGGClient):
    game_id = mocked_bgg.get_game_id(TEST_GAME_NAME)
    assert game_id == TEST_GAME_ID

    # Use the game "Eclipse" to test the game choosing methods
    all_eclipse_games = mocked_bgg.games("eclipse")

    game_id = mocked_bgg.get_game_id("eclipse", choose=SearchResultChoice.FIRST)
    assert game_id == all_eclipse_games[0].id

    game_id = mocked_bgg.get_game_id("eclipse", choose=SearchResultChoice.RECENT)
    recent_year = -100000
    recent_id = None
    for g in all_eclipse_games:
        if g.yearpublished > recent_year:
            recent_id = g.id
            recent_year = g.yearpublished
    assert game_id == recent_id

    game_id = mocked_bgg.get_game_id("eclipse", choose=SearchResultChoice.BEST_RANK)
    best_rank = 1000000000
    best_id = None
    for g in all_eclipse_games:
        if g.bgg_rank is not None and g.bgg_rank < best_rank:
            best_id = g.id
            best_rank = g.bgg_rank
    assert game_id == best_id


def test_get_games_by_name(mocked_bgg: BGGClient, null_logger):
    games = mocked_bgg.games("coup")

    for g in games:
        assert g is not None
        assert type(g.id) == int
        assert g.name == "Coup"
        # g._format(null_logger)

    assert len(games) > 1


def test_implementations(mocked_bgg: BGGClient):
    game = mocked_bgg.game(game_id=TEST_GAME_WITH_IMPLEMENTATIONS_ID)

    assert game.id == TEST_GAME_WITH_IMPLEMENTATIONS_ID
    assert len(game.implementations) == 2
    for impl in game.implementations:
        assert impl.name in ["Age of Industry", "Brass: Birmingham"]


def test_get_expansion(mocked_bgg: BGGClient):
    game = mocked_bgg.game(game_id=TEST_GAME_EXPANSION_ID)

    assert game.id == TEST_GAME_EXPANSION_ID
    assert game.expansion

    assert len(game.expands) == 2

    for e in game.expands:
        assert e.id in [169786, 199727]

    # TODO: test name too


def test_get_accessory(mocked_bgg: BGGClient):
    game = mocked_bgg.game(game_id=TEST_GAME_ACCESSORY_ID)

    assert game.id == TEST_GAME_ACCESSORY_ID
    assert game.accessory
