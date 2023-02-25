import datetime
import time
import pytest

from _common import *
from boardgamegeek import BGGError, BGGItemNotFoundError
from boardgamegeek.new_objects.plays import Play, Plays, PlayItemType


def test_get_plays_with_invalid_parameters(mocked_bgg: BGGClient):
    with pytest.raises(ValueError):
        mocked_bgg.plays(name=None, game_id=None)

    with pytest.raises(ValueError):
        mocked_bgg.plays(name="", game_id=None)

    with pytest.raises(ValueError):
        mocked_bgg.plays(name=None, game_id="asd")


def test_get_plays_with_unknown_username_and_id(mocked_bgg: BGGClient):
    with pytest.raises(BGGItemNotFoundError):
        mocked_bgg.plays(name=TEST_INVALID_USER)

    with pytest.raises(BGGItemNotFoundError):
        mocked_bgg.plays(name=None, game_id=1928391829)


def test_get_plays_with_invalid_dates(mocked_bgg: BGGClient):
    # A string is invalid so should raise an error
    with pytest.raises(ValueError):
        mocked_bgg.plays(name=TEST_VALID_USER, min_date="2014-01-01")

    with pytest.raises(ValueError):
        mocked_bgg.plays(name=TEST_VALID_USER, max_date="2014-12-31")


def test_get_plays_with_valid_dates(mocked_bgg: BGGClient):
    min_date = datetime.datetime(2014, 9, 13)
    max_date = datetime.datetime(2014, 9, 14)
    plays = mocked_bgg.plays(TEST_VALID_USER, min_date=min_date, max_date=max_date)
    assert len(plays) == 2  # two plays on those dates


def test_get_plays_of_user(mocked_bgg: BGGClient):
    progress_called = False

    def progress_cb(items, total):
        nonlocal progress_called
        logging.debug("progress_cb: fetched {} items out of {}".format(items, total))
        progress_called = True

    plays = mocked_bgg.plays(name=TEST_VALID_USER,
                             progress=progress_cb,
                             subtype=None)

    assert type(plays) == Plays
    assert plays.username == TEST_VALID_USER
    assert plays.userid == TEST_VALID_USER_ID

    played_item_types = set()

    for p in plays.plays:
        assert type(p.id) == int
        assert p.userid == TEST_VALID_USER_ID
        assert type(p.date) == datetime.datetime
        assert p.quantity >= 0
        assert p.length >= 0
        assert type(p.incomplete) == bool
        assert type(p.nowinstats) == bool
        assert type(p.item.id) == int
        assert type(p.item.name) == str

        for item_type in p.item.subtypes:
            played_item_types.add(item_type)

        assert type(p.comments) in [None, str]

        assert type(p.players) == list
        if p.players:
            for player in p.players:
                assert hasattr(player, "startposition")
                assert hasattr(player, "username")
                assert hasattr(player, "user_id")
                assert hasattr(player, "name")
                assert hasattr(player, "score")
                assert hasattr(player, "new")
                assert hasattr(player, "win")
                assert hasattr(player, "rating")
                assert hasattr(player, "color")
                assert hasattr(player, "location")

    # the test player played a few types of items
    assert PlayItemType.BOARD_GAME in played_item_types
    assert PlayItemType.BOARD_GAME_IMPLEMENTATION in played_item_types
    assert PlayItemType.RPG_ITEM in played_item_types
    assert PlayItemType.VIDEO_GAME not in played_item_types


def test_get_plays_of_game(mocked_bgg: BGGClient):

    progress_called = False

    def progress_cb(items, total):
        nonlocal progress_called
        logging.debug("progress_cb: fetched {} items out of {}".format(items, total))
        progress_called = True


    plays = mocked_bgg.plays(game_id=TEST_GAME_ID_2, progress=progress_cb)

    assert type(plays) == Plays

    for p in plays.plays:
        assert type(p.id) == int
        assert type(p.userid) == int
        assert type(p.date) in [datetime.datetime, type(None)]
        assert p.quantity >= 0
        assert p.length >= 0
        assert type(p.incomplete) == bool
        assert type(p.nowinstats) == bool
        assert p.item.id == TEST_GAME_ID_2
        assert p.item.name == TEST_GAME_NAME_2


