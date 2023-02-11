from __future__ import unicode_literals

import pytest

from _common import *
from boardgamegeek import BGGError, BGGValueError, BGGItemNotFoundError
from boardgamegeek.objects.collection import CollectionBoardGame, Collection
from boardgamegeek.objects.games import BoardGameVersion
from boardgamegeek.objects.stats import BGGRank
import time


def test_get_collection_with_invalid_parameters(mocked_bgg: BGGClient):
    for invalid in [None, ""]:
        with pytest.raises(BGGValueError):
            mocked_bgg.collection(invalid)


def test_get_invalid_users_collection(mocked_bgg: BGGClient):
    with pytest.raises(BGGItemNotFoundError):
        mocked_bgg.collection(TEST_INVALID_USER)


def test_get_valid_users_collection(mocked_bgg: BGGClient, null_logger):
    collection = mocked_bgg.collection(TEST_VALID_USER, version=True)

    assert collection is not None
    assert collection.owner == TEST_VALID_USER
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

    str(collection)
    repr(collection)

    # for coverage's sake
    collection._format(null_logger)
    assert type(collection.data()) == dict

    collection = mocked_bgg.collection(TEST_VALID_USER, version=False)
    for g in collection:
        assert g.version is None

    # TODO: test the filters for the collection


def test_creating_collection_out_of_raw_data():
    # test raise exception if invalid items given
    with pytest.raises(BGGError):
        Collection({"items": [{"id": 102}]})

    # test that items are added to the collection from the constructor
    c = Collection(
        {
            "owner": "me",
            "items": [
                {
                    "id": 100,
                    "name": "foobar",
                    "originalname": "origfoobar",
                    "image": "http://foo",
                    "thumbnail": "http://bar",
                    "yearpublished": 1900,
                    "numplays": 32,
                    "comment": "This game is great!",
                    "minplayers": 1,
                    "maxplayers": 5,
                    "minplaytime": 60,
                    "maxplaytime": 120,
                    "playingtime": 100,
                    "numowned": 101,
                    "stats": {
                        "usersrated": 123,
                        "average": 3.14,
                        "bayesaverage": 3.14,
                        "stddev": 1.61,
                        "median": 1,

                        "ranks": [
                            BGGRank(
                                id=1,
                                type="subtype",
                                name="boardgame",
                                friendlyname="friendly",
                                value=10,
                                bayesaverage=0.51,
                            )
                        ],
                    },

                    "lastmodified": "2015-12-07 05:14:20",
                    "own": 1,
                    "preordered": 1,
                    "prevowned": 1,
                    "want": 1,
                    "wanttobuy": 1,
                    "wanttoplay": 1,
                    "fortrade": 1,
                    "wishlist": 1,
                    "wishlistpriority": 10,
                }
            ],
        }
    )


    assert len(c) == 1
    assert c.owner == "me"

    ci = c[0]

    assert type(ci) == CollectionBoardGame
    assert ci.id == 100
    assert ci.name == "foobar"
    assert ci.originalname == "origfoobar"
    assert ci.image == "http://foo"
    assert ci.thumbnail == "http://bar"
    assert ci.year == 1900
    assert ci.numplays == 32
    assert ci.comment == "This game is great!"
    assert ci.min_players == 1
    assert ci.max_players == 5
    assert ci.min_playing_time == 60
    assert ci.max_playing_time == 120
    assert ci.playing_time == 100
    assert ci.numowned == 101
    assert ci.bgg_rank == 10
    assert ci.users_rated == 123
    assert ci.rating_bayes_average == 3.14
    assert ci.rating_average == 3.14
    assert ci.rating_median == 1
    assert ci.rating_stddev == 1.61

    with pytest.raises(BGGError):
        # raises exception on invalid game data
        c.add_game({"bla": "bla"})
