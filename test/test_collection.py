from __future__ import unicode_literals
import pydantic
import pytest

from _common import *
from boardgamegeek import BGGError, BGGItemNotFoundError
from boardgamegeek.new_objects.collections import CollectionBoardGame, Collection
from boardgamegeek.new_objects.games import BoardGameVersion
from boardgamegeek.new_objects.stats import BoardGameRank
import time


def test_get_collection_with_invalid_parameters(mocked_bgg: BGGClient):

    with pytest.raises(pydantic.ValidationError):
        mocked_bgg.collection(user_name=None)

    with pytest.raises(ValueError):
        mocked_bgg.collection(user_name="")



def test_get_invalid_users_collection(mocked_bgg: BGGClient):
    with pytest.raises(BGGItemNotFoundError):
        mocked_bgg.collection(TEST_INVALID_USER)


def test_get_valid_users_collection(mocked_bgg: BGGClient, null_logger):
    collection = mocked_bgg.collection(TEST_VALID_USER, version=True)

    assert collection is not None
    #assert collection.owner == TEST_VALID_USER
    assert type(len(collection)) == int
    assert type(collection.items) == list

    # make sure we can iterate through the collection
    for g in collection:
        assert type(g) == CollectionBoardGame
        assert type(g.id) == int
        assert type(g.comment) in STR_TYPES_OR_NONE
        if g.version is not None:
            assert type(g.version) == BoardGameVersion
        repr(g)

    # str(collection)
    # repr(collection)

    # for coverage's sake
    # collection._format(null_logger)

    collection = mocked_bgg.collection(TEST_VALID_USER, version=False)
    for g in collection:
        assert g.version is None

    # TODO: test the filters for the collection
