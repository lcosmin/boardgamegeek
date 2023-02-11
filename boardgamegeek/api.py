# coding: utf-8
"""
:mod:`boardgamegeek.api` - Core functions
=========================================

This module contains the core functionality needed to retrieve data from boardgamegeek.com and parse it into usable
objects.

.. module:: boardgamegeek.api
   :platform: Unix, Windows
   :synopsis: module handling communication with the online BoardGameGeek API

.. moduleauthor:: Cosmin Luță <q4break@gmail.com>
"""
import datetime
import logging

from typing import Callable, Optional, Dict, Any, TYPE_CHECKING, Union, List

import xml.etree.ElementTree as ET
from xml.etree.ElementTree import ParseError as ETParseError

from requests.adapters import Retry, HTTPAdapter


from .objects.user import User
from .objects.search import SearchResult

from .exceptions import BGGApiError, BGGError, BGGItemNotFoundError, BGGValueError
from .utils import xml_subelement_attr

from .client import MemoryCachedLimiterSession

from .loaders import create_guild_from_xml, add_guild_members_from_xml
from .loaders import create_plays_from_xml, add_plays_from_xml
from .loaders import create_hot_items_from_xml, add_hot_items_from_xml
from .loaders import create_collection_from_xml
from .loaders import create_game_from_xml, add_game_comments_from_xml


from .consts import BGGChoose, BGGRestrictDomainTo, BGGRestrictSearchResultsTo, BGGRestrictCollectionTo, BGGRestrictPlaysTo


if TYPE_CHECKING:
    from requests import Session
    from xml.etree.ElementTree import Element

    from .objects.guild import Guild

log = logging.getLogger("boardgamegeek.api")

HOT_ITEM_CHOICES = [
    "boardgame",
    "rpg",
    "videogame",
    "boardgameperson",
    "rpgperson",
    "boardgamecompany",
    "rpgcompany",
    "videogamecompany",
]

COLLECTION_SUBTYPES = [
    "boardgame",
    "boardgameexpansion",
    "boardgameaccessory",
    "rpgitem",
    "rpgissue",
    "videogame",
]


def call_progress_cb(progress_cb: Optional[Callable], current, total):
    if progress_cb is not None:
        progress_cb(current, total)


class BGGCommon:
    """
    Base class for the BoardGameGeek websites APIs. All site-specific clients are derived from this.

    :param str api_endpoint: URL of the API
    :param :py:class:`boardgamegeek.cache.CacheBackend` cache: object to be used for caching BGG API results
    :param float timeout: timeout for a request, in seconds
    :param int retries: how many retries to perform in special cases
    :param float retry_delay: delay between retries, in seconds
    """

    def __init__(
        self,
        api_endpoint: str,
        client: "Session",
        timeout: float,
        retry: "Retry",
    ):
        """_summary_

        Args:
            api_endpoint (str): _description_
            client (Session): _description_
            timeout (float): _description_
            retry_policy_factory (RetryPolicyFactory): _description_
        """
        self._search_api_url = api_endpoint + "/search"
        self._thing_api_url = api_endpoint + "/thing"
        self._guild_api_url = api_endpoint + "/guild"
        self._user_api_url = api_endpoint + "/user"
        self._plays_api_url = api_endpoint + "/plays"
        self._hot_api_url = api_endpoint + "/hot"
        self._collection_api_url = api_endpoint + "/collection"

        # TODO: validation
        self.client = client
        self.timeout = timeout

        # add retry adapter
        adapter = HTTPAdapter(max_retries=retry)
        self.client.mount("http://", adapter)
        self.client.mount("https://", adapter)


    def _request_and_parse_xml(
        self,
        url: str,
        params: Optional[Dict[str, Any]] = None,
    ) -> "Element":
        """_summary_

        Raises:
            BGGApiError: _description_
            BGGApiError: _description_

        Returns:
            _type_: _description_
        """


        # """
        # Downloads an XML from the specified url, parses it and returns the xml Element.

        # :param url: the address where to get the XML from
        # :param params: dictionary containing the parameters which should be sent with the request
        # :return: :py:func:`xml.etree.ElementTree` corresponding to the XML
        # :raises: :py:class:`BGGApiRetryError` if this request should be retried after a short delay
        # :raises: :py:class:`BGGApiError` if the response was invalid or couldn't be parsed
        # :raises: :py:class:`BGGApiTimeoutError` if there was a timeout
        # """
        r = self.client.get(url, params=params)

        if not r.headers.get("content-type", "").lower().startswith("text/xml"):
            raise BGGApiError("non-XML reply")

        try:
            # FIXME: use defusedxml
            return ET.fromstring(r.text)
        except ETParseError as e:
            log.error(f"error parsing XML from the API: {e}")
            raise BGGApiError("error parsing XML")


class BGGClient(BGGCommon):
    """
    Python client for www.boardgamegeek.com's XML API 2.

    Caching for the requests can be used by specifying an URI for the ``cache`` parameter. By default, an in-memory
    cache is used, with sqlite being the other currently supported option.

    :param :py:class:`boardgamegeek.cache.CacheBackend` cache: An object to be used for caching the requests
    :param float timeout: Timeout for network operations, in seconds
    :param int retries: Number of retries to perform in case the API returns HTTP 202 (retry) or in case of timeouts
    :param float retry_delay: Time to sleep, in seconds, between retries when the API returns HTTP 202 (retry)
    :param disable_ssl: ignored, left for backwards compatibility
    :param requests_per_minute: how many requests per minute to allow to go out to BGG (throttle prevention)

    Example usage::

        >>> bgg = BGGClient()
        >>> game = bgg.game("Android: Netrunner")
        >>> game.id
        124742
        >>> bgg_no_cache = BGGClient(cache=CacheBackendNone())
        >>> bgg_sqlite_cache = BGGClient(cache=CacheBackendSqlite(path="/path/to/cache.db", ttl=3600))

    """

    def __init__(
        self,
        client: "Session" = MemoryCachedLimiterSession(),
        timeout: float = 15,
        retry: Retry = Retry(total=5, status_forcelist=[202], allowed_methods=["GET"], backoff_factor=1),
    ):
        super().__init__(
            api_endpoint="https://www.boardgamegeek.com/xmlapi2",
            client=client,
            timeout=timeout,
            retry=retry,
        )


    def get_game_id(self, name: str, choose: BGGChoose = BGGChoose.FIRST) -> int:
        """
        Returns the BGG ID of a game, searching by name

        :param str name: The name of the game to search for
        :param boardgamegeek.BGGChoose choose: method of selecting the game by name, when dealing with multiple results.
        :return: the game's id
        :rtype: integer
        :return: ``None`` if game wasn't found
        :raises: :py:exc:`boardgamegeek.exceptions.BGGError` in case of invalid name
        :raises: :py:exc:`boardgamegeek.exceptions.BGGApiRetryError` if this request should be retried after a short delay
        :raises: :py:exc:`boardgamegeek.exceptions.BGGApiError` if the response couldn't be parsed
        :raises: :py:exc:`boardgamegeek.exceptions.BGGApiTimeoutError` if there was a timeout


        :raises: :py:exc:`boardgamegeek.exceptions.BGGValueError` in case of invalid parameter(s)
        :raises: :py:exc:`boardgamegeek.exceptions.BGGItemNotFoundError` if the game hasn't been found
        :raises: :py:exc:`boardgamegeek.exceptions.BGGApiRetryError` if this request should be retried after a short delay
        :raises: :py:exc:`boardgamegeek.exceptions.BGGApiError` if the API response was invalid or couldn't be parsed
        :raises: :py:exc:`boardgamegeek.exceptions.BGGApiTimeoutError` if there was a timeout
        """

        if not name:
            raise BGGValueError("invalid 'name'")

        log.debug("getting game id for '{}'".format(name))
        res = self.search(name, search_type=[BGGRestrictSearchResultsTo.BOARD_GAME], exact=True)

        if not res:
            raise BGGItemNotFoundError("can't find '{}'".format(name))

        if choose == BGGChoose.FIRST:
            return res[0].id
        elif choose == BGGChoose.RECENT:
            # choose the result with the biggest year
            return max(res, key=lambda x: x.year if x.year is not None else -300000).id
        else:
            # getting the best rank requires fetching the data of all games returned
            game_data = [self.game(game_id=r.id) for r in res]
            # ...and selecting the one with the best ranking
            return min(
                game_data,
                key=lambda x: x.boardgame_rank
                if x.boardgame_rank is not None
                else 10000000000,
            ).id


    def guild(self, guild_id: int, progress: Optional[Callable] = None, members: bool = True) -> "Guild":
        """_summary_

        Args:
            guild_id (int): _description_
            progress (Optional[Callable], optional): _description_. Defaults to None.
            members (bool, optional): _description_. Defaults to True.

        Raises:
            BGGValueError: _description_

        Returns:
            Guild: _description_
        """        """
        """

        # """
        # Retrieves details about a guild

        # :param integer guild_id: the id number of the guild
        # :param callable progress: an optional callable for reporting progress, taking two integers (``current``, ``total``) as arguments
        # :param bool members: if ``True``, names of the guild members will be fetched
        # :return: ``Guild`` object containing the data
        # :return: ``None`` if the information couldn't be retrieved
        # :rtype: :py:class:`boardgamegeek.guild.Guild`
        # :raises: :py:exc:`BGGValueError` in case of an invalid parameter(s)
        # :raises: :py:exc:`boardgamegeek.exceptions.BGGApiRetryError` if this request should be retried after a short delay
        # :raises: :py:exc:`boardgamegeek.exceptions.BGGApiError` if the response couldn't be parsed
        # :raises: :py:exc:`boardgamegeek.exceptions.BGGApiTimeoutError` if there was a timeout
        # """

        try:
            guild_id = int(guild_id)
        except:
            raise BGGValueError("invalid guild id")

        xml_root = self._request_and_parse_xml(
            self._guild_api_url,
            params={"id": guild_id, "members": int(members)}
        )

        guild = create_guild_from_xml(xml_root)

        if not members:
            return guild

        # TODO: lazy loading of members?

        # Add the first page of members
        added_member = add_guild_members_from_xml(guild, xml_root)

        try:
            call_progress_cb(progress, len(guild), guild.members_count)
        except:
            return guild

        # Fetch the other pages of members
        page = 1
        while len(guild) < guild.members_count and added_member:
            page += 1
            log.debug("fetching guild members page {}".format(page))

            xml_root = self._request_and_parse_xml(
                self._guild_api_url,
                params={"id": guild_id, "members": 1, "page": page},
            )

            added_member = add_guild_members_from_xml(guild, xml_root)

            try:
                call_progress_cb(progress, len(guild), guild.members_count)
            except:
                break

        return guild

    # TODO: refactor
    def user(
        self,
        name: str,
        progress: Optional[Callable] = None,
        buddies: bool = True,
        guilds: bool = True,
        hot: bool = True,
        top: bool = True,
        domain: BGGRestrictDomainTo = BGGRestrictDomainTo.BOARD_GAME,
    ):
        """
        Retrieves details about an user

        :param str name: user's login name
        :param callable progress: an optional callable for reporting progress when fetching the buddy list/guilds,
                                  taking two integers (``current``, ``total``) as arguments
        :param bool buddies: if ``True``, get the user's buddies
        :param bool guilds: if ``True``, get the user's guilds
        :param bool hot: if ``True``, get the user's "hot" list
        :param bool top: if ``True``, get the user's "top" list
        :param str domain: restrict items on the "hot" and "top" lists to ``domain``. One of the constants in :py:class:`boardgamegeek.BGGSelectDomain`
        :return: ``User`` object
        :rtype: :py:class:`boardgamegeek.user.User`
        :return: ``None`` if the user couldn't be found

        :raises: `ValueError` in case of invalid parameters
        :raises: :py:exc:`boardgamegeek.exceptions.BGGValueError` in case of invalid parameter(s)
        :raises: :py:exc:`boardgamegeek.exceptions.BGGItemNotFoundError` if the user wasn't found
        :raises: :py:exc:`boardgamegeek.exceptions.BGGApiRetryError` if this request should be retried after a short delay
        :raises: :py:exc:`boardgamegeek.exceptions.BGGApiError` if the response couldn't be parsed
        :raises: :py:exc:`boardgamegeek.exceptions.BGGApiTimeoutError` if there was a timeout
        """

        if not name:
            raise BGGValueError("no user name specified")

        params = {
            "name": name,
            "buddies": int(buddies),
            "guilds": int(guilds),
            "hot": int(hot),
            "top": int(top),
            "domain": domain.value,
        }

        root = self._request_and_parse_xml(self._user_api_url, params=params)

        # when the user is not found, the API returns an response, but with most fields empty. id is empty too
        try:
            data = {"name": root.attrib["name"], "id": int(root.attrib["id"])}
        except (KeyError, ValueError):
            raise BGGItemNotFoundError

        for i in [
            "firstname",
            "lastname",
            "avatarlink",
            "stateorprovince",
            "country",
            "webaddress",
            "xboxaccount",
            "wiiaccount",
            "steamaccount",
            "psnaccount",
            "traderating",
        ]:
            data[i] = xml_subelement_attr(root, i)

        data["yearregistered"] = xml_subelement_attr(
            root, "yearregistered", convert=int, quiet=True
        )
        data["lastlogin"] = xml_subelement_attr(
            root,
            "lastlogin",
            convert=lambda x: datetime.datetime.strptime(x, "%Y-%m-%d"),
            quiet=True,
        )

        # TODO: move add_top_item add_hot_item to sepparated files
        user = User(data)

        # add top items
        if top:
            for top_item in root.findall(".//top/item"):
                user.add_top_item(
                    {"id": int(top_item.attrib["id"]), "name": top_item.attrib["name"]}
                )

        # add hot items
        if hot:
            for hot_item in root.findall(".//hot/item"):
                user.add_hot_item(
                    {"id": int(hot_item.attrib["id"]), "name": hot_item.attrib["name"]}
                )

        if not buddies and not guilds:
            return user

        total_buddies = 0
        total_guilds = 0

        buddies_ = root.find("buddies")
        if buddies_ is not None:
            total_buddies = int(buddies_.attrib["total"])
            if total_buddies > 0:
                # add the buddies from the first page
                for buddy in buddies_.findall(".//buddy"):
                    user.add_buddy(
                        {"name": buddy.attrib["name"], "id": buddy.attrib["id"]}
                    )

        guilds_ = root.find("guilds")
        if guilds_ is not None:
            total_guilds = int(guilds_.attrib["total"])
            if total_guilds > 0:
                # add the guilds from the first page
                for guild in guilds_.findall(".//guild"):
                    user.add_guild(
                        {"name": guild.attrib["name"], "id": guild.attrib["id"]}
                    )

        # It seems that the BGG API can return more results than what's specified in the documentation (they say
        # page size is 100, but for an user with 114 friends, all buddies are there on the first page).
        # Therefore, we'll keep fetching pages until we reach the number of items we're expecting or we don't get
        # any more data

        max_items_to_fetch = max(total_buddies, total_guilds)

        try:
            call_progress_cb(
                progress, max(user.total_buddies, user.total_guilds), max_items_to_fetch
            )
        except:
            return user

        page = 2
        while max(user.total_buddies, user.total_guilds) < max_items_to_fetch:
            added_buddy = False
            added_guild = False
            params["page"] = page
            root = self._request_and_parse_xml(
                self._user_api_url,
                params=params,
            )

            for buddy in root.findall(".//buddy"):
                user.add_buddy({"name": buddy.attrib["name"], "id": buddy.attrib["id"]})
                added_buddy = True

            for guild in root.findall(".//guild"):
                user.add_guild({"name": guild.attrib["name"], "id": guild.attrib["id"]})
                added_guild = True

            try:
                call_progress_cb(
                    progress,
                    max(user.total_buddies, user.total_guilds),
                    max_items_to_fetch,
                )
            except:
                break

            page += 1

            if not added_buddy and not added_guild:
                log.debug(
                    "didn't add any buddy/guild after fetching page {}, stopping here".format(
                        page
                    )
                )
                break

        return user

    def plays(
        self,
        name: Optional[str] = None,
        game_id: Optional[int] = None,
        progress: Optional[Callable] = None,
        min_date: Optional[datetime.datetime] = None,
        max_date: Optional[datetime.datetime] = None,
        subtype: BGGRestrictPlaysTo = BGGRestrictPlaysTo.BOARD_GAME,
    ):
        """
        Retrieves the plays for an user (if using ``name``) or for a game (if using ``game_id``)

        :param str name: user name to retrieve the plays for
        :param integer game_id: game id to retrieve the plays for
        :param callable progress: an optional callable for reporting progress, taking two integers (``current``,
                                  ``total``) as arguments
        :param datetime.date min_date: return only plays of the specified date or later
        :param datetime.date max_date: return only plays of the specified date or earlier
        :param str subtype: limit plays results to the specified subtype.
        :return: object containing all the plays
        :rtype: :py:class:`boardgamegeek.plays.Plays`
        :return: ``None`` if the user/game couldn't be found
        :raises: :py:exc:`boardgamegeek.exceptions.BGGValueError` in case of invalid parameter(s)
        :raises: :py:exc:`boardgamegeek.exceptions.BGGApiRetryError` if this request should be retried after a short delay
        :raises: :py:exc:`boardgamegeek.exceptions.BGGApiError` if the response couldn't be parsed
        :raises: :py:exc:`boardgamegeek.exceptions.BGGApiTimeoutError` if there was a timeout

        """
        if not name and not game_id:
            raise BGGValueError("no user name or game specified")

        if name and game_id:
            raise BGGValueError("can't retrieve by user and by game at the same time")


        params: Dict[str, Union[str, int]] = {"subtype": subtype.value}

        if name:
            params["username"] = name
            game_id = None
        elif game_id is not None:
            try:
                params["id"] = game_id
            except ValueError:
                raise BGGValueError("invalid game id")

        if min_date:
            try:
                params["mindate"] = min_date.isoformat()
            except AttributeError:
                raise BGGValueError("mindate must be a datetime.date object")

        if max_date:
            try:
                params["maxdate"] = max_date.isoformat()
            except AttributeError:
                raise BGGValueError("maxdate must be a datetime.date object")

        xml_root = self._request_and_parse_xml(
            self._plays_api_url,
            params=params,
        )

        plays = create_plays_from_xml(xml_root, game_id)
        added_plays = add_plays_from_xml(plays, xml_root)

        try:
            call_progress_cb(progress, len(plays), plays.plays_count)
        except:
            return plays

        page = 1

        # Since the BGG API doesn't seem to report the total number of plays for games correctly (it's 0), just
        # continue until we can't add anymore
        while added_plays:
            page += 1
            log.debug("fetching page {} of plays".format(page))

            params["page"] = page

            # fetch the next pages of plays
            xml_root = self._request_and_parse_xml(
                self._plays_api_url,
                params=params,
            )

            added_plays = add_plays_from_xml(plays, xml_root)

            try:
                call_progress_cb(progress, len(plays), plays.plays_count)
            except:
                break

        return plays

    def hot_items(self, item_type):
        """
        Return the list of "Hot Items"

        :param str item_type: hot item type. Valid values: "boardgame", "rpg", "videogame", "boardgameperson",
                              "rpgperson", "boardgamecompany", "rpgcompany", "videogamecompany")
        :return: ``HotItems`` object
        :rtype: :py:class:`boardgamegeek.hotitems.HotItems`
        :return: ``None`` in case the hot items couldn't be retrieved

        :raises: :py:exc:`boardgamegeek.exceptions.BGGValueError` in case of invalid parameter(s)
        :raises: :py:exc:`boardgamegeek.exceptions.BGGApiRetryError` if this request should be retried after
                  a short delay
        :raises: :py:exc:`boardgamegeek.exceptions.BGGApiError` if the response couldn't be parsed
        :raises: :py:exc:`boardgamegeek.exceptions.BGGApiTimeoutError` if there was a timeout
        """
        if item_type not in HOT_ITEM_CHOICES:
            raise BGGValueError("invalid type specified")

        params = {"type": item_type}

        xml_root = self._request_and_parse_xml(
            self._hot_api_url,
            params=params,
        )

        hot_items = create_hot_items_from_xml(xml_root)
        add_hot_items_from_xml(hot_items, xml_root)

        return hot_items

    def collection(
        self,
        user_name: str,
        subtype: BGGRestrictCollectionTo = BGGRestrictCollectionTo.BOARD_GAME,
        exclude_subtype: Optional[BGGRestrictCollectionTo] = None,
        ids=None,
        version: Optional[bool] = None,
        own: Optional[bool] = None,
        rated: Optional[bool] = None,
        played: Optional[bool] = None,
        commented: Optional[bool] = None,
        trade: Optional[bool] = None,
        want: Optional[bool] = None,
        wishlist: Optional[bool] = None,
        wishlist_prio: Optional[int] = None,
        preordered: Optional[bool] = None,
        want_to_play: Optional[bool] = None,
        want_to_buy: Optional[bool] = None,
        prev_owned: Optional[bool] = None,
        has_parts: Optional[bool] = None,
        want_parts: Optional[bool] = None,
        min_rating: Optional[float] = None,
        rating: Optional[float] = None,
        min_bgg_rating: Optional[float] = None,
        bgg_rating: Optional[float] = None,
        min_plays: Optional[int] = None,
        max_plays: Optional[int] = None,
        collection_id: Optional[int] = None,
        modified_since: Optional[datetime.datetime] = None,
    ):
        """
        Returns an user's game collection

        :param str user_name: user name to retrieve the collection for
        :param str subtype: what type of items to return. One of the constants in :py:class:`boardgamegeek.api.BGGRestrictCollectionTo`
        :param str exclude_subtype: if not ``None`` (default), exclude the specified subtype. Else, one of the constants in :py:class:`boardgamegeek.api.BGGRestrictCollectionTo`
        :param list ids: if not ``None`` (default), limit the results to the specified ids.
        :param bool versions: *DEPRECATED* use `version` instead
        :param bool version: include item version information
        :param bool own: include (if ``True``) or exclude (if ``False``) owned items
        :param bool rated: include (if ``True``) or exclude (if ``False``) rated items
        :param bool played: include (if ``True``) or exclude (if ``False``) played items
        :param bool commented: include (if ``True``) or exclude (if ``False``) items commented on
        :param bool trade: include (if ``True``) or exclude (if ``False``) items for trade
        :param bool want: include (if ``True``) or exclude (if ``False``) items wanted in trade
        :param bool wishlist: include (if ``True``) or exclude (if ``False``) items in the wishlist
        :param int wishlist_prio: return only the items with the specified wishlist priority (valid values: 1 to 5)
        :param bool preordered: include (if ``True``) or exclude (if ``False``) preordered items
        :param bool want_to_play: include (if ``True``) or exclude (if ``False``) items wanting to play
        :param bool want_to_buy: include (if ``True``) or exclude (if ``False``) items wanting to buy
        :param bool prev_owned: include (if ``True``) or exclude (if ``False``) previously owned items
        :param bool has_parts: include (if ``True``) or exclude (if ``False``) items for which there is a comment in the
                               "Has parts" field
        :param bool want_parts: include (if ``True``) or exclude (if ``False``) items for which there is a comment in
                                the "Want parts" field
        :param double min_rating: return items rated by the user with a minimum of ``min_rating``
        :param double rating: return items rated by the user with a maximum of ``rating``
        :param double min_bgg_rating : return items rated on BGG with a minimum of ``min_bgg_rating``
        :param double bgg_rating: return items rated on BGG with a maximum of ``bgg_rating``
        :param int collection_id: restrict results to the collection specified by this id
        :param str modified_since: restrict results to those whose status (own, want, etc.) has been changed/added since ``modified_since``. Format: ``YY-MM-DD`` or ``YY-MM-DD HH:MM:SS``


        :return: ``Collection`` object
        :rtype: :py:class:`boardgamegeek.collection.Collection`
        :return: ``None`` if user not found

        :raises: :py:exc:`boardgamegeek.exceptions.BGGValueError` in case of invalid parameter(s)
        :raises: :py:exc:`boardgamegeek.exceptions.BGGApiRetryError` if this request should be retried after a short delay
        :raises: :py:exc:`boardgamegeek.exceptions.BGGApiError` if the response couldn't be parsed
        :raises: :py:exc:`boardgamegeek.exceptions.BGGApiTimeoutError` if there was a timeout
        """

        # Parameter validation

        if not user_name:
            raise BGGValueError("no user name specified")

        params = {"username": user_name, "subtype": subtype.value, "stats": 1}

        if exclude_subtype is not None:
            if subtype == exclude_subtype:
                raise BGGValueError("incompatible 'subtype' and 'exclude_subtype'")

            params["excludesubtype"] = exclude_subtype.value

        if ids is not None:
            params["id"] = ",".join(["{}".format(id_) for id_ in ids])

        for param in [
            "version",
            "own",
            "rated",
            "played",
            "trade",
            "want",
            "wishlist",
            "preordered",
        ]:
            p = locals()[param]
            if p is not None:
                params[param] = int(p)

        if commented is not None:
            params["comment"] = int(commented)

        if wishlist_prio is not None:
            if 1 <= wishlist_prio <= 5:
                params["wishlishpriority"] = wishlist_prio
            else:
                raise BGGValueError("invalid 'wishlist_prio'")

        if want_to_play is not None:
            params["wanttoplay"] = int(want_to_play)

        if want_to_buy is not None:
            params["wanttobuy"] = int(want_to_buy)

        if prev_owned is not None:
            params["prevowned"] = int(prev_owned)

        if has_parts is not None:
            params["hasparts"] = int(has_parts)

        if want_parts is not None:
            params["wantparts"] = int(want_parts)

        if min_rating is not None:
            if 1.0 <= min_rating <= 10.0:
                params["minrating"] = min_rating
            else:
                raise BGGValueError("invalid 'min_rating'")

        if rating is not None:
            if 1.0 <= rating <= 10.0:
                params["rating"] = rating
            else:
                raise BGGValueError("invalid 'rating'")

        if min_bgg_rating is not None:
            if 1.0 <= min_bgg_rating <= 10.0:
                params["minbggrating"] = min_bgg_rating
            else:
                raise BGGValueError("invalid 'bgg_min_rating'")

        if bgg_rating is not None:
            if 1.0 <= bgg_rating <= 10.0:
                params["bggrating"] = bgg_rating
            else:
                raise BGGValueError("invalid 'bgg_rating'")

        if collection_id is not None:
            params["collid"] = collection_id

        if modified_since is not None:
            params["modifiedsince"] = modified_since

        xml_root = self._request_and_parse_xml(
            self._collection_api_url,
            params=params,
        )

        return create_collection_from_xml(xml_root)

    def search(self, query: str, search_type: Optional[List[BGGRestrictSearchResultsTo]] = None, exact: bool = False):
        """
        Search for a game

        :param str query: the string to search for
        :param list search_type: list of :py:class:`boardgamegeek.api.BGGRestrictItemTypeTo`, indicating what to include in the search results.
        :param bool exact: if True, try to match the name exactly
        :return: list of ``SearchResult``
        :rtype: list of :py:class:`boardgamegeek.search.SearchResult`

        :raises: :py:exc:`boardgamegeek.exceptions.BGGValueError` in case of invalid parameter(s)
        :raises: :py:exc:`boardgamegeek.exceptions.BGGApiRetryError` if this request should be retried after a short delay
        :raises: :py:exc:`boardgamegeek.exceptions.BGGApiError` if the API response was invalid or couldn't be parsed
        :raises: :py:exc:`boardgamegeek.exceptions.BGGApiTimeoutError` if there was a timeout
        """
        if not query:
            raise BGGValueError("invalid query string")

        if search_type is None:
            search_type = [BGGRestrictSearchResultsTo.BOARD_GAME]

        params: Dict[str, Union[str, int]] = {"query": query}

        for s in search_type:
            if s not in [
                BGGRestrictSearchResultsTo.RPG,
                BGGRestrictSearchResultsTo.VIDEO_GAME,
                BGGRestrictSearchResultsTo.BOARD_GAME,
                BGGRestrictSearchResultsTo.BOARD_GAME_EXPANSION,
            ]:
                raise BGGValueError("invalid search type: {}".format(search_type))

        params["type"] = ",".join(s.value for s in search_type)

        if exact:
            params["exact"] = 1

        root = self._request_and_parse_xml(
            self._search_api_url,
            params=params,
        )

        results = []
        for item in root.findall("item"):
            kwargs = {
                "id": item.attrib["id"],
                "name": xml_subelement_attr(item, "name"),
                "yearpublished": xml_subelement_attr(
                    item, "yearpublished", default=0, convert=int, quiet=True
                ),
                "type": item.attrib["type"],
            }

            results.append(SearchResult(kwargs))

        return results



    def game_list(
        self,
        game_id_list,
        versions=False,
        videos=False,
        historical=False,
        marketplace=False,
    ):
        """
        Get list of games by from a list of ids.

        :param list game_id_list:  List of game ids
        :param bool versions: include versions information
        :param bool videos: include videos
        :param bool historical: include historical data
        :param bool marketplace: include marketplace data
        :return: list of ``BoardGame`` objects
        :rtype: list`

        :raises: :py:exc:`boardgamegeek.exceptions.BoardGameGeekAPIRetryError`
            if this request should be retried after a short delay
        :raises: :py:exc:`boardgamegeek.exceptions.BoardGameGeekAPIError`
            if the response couldn't be parsed
        :raises: :py:exc:`boardgamegeek.exceptions.BoardGameGeekTimeoutError`
            if there was a timeout
        """

        if not game_id_list:
            raise BGGError("List of Game Ids must be specified")

        log.debug("retrieving games {}".format(game_id_list))

        params = {
            "id": ",".join([str(game_id) for game_id in game_id_list]),
            "versions": int(versions),
            "videos": int(videos),
            "historical": int(historical),
            "marketplace": int(marketplace),
            "stats": 1,
        }

        xml_root = self._request_and_parse_xml(
            url=self._thing_api_url,
            params=params
        )

        xml_root = xml_root.findall("item")
        if xml_root is None:
            msg = "invalid data for game ids: {}".format(
                game_id_list,
            )
            raise BGGApiError(msg)

        game_list = []
        for i, game_root in enumerate(xml_root):
            game = create_game_from_xml(game_root, game_id=game_id_list[i])
            game_list.append(game)

        return game_list

    def game(
        self,
        name: Optional[str] = None,
        game_id: Optional[int] = None,
        choose: BGGChoose = BGGChoose.FIRST,
        versions: bool = False,
        videos: bool = False,
        historical: bool = False,
        marketplace: bool = False,
        comments: bool = False,
        rating_comments: bool = False,
        progress: Optional[Callable] = None,
    ):
        """
        Get information about a game.

        :param str name: If not None, get information about a game with this name
        :param integer game_id:  If not None, get information about a game with this id
        :param str choose: method of selecting the game by name, when dealing with multiple results.
                           Valid values are : "first", "recent" or "best-rank"
        :param bool versions: include versions information
        :param bool videos: include videos
        :param bool historical: include historical data
        :param bool marketplace: include marketplace data
        :param bool comments: include comments
        :param bool rating_comments: include comments with rating (ignored in favor of ``comments``, if that is true)
        :param callable progress: callable for reporting progress if fetching comments
        :return: ``BoardGame`` object
        :rtype: :py:class:`boardgamegeek.games.BoardGame`

        :raises: :py:exc:`boardgamegeek.exceptions.BoardGameGeekError` in case of invalid name or game_id
        :raises: :py:exc:`boardgamegeek.exceptions.BoardGameGeekAPIRetryError` if this request should be retried after a
                 short delay
        :raises: :py:exc:`boardgamegeek.exceptions.BoardGameGeekAPIError` if the response couldn't be parsed
        :raises: :py:exc:`boardgamegeek.exceptions.BoardGameGeekTimeoutError` if there was a timeout
        """

        if not name and game_id is None:
            raise BGGError("game name or id not specified")

        if game_id is None:
            game_id = self.get_game_id(name, choose=choose)
            if game_id is None:
                raise BGGItemNotFoundError

        log.debug(
            "retrieving game id {}{}".format(
                game_id, " ({})".format(name) if name is not None else ""
            )
        )

        params = {
            "id": game_id,
            "versions": int(versions),
            "videos": int(videos),
            "historical": int(historical),
            "marketplace": int(marketplace),
            "comments": int(comments),
            "ratingcomments": int(rating_comments),
            "pagesize": 100,
            "page": 1,
            "stats": 1,
        }

        xml_root = self._request_and_parse_xml(
            self._thing_api_url,
            params=params,
        )

        item_root = xml_root.find("item")
        if item_root is None:
            msg = "invalid data for game id: {}{}".format(
                game_id, "" if name is None else " ({})".format(name)
            )
            raise BGGApiError(msg)

        game = create_game_from_xml(item_root, game_id=game_id)

        if not (comments or rating_comments):
            return game

        added_items, total = add_game_comments_from_xml(game, item_root)

        try:
            call_progress_cb(progress, len(game.comments), total)
        except:
            return game

        page = 1
        while added_items and len(game.comments) < total:
            page += 1

            params["page"] = page
            xml_root = self._request_and_parse_xml(
                self._thing_api_url,
                params={
                    "id": game_id,
                    "pagesize": 100,
                    "comments": int(comments),
                    "ratingcomments": int(rating_comments),
                    "page": page,
                },
            )

            item_root = xml_root.find("item")
            if item_root is None:
                msg = "invalid data for game id: {}{}".format(
                    game_id, "" if name is None else " ({})".format(name)
                )
                raise BGGApiError(msg)

            added_items, total = add_game_comments_from_xml(game, item_root)

            try:
                call_progress_cb(progress, len(game.comments), total)
            except:
                break

        return game

    def games(self, name: str) -> list:
        """
        Return a list containing all games with the given name

        :param str name: the name of the game to search for
        :return: list of :py:class:`boardgamegeek.games.BoardGame`
        :raises: :py:exc:`boardgamegeek.exceptions.BoardGameGeekAPIRetryError` if this request should be retried after a short delay
        :raises: :py:exc:`boardgamegeek.exceptions.BoardGameGeekAPIError` if the response couldn't be parsed
        :raises: :py:exc:`boardgamegeek.exceptions.BoardGameGeekTimeoutError` if there was a timeout
        """
        return [
            self.game(game_id=s.id)
            for s in self.search(
                name,
                search_type=[
                    BGGRestrictSearchResultsTo.BOARD_GAME,
                    BGGRestrictSearchResultsTo.BOARD_GAME_EXPANSION,
                ],
                exact=True,
            )
        ]
