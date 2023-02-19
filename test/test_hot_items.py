import pydantic
import pytest

from boardgamegeek import BGGError
from boardgamegeek.new_objects.hotitems import HotItems, HotItem
from boardgamegeek.consts import BGGHotItemChoices

from _common import *


def test_get_hot_items_invalid_type(mocked_bgg: BGGClient):
    with pytest.raises(pydantic.ValidationError):
        mocked_bgg.hot_items("invalid type")


def test_get_hot_items_boardgames(mocked_bgg: BGGClient):

    for item in mocked_bgg.hot_items(BGGHotItemChoices.BOARD_GAME):
        assert type(item.id) == int
        assert item.name
        assert type(item.rank) == int
        assert type(item.yearpublished) == int
        # test that all thumbnails have been fixed (http:// added)
        # note: I guess this could fail if the boardgame has no thumbnail...
        assert item.thumbnail.startswith("https://")


def test_get_hot_items_boardgamepersons(mocked_bgg: BGGClient):
    # The API doesn't return data for this anymore?
    for item in mocked_bgg.hot_items(BGGHotItemChoices.BOARD_GAME_PERSON):
        assert type(item.id) == int
        assert item.name
        assert type(item.rank) == int
        assert item.yearpublished is None


def test_get_hot_items_rpgcompany(mocked_bgg: BGGClient):
    for item in mocked_bgg.hot_items(BGGHotItemChoices.RPG_COMPANY):
        assert type(item.id) == int
        assert item.name
        assert type(item.rank) == int
        assert item.yearpublished is None

