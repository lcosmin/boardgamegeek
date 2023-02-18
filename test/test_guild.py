import time
import pytest

from boardgamegeek import BGGItemNotFoundError

from _common import *


def test_get_guild_with_invalid_parameters(mocked_bgg: BGGClient):
    # test how the module reacts to unexpected parameters
    for invalid in [None, [], {}]:
        with pytest.raises(ValueError):
            mocked_bgg.guild(invalid)


def test_get_valid_guild_info(mocked_bgg: BGGClient):
    progress_called = False

    def progress_cb(items, total):
        nonlocal progress_called
        #logging.debug("progress_cb: fetched {} items out of {}".format(items, total))
        progress_called = True

    # Test with a guild with a big number members so that we can cover the code that fetches the next pages
    guild = mocked_bgg.guild(TEST_GUILD_ID, progress=progress_cb)

    assert progress_called
    assert guild.id == TEST_GUILD_ID
    assert guild.name == "Geek Tools"

    assert guild.addr1 is None
    assert guild.addr2 is None
    assert guild.address is None

    for member in guild:
        pass

    #repr(guild)

    assert len(guild) > 0

    # try to fetch a guild that also has an address besides members :D
    guild = mocked_bgg.guild(TEST_GUILD_ID_2)

    assert guild.id == TEST_GUILD_ID_2
    assert guild.addr1 is not None
    assert guild.addr2 is not None
    assert guild.address == f"{guild.addr1} {guild.addr2}"

    # fetch guild, but without members this time
    guild = mocked_bgg.guild(TEST_GUILD_ID, members=False)

    assert guild.members_count == 0
    assert guild.members == []


def test_get_info_invalid_guild(mocked_bgg: BGGClient):
    with pytest.raises(BGGItemNotFoundError):
        mocked_bgg.guild(0)
