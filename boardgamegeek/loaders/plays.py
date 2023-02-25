import logging
import datetime
import html
from typing import TYPE_CHECKING, Optional, List, Tuple

from ..new_objects.plays import (
    Plays,
    Play,
    PlayItem,
    PlayParticipant,
    PlayItemType,
)
from ..exceptions import BGGItemNotFoundError, BGGApiError
from ..utils import xml_subelement_text, xml_date_attr, xml_int_attr


log = logging.getLogger("boardgamegeek.loaders.plays")

if TYPE_CHECKING:
    from xml.etree.ElementTree import Element


def play_item_from_node(item: "Element") -> PlayItem:
    data = {
        "id": xml_int_attr(item, "objectid"),
        "name": item.attrib["name"],
    }

    subtypes: List[PlayItemType] = []
    for st in item.findall("subtypes/subtype"):
        # This will raise ValueError in case of unknown "value"
        # TODO: raise proper exception to let user know what's going on
        subtypes.append(PlayItemType(st.attrib["value"]))

    data["subtypes"] = subtypes

    return PlayItem(**data)


def play_participant_from_node(player: "Element") -> PlayParticipant:
    data = {
        "username": player.attrib["username"],
        "userid": xml_int_attr(player, "userid", default=0),
        "name": player.attrib["name"],
        "startposition": player.attrib["startposition"],
        "new": xml_int_attr(player, "new", default=0),
        "win": xml_int_attr(player, "win", default=0),
        "rating": xml_int_attr(player, "rating", default=0),
        "score": player.attrib["score"],
        "color": player.attrib["color"],
    }

    return PlayParticipant(**data)


def play_from_node(play: "Element", userid: Optional[int] = None) -> Play:
    pd = {
        "id": xml_int_attr(play, "id"),
        "date": xml_date_attr(play, "date"),
        "quantity": xml_int_attr(play, "quantity"),
        "length": xml_int_attr(play, "length"),
        "incomplete": bool(xml_int_attr(play, "incomplete")),
        "nowinstats": bool(xml_int_attr(play, "nowinstats")),
        "location": html.unescape(play.attrib["location"]),
    }

    # userid is set if a game's plays are retrieved, otherwise use the user's id returned
    # in the <plays> top node
    pd["userid"] = xml_int_attr(play, "userid", default=userid)


    # item
    item = play.find("item")
    if item is None:
        raise BGGApiError("missing <item> for play")
    pd["item"] = play_item_from_node(item)

    # players
    pd["players"] = [
        play_participant_from_node(player) for player in play.findall("players/play")
    ]

    # comments
    comments = play.find("comments")
    if comments and comments.text:
        pd["comments"] = html.unescape(comments.text)

    return Play(**pd)


def create_plays_from_xml(xml_root: "Element"):
    # TODO: figure out the exact response in case of error and handle it properly
    count = xml_int_attr(xml_root, "total", default=0)  # how many plays
    if not count:
        raise BGGItemNotFoundError("invalid user name or game id")

    data = {"total": count}

    # User's plays have 'userid' and 'username' ; game plays don't have those,
    # but they have the userid moved to the play item itself
    try:
        data["userid"] = xml_int_attr(xml_root, "userid")
        data["username"] = xml_root.attrib["username"]
    except KeyError:
        pass

    # Find the plays
    data["plays"] = [play_from_node(p, userid=data.get("userid")) for p in xml_root.findall("play")]
    return Plays(**data)


def add_plays_from_xml(plays: Plays, xml_root: "Element") -> Tuple[Plays, bool]:

    data = plays.dict()

    added_items = False

    p = data["plays"]

    for play in xml_root.findall("play"):
        p.append(play_from_node(play, userid=data.get("userid")))
        added_items = True

    data["plays"] = p

    return Plays(**data), added_items
