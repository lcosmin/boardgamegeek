from typing import TYPE_CHECKING, List

from ..new_objects.collections import Collection, CollectionBoardGame
from ..new_objects.stats import CollectionItemStats, BoardGameRank

from ..exceptions import BGGApiError, BGGItemNotFoundError
from ..utils import get_board_game_version_from_element, xml_int_attr
from ..utils import xml_subelement_text, xml_subelement_attr, optional_int, fix_url
from ..consts import BGGRestrictCollectionTo


if TYPE_CHECKING:
    from xml.etree.ElementTree import Element


def create_collection_from_xml(xml_root: "Element") -> Collection:
    """_summary_

    Args:
        xml_root (Element): _description_

    Raises:
        BGGItemNotFoundError: _description_
        BGGApiError: _description_
        BGGApiError: _description_
        BGGApiError: _description_

    Returns:
        Collection: _description_
    """

    # check if there's an error (e.g. invalid username)
    error = xml_root.find(".//error")
    if error is not None:
        msg = xml_subelement_text(error, "message")
        # TODO: this is probably the invalid user error, but need to find out if there are any other error cases
        raise BGGItemNotFoundError(msg)

    items: List[CollectionBoardGame] = []

    # Find all items in the collection
    for item in xml_root.findall("item"):

        objtype = item.get("objtype")
        # TODO: check this ? thing?

        # initial data for this collection item
        data = {"name": xml_subelement_text(item, "name"),
                "id": int(item.attrib["objectid"]),
                "image": xml_subelement_text(item, "image", convert=fix_url),
                "thumbnail": xml_subelement_text(item, "thumbnail", convert=fix_url),
                "yearpublished": xml_subelement_attr(item,
                                                     "yearpublished",
                                                     default=0,
                                                     convert=int,
                                                     quiet=True),
                "numplays": xml_subelement_text(item, "numplays", convert=int, default=0),
                "comment": xml_subelement_text(item, "comment", default='')}

        # Add item statistics
        stats = item.find("stats")
        if stats is None:
            raise BGGApiError("missing 'stats'")


        rating = stats.find("rating")
        if rating is None:
            raise BGGApiError("missing 'rating'")

        stat_data = {"usersrated": xml_subelement_attr(rating, "usersrated", convert=int, quiet=True),
                     "average": xml_subelement_attr(rating, "average", convert=float, quiet=True),
                     "bayesaverage": xml_subelement_attr(rating, "bayesaverage", convert=float, quiet=True),
                     "stddev": xml_subelement_attr(rating, "stddev", convert=float, quiet=True),
                     "median": xml_subelement_attr(rating, "median", convert=float, quiet=True),
                     "value": optional_int(rating.attrib.get("value")),
                     "ranks": []}


        bgg_rank = None

        for rank in stats.findall("ranks/rank"):
            bg_rank = BoardGameRank(type=rank.attrib["type"],
                                    id=xml_int_attr(rank, "id"),
                                    name=rank.attrib["name"],
                                    friendlyname=rank.attrib["friendlyname"],
                                    value=optional_int(rank.attrib.get("value")),
                                    bayesaverage=float(rank.attrib.get("bayesaverage", 0.0)))

            if bg_rank.type == "subtype" and bg_rank.id == 1:
                bgg_rank = bg_rank.value

            stat_data["ranks"].append(rank)

        data.update({"stats": CollectionItemStats(**stat_data),
                     "minplayers": int(stats.attrib.get("minplayers", 0)),
                     "maxplayers": int(stats.attrib.get("maxplayers", 0)),
                     "minplaytime": int(stats.attrib.get("minplaytime", 0)),
                     "maxplaytime": int(stats.attrib.get("maxplaytime", 0)),
                     "playingtime": int(stats.attrib.get("playingtime", 0)),
                     "numowned": int(stats.attrib.get("numowned", 0)),
                     "bgg_rank": bgg_rank,
                     })


        # status of the item in the collection
        status = item.find("status")
        if status is not None:
            data.update({stat: status.attrib.get(stat) for stat in ["lastmodified",
                                                                    "own",
                                                                    "preordered",
                                                                    "prevowned",
                                                                    "want",
                                                                    "wanttobuy",
                                                                    "wanttoplay",
                                                                    "fortrade",
                                                                    "wishlist",
                                                                    "wishlistpriority"]})

        # get the version, if any
        version = item.find("version")
        if version is not None:
            # FIXME: can there be more than 1 version in the collection?
            # This collection item has version information
            ver = version.find("item[@type='boardgameversion']")
            if ver is not None:
                try:
                    data["versions"] = [get_board_game_version_from_element(ver)]
                except KeyError:
                    raise BGGApiError("malformed XML element ('version')")

        items.append(CollectionBoardGame(**data))

    return Collection(items=items)

