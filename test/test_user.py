import datetime
import pydantic
import pytest

from boardgamegeek import BGGItemNotFoundError

from _common import *


def test_get_user_with_invalid_parameters(mocked_bgg: BGGClient):
    # test how the module reacts to unexpected parameters
    for invalid in [None, ""]:
        with pytest.raises(ValueError):
            mocked_bgg.user(invalid)

    with pytest.raises(pydantic.ValidationError):
        mocked_bgg.user(TEST_VALID_USER, domain="voodoo")


def test_get_invalid_user_info(mocked_bgg: BGGClient):
    with pytest.raises(BGGItemNotFoundError):
        mocked_bgg.user(TEST_INVALID_USER)


def test_get_valid_user_info(mocked_bgg: BGGClient):

    progress_called = False

    def progress_cb(items, total):
        nonlocal progress_called
        logging.debug("progress_cb: fetched {} items out of {}".format(items, total))
        progress_called = True

    user = mocked_bgg.user(TEST_USER_WITH_LOTS_OF_FRIENDS, progress=progress_cb)

    assert user is not None
    assert user.name == TEST_USER_WITH_LOTS_OF_FRIENDS
    assert type(user.id) == int
    #assert progress_called

    assert type(user.buddies) == list
    assert type(user.guilds) == list
    assert type(user.lastlogin) == datetime.datetime


    for buddy in user.buddies:
        str(buddy)
        repr(buddy)

    for guild in user.guilds:
        repr(guild)

    for i in user.top:
        repr(i)
        assert i.id >= 0
        assert i.name is not None

    for i in user.hot:
        repr(i)
        assert i.id >= 0
        assert i.name is not None


    # test that fetching user's data without buddies, guilds, hot & top works
    user = mocked_bgg.user(TEST_VALID_USER, progress=progress_cb, buddies=False, guilds=False, hot=False, top=False)

    assert user is not None
    assert user.name == TEST_VALID_USER
    assert user.id == TEST_VALID_USER_ID

    assert user.buddies == []
    assert user.guilds == []
    assert user.top == []
    assert user.hot == []
