import pydantic
import pytest

from _common import *
from boardgamegeek.new_objects.search import SearchItemType


def test_search(mocked_bgg: BGGClient):
    res = mocked_bgg.search("some invalid game name", exact=True)
    assert not len(res)

    res = mocked_bgg.search("Twilight Struggle", exact=True)
    # the size of the result is known for sure, 'cause it's mocked (it's from the file)
    assert len(res) == 1
    r = res[0]

    assert r.id == 12333
    assert r.name == "Twilight Struggle"
    assert r.name_type == "primary"
    assert r.type == SearchItemType.BOARD_GAME
    assert r.yearpublished == 2005


def test_search_with_search_type(mocked_bgg: BGGClient):
    # test that the new type of search works
    res = mocked_bgg.search("Agricola", search_type=[SearchItemType.BOARD_GAME])
    assert len(res) == 65

    for r in res:
        # TODO: test more stuff from the results here?
        if r.id == 114557:
            # test that special html entities in the name get decoded
            assert r.name == "Improved Farming & Disasters (fan expansion for Agricola)"


    with pytest.raises(pydantic.ValidationError):
        mocked_bgg.search("Agricola", search_type=["invalid-search-type"])


