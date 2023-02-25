import os
import tempfile
import gc

from _common import *
from boardgamegeek import BGGClient, SqliteCachedLimiterSession


def test_sqlite_caching(mocker):

    # test that we can use the SQLite cache
    # generate a temporary file
    fd, name = tempfile.mkstemp(suffix=".cache")

    # close the file and unlink it, we only need the temporary name
    os.close(fd)
    os.unlink(name)

    assert not os.path.isfile(name)

    bgg = BGGClient(client=SqliteCachedLimiterSession(cache_path=name, expire_after_seconds=1000, per_second=1))

    user = bgg.user(TEST_VALID_USER)
    assert user is not None
    assert user.name == TEST_VALID_USER

    assert os.path.isfile(name)

    # clean up; failure to del the client will prevent us deleting the cache file, on Windows
    del bgg
    gc.collect()

    os.unlink(name)


