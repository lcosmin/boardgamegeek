import logging
import datetime
from typing import TYPE_CHECKING, List, Tuple

from ..new_objects.users import User, UserBuddy, UserGuild, UserHotItem, UserTopItem

from ..exceptions import BGGApiError, BGGItemNotFoundError
from ..utils import xml_int_attr
from ..utils import xml_subelement_text, xml_subelement_attr, optional_int, fix_url


if TYPE_CHECKING:
    from xml.etree.ElementTree import Element


log = logging.getLogger("boardgamegeek.loaders.users")


def create_user_from_xml(xml_root: "Element") -> User:
    """_summary_

    Receives an <user>...</user> xml, as returned by the BGG API.

    Args:
        xml_root (Element): _description_

    Raises:
        BGGItemNotFoundError: _description_
        BGGApiError: _description_
        BGGApiError: _description_
        BGGApiError: _description_
        BGGApiError: _description_

    Returns:
        User: _description_
    """

    # If the user is not found, the returned XML contains an
    # <error>...</error> message
    err_msg = xml_subelement_text(xml_root, "error", quiet=True)
    if err_msg:
        if "not found" in err_msg:
            raise BGGItemNotFoundError

        log.error(f"error returned from the API while processing guild data: {err_msg}")

        # FIXME: make sure the exceptions are consistent
        raise BGGApiError(err_msg)

    # when the user is not found, the API returns an response, but with most fields empty. id is empty too
    try:
        data = {
            "id": xml_int_attr(xml_root, "id"),
            "name": xml_root.attrib["name"],
            "yearregistered": xml_subelement_attr(
                xml_root, "yearregistered", convert=int, quiet=True
            ),
            "lastlogin": xml_subelement_attr(
                xml_root,
                "lastlogin",
                convert=lambda x: datetime.datetime.strptime(x, "%Y-%m-%d"),
                quiet=True,
            ),
            "top": [],
            "hot": [],
            "buddies": [],
            "guilds": [],
        }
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
        data[i] = xml_subelement_attr(xml_root, i)

    top_items = []
    for top_item in xml_root.findall("top/item"):
        top_items.append(
            (
                xml_int_attr(top_item, "rank"),
                xml_int_attr(top_item, "id"),
                top_item.attrib["name"],
            )
        )

    # Make sure the top items are sorted (don't count on the API to provide them sorted)
    data["top"] = [
        UserTopItem(id=item[1], name=item[2])
        for item in sorted(top_items, key=lambda x: x[0])
    ]

    hot_items = []
    for hot_item in xml_root.findall("hot/item"):
        hot_items.append(
            (
                xml_int_attr(hot_item, "rank"),
                xml_int_attr(hot_item, "id"),
                hot_item.attrib["name"],
            )
        )

    # Make sure the top items are sorted (don't count on the API to provide them sorted)
    data["hot"] = [
        UserHotItem(id=item[1], name=item[2])
        for item in sorted(hot_items, key=lambda x: x[0])
    ]

    total_buddies = 0
    total_guilds = 0

    buddies = xml_root.find(".//buddies")
    if buddies is not None:
        data["total_buddies"] = xml_int_attr(buddies, "total")
        if data["total_buddies"] > 0:
            # add the buddies from the first page
            for buddy in buddies.findall("buddy"):
                data["buddies"].append(
                    UserBuddy(id=xml_int_attr(buddy, "id"), name=buddy.attrib["name"])
                )

    guilds = xml_root.find(".//guilds")
    if guilds is not None:
        data["total_guilds"] = xml_int_attr(guilds, "total")
        if data["total_guilds"] > 0:
            # add the guilds from the first page
            for guild in guilds.findall("guild"):
                data["guilds"].append(
                    UserGuild(id=xml_int_attr(guild, "id"), name=guild.attrib["name"])
                )

    return User(**data)


def add_user_buddies_and_guilds_from_xml(user: User, xml_root: "Element") -> Tuple[User, bool]:
    """
    Processes and XML response containing a new page of data and adds the buddies
    and guilds from it.
    """

    data = user.dict()

    added_something = False


    buddies = xml_root.find(".//buddies")
    if buddies is not None:
        # add the buddies from the first page
        for buddy in buddies.findall(".//buddy"):
            added_something = True
            data["buddies"].append(
                UserBuddy(id=xml_int_attr(buddy, "id"), name=buddy.attrib["name"])
            )

    guilds = xml_root.find(".//guilds")
    if guilds is not None:
        # add the guilds from the first page
        for guild in guilds.findall(".//guild"):
            added_something = True
            data["guilds"].append(
                UserGuild(id=xml_int_attr(guild, "id"), name=guild.attrib["name"])
            )

    if added_something:
        return User(**data), True
    else:
        return user, False

