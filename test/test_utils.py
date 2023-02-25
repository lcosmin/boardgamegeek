import pickle
import threading
import time
import pytest
import logging
import sys

import boardgamegeek.utils as bggutil
from _common import *
from boardgamegeek.new_objects.things import Thing

from boardgamegeek import LimiterSession, MemoryCachedLimiterSession
from requests_ratelimiter import Limiter, RequestRate, Duration


logging.basicConfig(level=logging.DEBUG, stream=sys.stdout)


def test_get_xml_subelement_attr(xml):
    with pytest.raises(TypeError):
        bggutil.xml_subelement_attr(None, "hello")

    # No subelement, default None
    node = bggutil.xml_subelement_attr(xml, None)
    assert node is None

    node = bggutil.xml_subelement_attr(xml, None, default=1)
    assert node == 1

    node = bggutil.xml_subelement_attr(xml, "", default=2)
    assert node == 2

    node = bggutil.xml_subelement_attr(xml, "node1", attribute="attr")
    assert node == "hello1"

    node = bggutil.xml_subelement_attr(xml, "node1", attribute="int_attr", convert=int)
    assert node == 1
    assert type(node) == int

    # test that default works
    node = bggutil.xml_subelement_attr(xml, "node_thats_missing", default="hello")
    assert node == "hello"

    node = bggutil.xml_subelement_attr(
        xml, "node1", attribute="attribute_thats_missing", default=1234
    )
    assert node == 1234

    # test quiet
    with pytest.raises(Exception):
        # attr can't be converted to int
        node = bggutil.xml_subelement_attr(xml, "node1", attribute="attr", convert=int)

    node = bggutil.xml_subelement_attr(
        xml, "node1", attribute="attr", convert=int, quiet=True
    )
    assert node == None

    node = bggutil.xml_subelement_attr(
        xml, "node1", attribute="attr", convert=int, default=999, quiet=True
    )
    assert node == 999


def test_get_xml_subelement_attr_list(xml):
    nodes = bggutil.xml_subelement_attr_list(None, "list")
    assert nodes is None

    nodes = bggutil.xml_subelement_attr_list(xml, None)
    assert nodes is None

    nodes = bggutil.xml_subelement_attr_list(xml, "")
    assert nodes is None

    list_root = xml.find("list")
    nodes = bggutil.xml_subelement_attr_list(list_root, "li", attribute="attr")
    assert nodes == ["elem1", "elem2", "elem3", "elem4"]

    nodes = bggutil.xml_subelement_attr_list(
        list_root, "li", attribute="int_attr", convert=int
    )
    assert nodes == [1, 2, 3, 4]

    nodes = bggutil.xml_subelement_attr_list(xml, "node1", attribute="attr")
    assert nodes == ["hello1"]

    # test default
    nodes = bggutil.xml_subelement_attr_list(
        list_root, "li", attribute="missing_attr", default="n/a"
    )
    assert nodes == ["n/a", "n/a", "n/a", "n/a"]

    # test quiet
    with pytest.raises(Exception):
        nodes = bggutil.xml_subelement_attr_list(
            list_root, "li", attribute="attr", convert=int
        )

    nodes = bggutil.xml_subelement_attr_list(
        list_root, "li", attribute="attr", convert=int, quiet=True
    )
    assert nodes == [None, None, None, None]

    nodes = bggutil.xml_subelement_attr_list(
        list_root, "li", attribute="attr", convert=int, quiet=True, default=1
    )
    assert nodes == [1, 1, 1, 1]


def test_get_xml_subelement_text(xml):
    node = bggutil.xml_subelement_text(None, "node1")
    assert node is None

    node = bggutil.xml_subelement_text(xml, None)
    assert node is None

    node = bggutil.xml_subelement_text(None, "")
    assert node is None

    node = bggutil.xml_subelement_text(xml, "node1")
    assert node == "text"

    # test that default is working
    node = bggutil.xml_subelement_text(
        xml, "node_thats_missing", default="default text"
    )
    assert node == "default text"

    # test that quiet is working
    with pytest.raises(Exception):
        node = bggutil.xml_subelement_text(xml, "node1", convert=int)

    node = bggutil.xml_subelement_text(xml, "node1", convert=int, quiet=True)
    assert node == None

    node = bggutil.xml_subelement_text(
        xml, "node1", convert=int, quiet=True, default="asd"
    )
    assert node == "asd"


# FIXME: is this needed?
def test_serialization():
    dummy_plays = Thing(id=10, name="fubar")

    s = pickle.dumps(dummy_plays)
    assert s is not None

    dummy_unserialized = pickle.loads(s)
    assert type(dummy_unserialized) == Thing


def test_rate_limiting_for_requests():
    # create two threads, give each a list of games to fetch, disable cache and time the amount needed to
    # fetch the data. requests should be serialized, even if made from two different threads

    test_set_1 = [5, 31260, 72125]  # acquire  # agricola  # "eclipse"

    test_set_2 = [18602, 28720, 53953]  # caylus  # brass  # thunderstone]

    limiter = LimiterSession(
        limiter=Limiter(
            RequestRate(1, Duration.SECOND),
            RequestRate(5, Duration.MINUTE),
            ),  # Allow 5 requests / minute
        limit_statuses=[200, 202, 429],
    )

    bgg = BGGClient(client=limiter)

    def _worker_thread(games):
        for g in games:
            bgg.game(game_id=g)

    t1 = threading.Thread(target=_worker_thread, args=(test_set_1,))
    t2 = threading.Thread(target=_worker_thread, args=(test_set_2,))

    start_time = time.time()
    t1.start()
    t2.start()

    t1.join()
    t2.join()
    end_time = time.time()

    # The requests need to take at least 1 minute if the rate limiter is working
    assert end_time - start_time > 60


def test_cached_rate_limit():

    test_set_1 = [5, 31260, 72125]  # acquire  # agricola  # "eclipse"

    # second test, use caching and confirm it's working when combined with the rate limiting algorithm
    # do cached requests for the test set, then do them again. Set a rate limit of 4 per minute so if
    # the caching doesn't work, it will take longer than 1 minute
    bgg = BGGClient(
        client=MemoryCachedLimiterSession(
            per_second=1,
            per_minute=len(test_set_1) + 1, limit_statuses=[202, 429]
        )
    )

    start_time = time.time()
    for g in test_set_1:
        bgg.game(game_id=g)
    end_time = time.time()

    assert end_time - start_time < 60

    # repeat requests, should be served from cache
    for g in test_set_1:
        bgg.game(game_id=g)

    assert time.time() - end_time < 10
